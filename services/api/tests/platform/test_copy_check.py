"""Copy check: gendered words fail the build; whole words only; allowlist needs a reason."""

from pathlib import Path

import pytest

from scripts.copy_check import WORDS, main, scan

pytestmark = pytest.mark.req("NFR-06")


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_clean_repo_passes(tmp_path: Path) -> None:
    write(tmp_path, "apps/web/src/copy/today.ts", 'export const title = "Pick an outfit";')
    findings, problems = scan(tmp_path)
    assert findings == [] and problems == []
    assert main(tmp_path) == 0


def test_missing_scan_paths_are_skipped(tmp_path: Path) -> None:
    assert main(tmp_path) == 0


@pytest.mark.parametrize("word", WORDS)
def test_every_listed_word_is_caught_case_insensitively(tmp_path: Path, word: str) -> None:
    write(tmp_path, "apps/web/src/copy/a.ts", f'const s = "A {word.upper()} thing";')
    findings, _ = scan(tmp_path)
    assert [f.word.lower() for f in findings] == [word]


@pytest.mark.parametrize(
    "text",
    ["other", "this", "there", "shell", "cherry", "mental", "human", "menu", "woman_made_up_id"],
)
def test_words_inside_other_words_are_not_flagged(tmp_path: Path, text: str) -> None:
    write(tmp_path, "services/api/prompts/p.md", f"A {text} here.")
    findings, _ = scan(tmp_path)
    # "woman_made_up_id" contains an underscore, which counts as part of the word.
    assert findings == []


def test_reports_path_and_line(tmp_path: Path) -> None:
    write(tmp_path, "evals/datasets/x.jsonl", '{"a": 1}\n{"reason": "She likes it"}\n')
    findings, _ = scan(tmp_path)
    assert [(f.path, f.line, f.word) for f in findings] == [("evals/datasets/x.jsonl", 2, "She")]
    assert main(tmp_path) == 1


def test_possessive_forms_are_caught(tmp_path: Path) -> None:
    write(tmp_path, "services/api/prompts/p.md", "Browse women's and men's tops.")
    findings, _ = scan(tmp_path)
    assert [f.word for f in findings] == ["women's", "men's"]


def test_allowlist_with_reason_suppresses_one_path_and_word(tmp_path: Path) -> None:
    write(tmp_path, "evals/datasets/x.jsonl", "unisex\n")
    write(tmp_path, "evals/datasets/y.jsonl", "unisex\n")
    write(
        tmp_path,
        "scripts/copy_check_allow.txt",
        "# comment\nevals/datasets/x.jsonl | unisex | quoting a rejected model reason\n",
    )
    findings, problems = scan(tmp_path)
    assert problems == []
    assert [f.path for f in findings] == ["evals/datasets/y.jsonl"]


def test_allowlist_entry_without_reason_is_an_error(tmp_path: Path) -> None:
    write(tmp_path, "scripts/copy_check_allow.txt", "evals/datasets/x.jsonl | unisex |\n")
    _, problems = scan(tmp_path)
    assert len(problems) == 1
    assert main(tmp_path) == 1
