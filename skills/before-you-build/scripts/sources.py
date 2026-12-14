"""Adapters that turn public sources into small, attributable evidence records."""

import json
import re
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlencode, urlsplit

from fetch import FetchError, Page, public_url


FIELD_TERMS = {
    "license": ("license", "licence", "copyright", "redistribut"),
    "release": ("release", "version", "changelog", "published"),
    "platforms": ("platform", "windows", "linux", "macos", "android", "ios", "webgl"),
    "compatibility": ("compatib", "supports", "requires", "minimum", "version"),
    "price": ("price", "pricing", "cost", "free tier", "pay as you go", "subscription"),
    "rating": ("rating", "rated", "out of"),
    "review_count": ("user reviews", "ratings", "reviews"),
    "feedback": ("review", "reported", "worked", "issue", "bug", "easy"),
}
REPO_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+\Z")
CODE_REGISTRIES = {"npm": "registry.npmjs.org", "pypi": "pypi.org"}


def record(candidate_id, field, value, source, fetched_at=None, *, status=None, excerpt=None):
    row = {
        "candidate_id": candidate_id, "field": field, "value": value,
        "status": status or ("observed" if value is not None or excerpt else "unknown"),
        "source": source, "fetched_at": fetched_at,
    }
    if excerpt:
        row["excerpt"] = excerpt
    return row


def _short(value: object, size: int = 160) -> str | None:
    if not isinstance(value, str):
        return None
    cleaned = " ".join(value.split())
    return (cleaned[:size - 1] + "…" if len(cleaned) > size else cleaned) or None


def _object(value):
    return value if isinstance(value, dict) else {}


def _json(page: Page) -> dict:
    try:
        value = json.loads(page.body)
    except (UnicodeError, ValueError, RecursionError) as error:
        raise FetchError("Source did not return valid JSON") from error
    if not isinstance(value, dict):
        raise FetchError("Source returned unexpected JSON")
    return value


def collect_github(query, limit, fetcher):
    endpoint = "https://api.github.com/search/repositories?" + urlencode({"q": query, "per_page": limit})
    page = fetcher(endpoint)
    payload = _json(page)
    entries = payload.get("items")
    if not isinstance(entries, list):
        raise FetchError("GitHub search results did not contain a repository list")
    candidates = {}
    for item in entries:
        item = _object(item)
        name = item.get("full_name")
        if not isinstance(name, str) or not REPO_NAME.fullmatch(name):
            continue
        url = f"https://github.com/{name}"
        value = {
            "name": name, "description": _short(item.get("description")),
            "archived": item.get("archived") is True,
            "license": _short(_object(item.get("license")).get("spdx_id"), 50),
            "stars": item.get("stargazers_count") if type(item.get("stargazers_count")) is int else None,
            "pushed_at": _short(item.get("pushed_at"), 32),
        }
        if value["license"] == "NOASSERTION":
            value["license"] = None
        candidates.setdefault(name.casefold(), record(f"github:{name.casefold()}", "repository", value,
                                                       url, page.fetched_at))
    warnings = []
    if payload.get("incomplete_results") is True:
        warnings.append("GitHub reported incomplete search results")
    if type(payload.get("total_count")) is int and payload["total_count"] > limit:
        warnings.append(f"GitHub search preview limited to {limit} results")
    return sorted(candidates.values(), key=lambda row: row["value"]["archived"])[:limit], warnings


def registry_url(source: str, package: str, version: str | None = None) -> str:
    token = r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,213}"
    pattern = rf"(?:@{token}/)?{token}" if source == "npm" else token
    if not re.fullmatch(pattern, package) or (version is not None and not re.fullmatch(token, version)):
        raise ValueError(f"Invalid {source} package or version")
    if source == "npm":
        return f"https://{CODE_REGISTRIES[source]}/{quote(package, safe='@')}/{quote(version or 'latest')}"
    suffix = f"/{quote(version)}" if version else ""
    return f"https://{CODE_REGISTRIES[source]}/pypi/{quote(package)}{suffix}/json"


class VisibleText(HTMLParser):
    """Best-effort fallback for public HTML articles and documentation."""

    hidden = {"script", "style", "template", "nav", "footer", "head"}
    blocks = {"article", "hr", "br", "p", "div", "section", "li", "tr", "h1", "h2", "h3", "h4", "pre"}

    def __init__(self):
        super().__init__()
        self.ignored = []
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.ignored.append(tag)
        elif tag in self.blocks and not self.ignored:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.ignored and tag == self.ignored[-1]:
            self.ignored.pop()
        elif tag in self.blocks and not self.ignored:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)


