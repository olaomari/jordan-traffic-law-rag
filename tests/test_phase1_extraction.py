"""Phase 1 checks: setup files and PDF extraction outputs (see docs/SPEC.md)."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
METHODS = ["pymupdf", "pdfplumber"]


def read_output(method: str) -> str:
    return (PROCESSED / f"traffic_law_2008_{method}.txt").read_text(encoding="utf-8")


def test_requirements_lists_both_libraries():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "pymupdf" in requirements
    assert "pdfplumber" in requirements


def test_gitignore_ignores_venv():
    lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".venv/" in [line.strip() for line in lines]


def test_readme_exists_and_is_not_empty():
    assert (ROOT / "README.md").read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("method", METHODS)
def test_output_saved_as_text_with_arabic_content(method):
    text = read_output(method)
    assert len(text) > 1000
    if method == "pdfplumber":
        # Documented defect: pdfplumber stores Arabic in visual order, so "مادة" appears as "ةدام".
        assert "ةدام" in text and "مادة" not in text, "pdfplumber reversal not detected"
    else:
        assert "مادة" in text


def test_known_la_to_al_bug_is_detected():
    # "لا يجوز" is correct; "ال يجوز" is the known "لا" -> "ال" extraction bug.
    # Phase 1 must detect the bug, so the buggy phrase has to appear in at least one method.
    counts = {m: (read_output(m).count("لا يجوز"), read_output(m).count("ال يجوز")) for m in METHODS}
    assert any(wrong > 0 for _, wrong in counts.values()), f"(correct, buggy) counts: {counts}"


@pytest.mark.parametrize("pattern", [r"االمن", r"الترخي\s+ص"])
def test_known_word_splitting_issues_are_detected(pattern):
    # Whitespace in the pattern also matches the newlines that PyMuPDF uses inside split words.
    found = {m: len(re.findall(pattern, read_output(m))) for m in METHODS}
    assert any(count > 0 for count in found.values()), f"{pattern!r} counts: {found}"
