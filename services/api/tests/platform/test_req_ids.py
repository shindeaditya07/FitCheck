"""The requirement-ID check: cited IDs must exist, and (optionally) a phase must be tested."""

from pathlib import Path

import pytest

from scripts.check_req_ids import (
    SPEC_PATH,
    check,
    cited_ids,
    defined_ids,
    main,
    tagged_ids,
)


def fake(number: int) -> str:
    """An ID that is not in the spec, built at run time so this file does not cite it."""
    return "FR-" + str(number)


NOPE = fake(77)

SPEC = """\
## 8. Functional Requirements

| ID | Phase | Requirement as built |
|---|---|---|
| FR-01 | 1 | Search a city. |
| FR-02 | 2 | Feedback. |
| FR-03 | 3 | Gap analysis. |

| ID | Serves | Requirement |
|---|---|---|
| DR-01 | NFR-01 | Authentication. |

| ID | Label |
|---|---|
| NFR-01 | Privacy |

| ELIG-01 | BRD FR-01 | Sleeveless rule | "text" |
"""


def make_repo(root: Path, files: dict[str, str] | None = None, spec: str | None = SPEC) -> Path:
    if spec is not None:
        (root / SPEC_PATH).parent.mkdir(parents=True, exist_ok=True)
        (root / SPEC_PATH).write_text(spec, encoding="utf-8")
    for name, text in (files or {}).items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def test_defined_ids_reads_every_table_row_with_its_phase() -> None:
    defined = defined_ids(SPEC)
    assert set(defined) == {"FR-01", "FR-02", "FR-03", "DR-01", "NFR-01", "ELIG-01"}
    assert defined["FR-01"] == 1
    assert defined["FR-03"] == 3
    assert defined["DR-01"] is None  # only FRs carry a phase


def test_ids_mentioned_inside_a_row_are_not_definitions() -> None:
    # DR-05 "serves" FR-09: the mention does not make FR-09 a defined ID.
    assert set(defined_ids("| DR-05 | FR-09 | Strip EXIF. |\n")) == {"DR-05"}


def test_cited_ids_finds_ids_in_code_tests_and_docs(tmp_path: Path) -> None:
    repo = make_repo(
        tmp_path,
        {
            "services/api/rules/engine.py": "# implements FR-07 and ELIG-02\n",
            "docs/notes.md": "See NFR-04.",
            "evals/datasets/cases.jsonl": '{"expected_rules": ["ELIG-01"]}\n',
        },
    )
    cited = cited_ids(repo)
    assert set(cited) >= {"FR-07", "ELIG-02", "NFR-04", "ELIG-01"}
    assert cited["FR-07"] == ["services/api/rules/engine.py"]


def test_placeholders_and_longer_tokens_are_not_ids(tmp_path: Path) -> None:
    repo = make_repo(
        tmp_path,
        {"docs/a.md": "Use FR-nn and NFR-nn. Also XFR-01, FR-012 and PREFR-03 are not IDs."},
    )
    assert set(cited_ids(repo)) <= set(defined_ids(SPEC))  # only the spec's own IDs


def test_generated_and_vendored_folders_are_skipped(tmp_path: Path) -> None:
    repo = make_repo(
        tmp_path,
        {
            ".venv/lib/x.py": fake(99),
            "node_modules/pkg/index.js": fake(98),
            ".git/config": fake(97),
            "uv.lock": fake(96),
            "services/api/__pycache__/x.py": fake(95),
        },
    )
    assert set(cited_ids(repo)) <= set(defined_ids(SPEC))  # only the spec's own IDs


def test_binary_and_unknown_file_types_are_skipped(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    (repo / "docs/brd.pdf").write_bytes(f"%PDF {fake(94)}".encode())
    (repo / "docs/photo.png").write_bytes(f"\x89PNG {fake(93)}".encode())
    assert set(cited_ids(repo)) <= set(defined_ids(SPEC))  # only the spec's own IDs


def test_tagged_ids_reads_req_markers_only(tmp_path: Path) -> None:
    repo = make_repo(
        tmp_path,
        {
            "services/api/tests/test_a.py": (
                '@pytest.mark.req("FR-01")\n'
                "@pytest.mark.req('ELIG-01')\n"
                "def test_a(): ...\n"
                "# FR-02 is only mentioned here\n"
            ),
            "services/api/tests/test_b.py": '@pytest.mark.req( "NFR-01" )\ndef test_b(): ...\n',
        },
    )
    assert tagged_ids(repo) == {"FR-01", "ELIG-01", "NFR-01"}


def test_clean_repo_passes(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"services/api/tests/test_a.py": '@pytest.mark.req("FR-01")\n'})
    assert check(repo) == []


def test_unknown_cited_id_fails_and_names_the_file(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"docs/notes.md": f"This needs {NOPE}."})
    problems = check(repo)
    assert len(problems) == 1
    assert NOPE in problems[0]
    assert "docs/notes.md" in problems[0]


def test_unknown_id_in_a_test_marker_fails(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"services/api/tests/test_a.py": f'@pytest.mark.req("{NOPE}")\n'})
    assert any(NOPE in problem for problem in check(repo))


def test_each_unknown_id_is_reported_once_with_all_its_files(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"docs/a.md": NOPE, "docs/b.md": f"{NOPE} again"})
    problems = check(repo)
    assert len(problems) == 1
    assert "docs/a.md" in problems[0] and "docs/b.md" in problems[0]


def test_phase_check_is_off_unless_asked_for(tmp_path: Path) -> None:
    assert check(make_repo(tmp_path)) == []


def test_phase_check_lists_frs_without_a_tagged_test(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"services/api/tests/test_a.py": '@pytest.mark.req("FR-01")\n'})
    problems = check(repo, phase=2)
    assert len(problems) == 1
    assert "FR-02" in problems[0]
    assert "FR-01" not in problems[0]
    assert "FR-03" not in problems[0]  # phase 3 is not due yet


def test_phase_check_includes_earlier_phases(tmp_path: Path) -> None:
    repo = make_repo(tmp_path, {"services/api/tests/test_a.py": '@pytest.mark.req("FR-02")\n'})
    assert "FR-01" in check(repo, phase=2)[0]


def test_phase_check_ignores_non_fr_ids(tmp_path: Path) -> None:
    repo = make_repo(
        tmp_path,
        {"services/api/tests/test_a.py": '@pytest.mark.req("FR-01")\n'},
    )
    # DR-01, NFR-01 and ELIG-01 are defined but untested: only FRs are required.
    assert check(repo, phase=1) == []


def test_missing_spec_fails(tmp_path: Path) -> None:
    assert "not found" in check(make_repo(tmp_path, spec=None))[0]


def test_spec_with_no_ids_fails(tmp_path: Path) -> None:
    problems = check(make_repo(tmp_path, spec="# empty\n"))
    assert "no requirement IDs" in problems[0]


def test_main_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    good = make_repo(tmp_path / "good")
    assert main(good) == 0
    assert "req-ids OK" in capsys.readouterr().out

    bad = make_repo(tmp_path / "bad", {"docs/a.md": NOPE})
    assert main(bad) == 1
    assert NOPE in capsys.readouterr().err


def test_main_rejects_a_bad_phase(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(make_repo(tmp_path), phase=0) == 1
    assert "phase" in capsys.readouterr().err


def test_real_repo_cites_only_defined_ids() -> None:
    """The repo we are in must pass its own check (no phase coverage yet)."""
    root = Path(__file__).resolve().parents[4]
    assert check(root) == []