def _source_text(page: Page) -> str:
    raw = page.body.decode("utf-8-sig", errors="replace")
    if page.content_type == "text/plain":
        return raw
    if page.content_type not in {"text/html", "application/xhtml+xml"}:
        raise FetchError("Source is not supported HTML, text, or known metadata JSON")
    try:
        from trafilatura import extract
    except ImportError:
        extract = None
    if extract is not None:
        try:
            extracted = extract(raw, include_comments=False)
        except Exception:
            # Keep parser failures in the optional backend from skipping other sources.
            extracted = None
        if extracted:
            return extracted
    parser = VisibleText()
    parser.feed(raw)
    return "".join(parser.parts)


def _ranked_excerpt(text: str, field: str, match: list[str], used: set[str]) -> str | None:
    terms = FIELD_TERMS[field]
    normalized_matches = [term.casefold() for term in match]
    ranked = []
    for line in text.splitlines():
        line = " ".join(line.split())
        lowered = line.casefold()
        if lowered.strip(": .") in terms:
            continue
        positions = [position for term in terms if (position := lowered.find(term)) != -1]
        if not positions:
            continue
        anchors = [position for term in normalized_matches if (position := lowered.find(term)) != -1]
        start = max(0, min(anchors or positions) - 78)
        snippet = line[start:start + 215]
        snippet = ("…" if start else "") + snippet + ("…" if start + 215 < len(line) else "")
        if snippet not in used:
            ranked.append((2 * len(anchors) + len(positions), snippet))
    return max(ranked, key=lambda match_and_text: match_and_text[0])[1] if ranked else None


def _metadata(page: Page) -> tuple[str | None, dict | None]:
    url = urlsplit(page.url)
    parts = url.path.strip("/").split("/")
    if url.hostname == CODE_REGISTRIES["npm"] and len(parts) == 2:
        item = _json(page)
        return f"npm:{unquote(parts[0])}", {
            "release": _short(item.get("version"), 64), "license": _short(item.get("license"), 120),
            "compatibility": _short(_object(item.get("engines")).get("node"), 100),
        }
    if url.hostname == CODE_REGISTRIES["pypi"] and parts[:1] == ["pypi"] and parts[-1:] == ["json"] and len(parts) >= 3:
        item = _object(_json(page).get("info"))
        return f"pypi:{parts[1]}", {
            "release": _short(item.get("version"), 64),
            "license": _short(item.get("license_expression"), 120) or _short(item.get("license"), 120),
            "compatibility": _short(item.get("requires_python"), 100),
        }
    if url.hostname == "api.github.com" and len(parts) >= 4 and parts[0] == "repos" and parts[3] == "releases":
        item = _json(page)
        tag = _short(item.get("tag_name"), 64)
        return "github:" + "/".join(parts[1:3]).casefold(), {
            "release": {"tag": tag, "published_at": _short(item.get("published_at"), 32)} if tag else None,
        }
    return None, None


def verify_sources(urls, fields, fetcher, *, match=(), candidate_id=None):
    results = []
    warnings = []
    for url in dict.fromkeys(urls):
        try:
            safe_url = public_url(url)
        except FetchError as error:
            warnings.append(str(error))
            continue
        try:
            page = fetcher(safe_url)
            source_id, metadata = _metadata(page)
            used = set()
            source_text = _source_text(page) if metadata is None else ""
            for field in fields:
                excerpt = _ranked_excerpt(source_text, field, match, used) if len(used) < 2 else None
                if excerpt:
                    used.add(excerpt)
                results.append(record(
                    candidate_id or source_id or safe_url, field, (metadata or {}).get(field),
                    page.url, page.fetched_at, excerpt=excerpt,
                ))
            if metadata is None and not source_text.strip():
                warnings.append(f"{safe_url}: No readable text. Check the source using an available web tool.")
        except FetchError as error:
            warnings.append(f"{safe_url}: {error}")
            results.extend(record(candidate_id or safe_url, field, None, safe_url) for field in fields)
    if candidate_id:
        licenses = [row for row in results if row["field"] == "license" and row["value"]]
        if len({row["value"].casefold() for row in licenses}) > 1:
            for row in licenses:
                row["status"] = "conflict"
    return results, warnings
