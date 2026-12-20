"""The BRD lock: the check must fail loudly whenever the PDF and .brd_lock disagree."""

import hashlib
import json
from pathlib import Path

import pytest

from scripts.check_brd_sha import PDF_PATH, check, main

PDF_BYTES = b"%PDF-1.7 pretend requirements"


def make_repo(root: Path, lock: str | None, pdf: bytes | None = PDF_BYTES) -> Path:
    if pdf is not None:
        (root / PDF_PATH).parent.mkdir(parents=True)
        (root / PDF_PATH).write_bytes(pdf)
    if lock is not None:
        (root / ".brd_lock").write_text(lock, encoding="utf-8")
    return root


def lock_for(data: bytes, version: str = "0.1") -> str:
    return json.dumps({"sha256": hashlib.sha256(data).hexdigest(), "version": version})


def test_matching_lock_passes(tmp_path: Path) -> None:
    assert check(make_repo(tmp_path, lock_for(PDF_BYTES))) == []


def test_changed_pdf_fails(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, lock_for(PDF_BYTES), pdf=PDF_BYTES + b" edited")
    assert "does not match" in check(repo)[0]


def test_missing_pdf_fails(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, lock_for(PDF_BYTES), pdf=None)
    assert "BRD not found" in check(repo)[0]


def test_missing_lock_fails(tmp_path: Path) -> None:
    assert ".brd_lock not found" in check(make_repo(tmp_path, lock=None))[0]


@pytest.mark.parametrize(
    "lock",
    [
        "not json",
        "[]",
        "{}",
        '{"sha256": "abc"}',
        '{"sha256": 1, "version": "0.1"}',
        '{"sha256": "abc", "version": ""}',
    ],
)
def test_malformed_lock_fails(tmp_path: Path, lock: str) -> None:
    assert "malformed" in check(make_repo(tmp_path, lock))[0]


def test_exit_codes(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, lock_for(PDF_BYTES))
    assert main(repo) == 0
    (repo / PDF_PATH).write_bytes(b"tampered")
    assert main(repo) == 1


def test_committed_lock_matches_committed_brd() -> None:
    assert check(Path(__file__).resolve().parents[4]) == []
