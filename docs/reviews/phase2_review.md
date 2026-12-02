# Phase 2 review (round 4)

Verdict: ready to approve

## Done-when criteria (SPEC Phase 2)

- OK: `data/processed/chunks.json` has 127 chunks and all 54 articles; original text remains and each chunk has `text_normalized`.
- OK: The exact "اال" count is 240 before cleaning and 0 after cleaning; the rule replaces it anywhere in a word.
- OK: The Phase 2 test covers `باالضافة` -> `بالاضافة` and `للحاالت` -> `للحالات`, and asserts no "اال" remains in the cleaned law.
- OK: The start-of-word "اال" and "واال" counts fall from 180 and 36 to 0; split words are joined only when the complete form occurs elsewhere in the cleaned reference (240 occurrences).
- OK: The Arabic normalizer maps the requested letters and removes diacritics/tatweel; focused tests check it and preserve the original chunk text.
- OK: `docs/phase2_report.md` gives the measured counts and five joined-word examples.
- OK: The Phase 2 tests prove "لا يجوز" appears and "ال يجوز" does not after cleaning; all 18 project tests pass.
- OK: Chunks retain article, paragraph, source and page metadata. All article numbers 1-54 are present.

## Facts and citations

- OK: Article 1 (`المادة 1`) and article 47 remain in the chunk set; the article-coverage test confirms all 54 extracted article numbers.
- OK: Report counts match the generated output and test result (10 / 0 for "لا يجوز" / "ال يجوز"; 127 chunks; 18 tests passing).

## AGENTS.md rules

- OK: Dependencies: `src/chunk_law.py` imports `pymupdf` (listed in `requirements.txt`) and `json`/`re`/`pathlib` (standard library). `pip check` passes.
- OK: Tests in `tests/`, run with pytest (16 passed).
- OK: Visual evidence saved in `docs/evidence/`.
- OK: Phase 3 not started.

## MINOR

- MINOR: Paragraph letters are taken as written in the PDF text layer. Some may be in the wrong place (already noted in Phase 1).
- MINOR: Page footers and number-only lines stay in the chunk text.

Phase 3 was not started.
