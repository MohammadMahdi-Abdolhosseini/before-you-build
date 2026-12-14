"""Inspect projects and gather bounded public evidence for decisions."""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

from fetch import FetchError, PublicFetcher
from sources import FIELD_TERMS, collect_github, record, registry_url, verify_sources


MANIFEST_LIMIT = 1024 * 1024
OUTPUT_LIMIT = 8192
MANIFESTS = ("ProjectSettings/ProjectVersion.txt", "Packages/manifest.json", "package.json", "pyproject.toml")


def report(results=(), warnings=()) -> dict:
    return {"schema_version": 1, "results": list(results), "warnings": list(warnings), "truncated": False}


def bounded_json(payload: dict, max_bytes: int = OUTPUT_LIMIT) -> str:
    def encode(value) -> str:
        return json.dumps(value, ensure_ascii=True, separators=(",", ":"))

    compact = {**payload, "results": [], "warnings": []}
    used = len(encode(compact)) + 1
    if used > max_bytes:
        raise ValueError("Output budget is too small for the report envelope")
    for key in ("warnings", "results"):
        for item in payload[key]:
            cost = len(encode(item)) + bool(compact[key])
            if used + cost > max_bytes:
                compact["truncated"] = True
                break
            compact[key].append(item)
            used += cost
    return encode(compact)


def _read_manifest(root: Path, relative: str) -> str:
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("Manifest path must refer to a file in the project")
    with path.open("rb") as file:
        raw = file.read(MANIFEST_LIMIT + 1)
    if len(raw) > MANIFEST_LIMIT:
        raise ValueError("Manifest exceeds the byte limit")
    return raw.decode("utf-8-sig")


def _dependencies(relative: str, text: str) -> list:
    if relative == MANIFESTS[0]:
        match = re.search(r"^m_EditorVersion:\s*(\S+)", text, re.M)
        if not match:
            raise ValueError("Unity version is missing")
        return [("unity", "version", match[1])]
    if relative == "pyproject.toml":
        project = tomllib.loads(text).get("project", {})
        if not isinstance(project, dict):
            raise ValueError("Invalid Python project table")
        dependencies = project.get("dependencies", [])
        if not isinstance(dependencies, list) or any(not isinstance(item, str) for item in dependencies):
            raise ValueError("Invalid Python dependency list")
        return [(match[0], "dependency", item) for item in dependencies
                if (match := re.match(r"[A-Za-z0-9][A-Za-z0-9_.-]*", item))]
    document = json.loads(text)
    if not isinstance(document, dict):
        raise ValueError("Manifest is not a JSON object")
    sections = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies") if relative == "package.json" else ("dependencies",)
    dependencies = []
    for section in sections:
        entries = document.get(section, {})
        if not isinstance(entries, dict):
            raise ValueError(f"Invalid {section} section")
        dependencies.extend((name, section, value) for name, value in entries.items() if isinstance(value, str))
    return dependencies


def _safe_version(value: str) -> str:
    if re.fullmatch(r"npm:(?:@[\w.-]+/)?[\w.-]+(?:@[\w.+*^~|<>= -]+)?", value):
        return value[:240]
    if re.search(r"[/\\?#]|(?:^|\s)(?:https?|git|ssh|file|link|github|gitlab|bitbucket)[+:@]", value, re.I):
        return "[direct dependency]"
    return value[:240]


def inspect_project(project: Path, match=()) -> dict:
    root = project.resolve()
    if not root.is_dir():
        return report(warnings=["Project path is not a directory"])
    warnings = []
    results = []
    found = False
    for relative in MANIFESTS:
        try:
            text = _read_manifest(root, relative)
            found = True
            for name, field, value in _dependencies(relative, text):
                if field == "version" or not match or any(term.casefold() in name.casefold() for term in match):
                    results.append(record(name[:200], field, _safe_version(value), relative))
        except FileNotFoundError:
            continue
        except (OSError, ValueError, UnicodeError, RecursionError, RuntimeError) as error:
            found = True
            warnings.append(f"{relative}: Could not read a supported manifest ({type(error).__name__})")
    if not found:
        warnings.append("No supported manifest found at the project root")
    return report(results, warnings)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Read known local manifests without network access")
    inspect.add_argument("--project", required=True, type=Path)
    inspect.add_argument("--match", action="append", default=[], help="Keep dependencies matching any term")
    collect = commands.add_parser("collect", help="Preview public GitHub repository candidates")
    collect.add_argument("--source", required=True, choices=["github"])
    collect.add_argument("--query", required=True)
    collect.add_argument("--limit", type=int, default=8, choices=range(1, 21), metavar="1..20")
    verify = commands.add_parser("verify", help="Return targeted evidence from selected public sources")
    verify.add_argument("--url", action="append", default=[])
    verify.add_argument("--source", choices=["npm", "pypi"])
    verify.add_argument("--package")
    verify.add_argument("--version")
    verify.add_argument("--field", action="append", required=True, choices=FIELD_TERMS)
    verify.add_argument("--match", action="append", default=[])
    verify.add_argument("--candidate", help="Associate verified sources with a single candidate ID")
    for command in (collect, verify):
        command.add_argument("--cache-dir", type=Path, help="Reuse public responses in this explicit directory")
        command.add_argument("--refresh", action="store_true", help="Skip stored responses")
    args = parser.parse_args(argv)
    if args.command == "inspect":
        print(bounded_json(inspect_project(args.project, args.match)))
        return 0

    fetcher = PublicFetcher(args.cache_dir, refresh=args.refresh)
    if args.command == "collect":
        if not args.query.strip() or len(args.query) > 250:
            parser.error("--query must contain 1 to 250 characters")
        try:
            results, warnings = collect_github(args.query.strip(), args.limit, fetcher)
        except FetchError as error:
            results, warnings = [], [f"GitHub: {error}. Use an available web search tool."]
    else:
        if bool(args.source) != bool(args.package) or (args.version and not args.package):
            parser.error("--source and --package must be used together. --version requires --package.")
        if args.package:
            try:
                args.url.append(registry_url(args.source, args.package, args.version))
            except ValueError as error:
                parser.error(str(error))
        if not 1 <= len(args.url) <= 8:
            parser.error("Provide one to eight selected sources")
        if len(args.match) > 8 or any(not term.strip() or len(term) > 100 for term in args.match):
            parser.error("Use up to eight --match terms, each 1 to 100 characters")
        if args.candidate is not None and not 1 <= len(args.candidate.strip()) <= 200:
            parser.error("--candidate must contain 1 to 200 characters")
        results, warnings = verify_sources(args.url, list(dict.fromkeys(args.field)), fetcher,
                                           match=args.match, candidate_id=args.candidate)
    if fetcher.cache_warning:
        print("A cache entry could not be read or written. Research can continue without it.", file=sys.stderr)
    print(bounded_json(report(results, warnings)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
