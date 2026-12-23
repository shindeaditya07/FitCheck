"""Fail if gendered words appear in user-facing copy (NFR-06, AGENTS.md "Copy check word list").

Scans UI strings, enum labels, prompts, seed-gallery metadata and model reasons in fixtures,
case-insensitive, whole words. Docs are not scanned: they quote the word list on purpose.
False positives go in scripts/copy_check_allow.txt, one per line, with a reason:

    <path relative to the repo root> | <word> | <reason>

Run: python scripts/copy_check.py   (or: make copy-check)
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

WORDS = (
    "he she him her his hers himself herself "
    "man men woman women male female "
    "guy guys girl girls boy boys lady ladies gentleman gentlemen "
    "menswear womenswear men's women's mens womens "
    "masculine feminine unisex"
).split()

# Where user-facing copy lives. Paths that do not exist yet are skipped, so the check passes
# before the frontend exists and starts covering each location the day it appears.
SCAN_PATHS = (
    "apps/web/src/copy",
    "services/api/prompts",
    "services/api/rules/rules_table.yaml",
    "evals/datasets",
    "evals/fixtures",
    "seed",
)
TEXT_SUFFIXES = {".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".ts", ".tsx", ".py"}
ALLOW_FILE = Path("scripts/copy_check_allow.txt")

# Longest first so "men's" is found as one word, not as "men" followed by "'s".
_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])("
    + "|".join(sorted((re.escape(w) for w in WORDS), key=len, reverse=True))
    + r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    word: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: gendered word {self.word!r}"


def load_allowlist(root: Path) -> tuple[set[tuple[str, str]], list[str]]:
    """Return ({(path, lowercase word)}, problems). Every entry must carry a reason."""
    allowed: set[tuple[str, str]] = set()
    problems: list[str] = []
    allow_path = root / ALLOW_FILE
    if not allow_path.exists():
        return allowed, problems
    for number, raw in enumerate(allow_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 3 or not all(parts):
            problems.append(f"{ALLOW_FILE.as_posix()}:{number}: need 'path | word | reason'")
            continue
        allowed.add((parts[0], parts[1].lower()))
    return allowed, problems


def _files(root: Path) -> list[Path]:
    found: list[Path] = []
    for entry in SCAN_PATHS:
        target = root / entry
        if target.is_file():
            found.append(target)
        elif target.is_dir():
            found.extend(
                p for p in sorted(target.rglob("*")) if p.is_file() and p.suffix in TEXT_SUFFIXES
            )
    return found


def scan(root: Path) -> tuple[list[Finding], list[str]]:
    """Return (findings that are not allowlisted, allowlist problems)."""
    allowed, problems = load_allowlist(root)
    findings: list[Finding] = []
    for path in _files(root):
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), start=1):
            for match in _PATTERN.finditer(line):
                word = match.group(1)
                if (relative, word.lower()) not in allowed:
                    findings.append(Finding(relative, number, word))
    return findings, problems


def main(root: Path) -> int:
    findings, problems = scan(root)
    for problem in problems:
        print(f"copy-check: {problem}", file=sys.stderr)
    for finding in findings:
        print(f"copy-check: {finding}", file=sys.stderr)
    if findings or problems:
        return 1
    print("copy-check: no gendered words found")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(__file__).resolve().parents[1]))
