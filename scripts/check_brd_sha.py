"""Fail if the BRD PDF no longer matches the hash recorded in .brd_lock (spec.md section 15)."""

import hashlib
import json
import sys
from pathlib import Path

PDF_PATH = Path("docs/FitCheck_Business_Requirements_Document.pdf")
LOCK_NAME = ".brd_lock"


def check(root: Path) -> list[str]:
    """Return the problems found; an empty list means the lock holds."""
    try:
        lock = json.loads((root / LOCK_NAME).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"{LOCK_NAME} not found"]
    except ValueError:
        return [f"{LOCK_NAME} is malformed: not valid JSON"]

    if not isinstance(lock, dict) or not all(
        isinstance(lock.get(key), str) and lock[key] for key in ("sha256", "version")
    ):
        return [f"{LOCK_NAME} is malformed: needs non-empty 'sha256' and 'version' strings"]

    try:
        actual = hashlib.sha256((root / PDF_PATH).read_bytes()).hexdigest()
    except FileNotFoundError:
        return [f"BRD not found at {PDF_PATH.as_posix()}"]

    if actual != lock["sha256"]:
        return [
            f"BRD v{lock['version']} does not match {LOCK_NAME}: "
            f"expected {lock['sha256']}, got {actual}"
        ]
    return []


def main(root: Path) -> int:
    problems = check(root)
    for problem in problems:
        print(f"brd-check: {problem}", file=sys.stderr)
    if not problems:
        print("brd-check: BRD lock OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(Path(__file__).resolve().parents[1]))
