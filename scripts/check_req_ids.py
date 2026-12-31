"""Fail if anything cites a requirement ID that does not exist (spec.md section 15).

The IDs are the BRD's own, as listed in the tables of docs/spec.md section 8 (FR, DR, NFR) and
section 9.3 (ELIG). Every place in the repo that mentions one (code, tests, docs, datasets) must
name an ID that is defined there. With --phase N, every FR of phase N or earlier must also have
at least one test tagged @pytest.mark.req("FR-nn").
"""

import argparse
import re
import sys
from pathlib import Path

SPEC_PATH = Path("docs/spec.md")

ID_PATTERN = r"(?:NFR|FR|DR|ELIG)-\d{2}"
# \b on both sides: "XFR-01" and "FR-012" are not IDs, and neither is the placeholder "FR-nn".
CITATION = re.compile(rf"\b{ID_PATTERN}\b")
# A definition is a table row whose first cell is exactly an ID: "| FR-01 | 1 | ...".
DEFINITION = re.compile(rf"^\|\s*({ID_PATTERN})\s*\|\s*([^|]*?)\s*\|", re.MULTILINE)
MARKER = re.compile(rf"""pytest\.mark\.req\(\s*["']({ID_PATTERN})["']\s*\)""")

SKIP_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
}
SKIP_FILES = {"uv.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock"}
TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".json",
    ".jsonl",
    ".ts",
    ".tsx",
    ".js",
    ".mk",
    ".sql",
    ".txt",
    ".ini",
    ".cfg",
    ".sh",
}
TEXT_NAMES = {"Makefile", "Dockerfile"}


def defined_ids(spec_text: str) -> dict[str, int | None]:
    """Map each ID defined in the spec to its phase (FRs only; other IDs map to None)."""
    defined: dict[str, int | None] = {}
    for match in DEFINITION.finditer(spec_text):
        req_id, second_cell = match.groups()
        phase = int(second_cell) if req_id.startswith("FR-") and second_cell.isdigit() else None
        defined[req_id] = phase
    return defined


def text_files(root: Path) -> list[Path]:
    """Every text file worth scanning, in a stable order."""
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        relative_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in relative_parts[:-1]) or not path.is_file():
            continue
        if path.name in SKIP_FILES:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES:
            found.append(path)
    return found


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def cited_ids(root: Path) -> dict[str, list[str]]:
    """Map each ID mentioned anywhere to the (posix) paths that mention it."""
    cited: dict[str, list[str]] = {}
    for path in text_files(root):
        relative = path.relative_to(root).as_posix()
        for req_id in sorted(set(CITATION.findall(read_text(path)))):
            cited.setdefault(req_id, []).append(relative)
    return cited


def tagged_ids(root: Path) -> set[str]:
    """IDs named by a @pytest.mark.req("...") marker in any Python file."""
    tagged: set[str] = set()
    for path in text_files(root):
        if path.suffix == ".py":
            tagged.update(MARKER.findall(read_text(path)))
    return tagged


def check(root: Path, phase: int | None = None) -> list[str]:
    """Return the problems found; an empty list means every citation is real."""
    try:
        spec_text = (root / SPEC_PATH).read_text(encoding="utf-8")
    except FileNotFoundError:
        return [f"{SPEC_PATH.as_posix()} not found"]

    defined = defined_ids(spec_text)
    if not defined:
        return [f"no requirement IDs found in {SPEC_PATH.as_posix()}"]

    problems = [
        f"{req_id} is cited in {', '.join(files)} but is not defined in {SPEC_PATH.as_posix()}"
        for req_id, files in sorted(cited_ids(root).items())
        if req_id not in defined
    ]

    if phase is not None:
        tagged = tagged_ids(root)
        untested = sorted(
            req_id
            for req_id, req_phase in defined.items()
            if req_phase is not None and req_phase <= phase and req_id not in tagged
        )
        if untested:
            problems.append(
                f"no test tagged @pytest.mark.req(...) for phase {phase} or earlier: "
                + ", ".join(untested)
            )
    return problems


def main(root: Path, phase: int | None = None) -> int:
    if phase is not None and phase < 1:
        print("req-ids: --phase must be 1 or higher", file=sys.stderr)
        return 1
    problems = check(root, phase)
    for problem in problems:
        print(f"req-ids: {problem}", file=sys.stderr)
    if not problems:
        suffix = f" (phase {phase} FRs all tested)" if phase is not None else ""
        print(f"req-ids OK{suffix}")
    return 1 if problems else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--phase",
        type=int,
        default=None,
        help="also require a tagged test for every FR of this phase or earlier",
    )
    args = parser.parse_args()
    sys.exit(main(Path(__file__).resolve().parents[1], args.phase))
