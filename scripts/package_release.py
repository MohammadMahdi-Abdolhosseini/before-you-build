"""Build release archives and notes from the shared skill."""

import argparse
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/before-you-build")
CODEX = Path(".codex-plugin/plugin.json")
CLAUDE = Path(".claude-plugin/plugin.json")


def build_release(output: Path) -> None:
    codex = json.loads((ROOT / CODEX).read_text(encoding="utf-8"))
    claude = json.loads((ROOT / CLAUDE).read_text(encoding="utf-8"))
    version = codex["version"]
    if version != claude["version"] or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Both plugin manifests must use the same release version.")

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    notes = re.search(rf"^## {re.escape(version)}\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    if not notes or not notes.group(1).strip():
        raise ValueError(f"Missing changelog entry for {version}.")

    skill_files = sorted(
        file.relative_to(ROOT) for file in (ROOT / SKILL).rglob("*")
        if file.is_file() and not file.is_symlink()
        and (file.suffix in {".md", ".py", ".yaml", ".yml"} or file == ROOT / SKILL / "LICENSE")
        and not any(part.startswith(".") or part == "__pycache__" for part in file.relative_to(ROOT / SKILL).parts)
    )
    if SKILL / "SKILL.md" not in skill_files:
        raise ValueError("Missing shared SKILL.md.")

    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(output / "before-you-build-skill.zip", "w", ZIP_DEFLATED) as archive:
        for file in skill_files:
            archive.write(ROOT / file, file.relative_to(SKILL.parent).as_posix())

    icons = {Path(codex["interface"][field]) for field in ("logo", "composerIcon")}
    with ZipFile(output / "before-you-build-codex.zip", "w", ZIP_DEFLATED) as archive:
        for file in [CODEX, Path("LICENSE"), *sorted(icons), *skill_files]:
            archive.write(ROOT / file, file.as_posix())

    (output / "release-notes.md").write_text(notes.group(1).strip() + "\n", encoding="utf-8")
    print(f"v{version}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build_release(parser.parse_args().output)
