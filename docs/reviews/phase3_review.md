# Phase 3 review (round 3)

Verdict: ready to approve

## Done-when criteria (SPEC Phase 3)

- OK: BGE-M3 (`BAAI/bge-m3`) creates dense chunk and query embeddings.
- OK: Chroma stores the vectors and searches with cosine distance.
- OK: Chunks and queries both use `normalize_arabic()`; results retain the original text and article, paragraph, source and page.
- OK: The rebuilt index contains all 180 chunks across 54 articles; the maximum chunk is 386 BGE-M3 tokens.
- OK: All seven sample questions retrieve their expected top article after the text corrections and index rebuild.

## Manual cleaning regression check

- OK: `إلا من العام` no longer appears; the specific known-phrase correction preserves `الأمن العام`.
- OK: All 10 malformed `اآل...` forms in the chunks are corrected to `الآ...`.
- OK: The scrambled article 31 penalty text now reads `لا تقل عن (50) خمسين دينارا ولا تزيد على (100) مائة دينار`; no number remains attached to an Arabic word.
- OK: The Article 32 exception clause was verified against the source page and restored to the end of item 1; items 2 and 3 remain in order.
- OK: `الجر ا او لرفع` is corrected to `الجر او الرفع`.
- OK: `وال تزيد` raw forms are corrected as `ولا تزيد` using the known negation-verb list.

## Facts and citations

- OK: Articles 5, 15, 16, 30 and 47 in the sample retrieval report match the current-law content; article 2 retains both sample definitions.
- OK: The 2023 draft was not used.

## AGENTS.md rules and tests

- OK: The full suite passes (26 tests), and `pip check` reports no broken requirements.
- OK: Phase 4 was not started; Phase 3 remains awaiting user approval.

## MINOR

- None.

Phase 3 is ready to approve.
