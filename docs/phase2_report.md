# Phase 2 report - Cleaning and chunking

Plain-language summary: Phase 1 gave us raw text from the PDF. Phase 2 fixes the most common broken parts of that text with small, targeted rules, then cuts the text into chunks (one chunk per article, or per lettered paragraph inside an article). Each chunk has the article number, the paragraph letter, the source file and the page number.

## Files

- [src/clean_text.py](../src/clean_text.py): the cleaning rules and `normalize_arabic()` helper.
- [src/chunk_law.py](../src/chunk_law.py): reads the PDF page by page, cleans each page, and writes the chunks.
- [tests/test_phase2_cleaning.py](../tests/test_phase2_cleaning.py): 8 tests (see Tests below).
- `data/processed/traffic_law_2008_clean.txt`: the cleaned full text.
- `data/processed/chunks.json`: 180 chunks, covering articles 1 to 54.
- [docs/evidence/phase2_page1.png](evidence/phase2_page1.png): page 1 of the PDF, used to check the fixes.

## Results

| Check | Before | After |
|-------|--------|-------|
| "ال يجوز" (wrong) | 10 | 0 |
| "لا يجوز" (correct) | 0 | 10 |
| Negation fixes "ال/لا" before negated verbs | 53 matches | 0 |
| Article headings "المادة N" | 54 | 54 (no change in count; spacing fixed) |
| Articles in chunks.json | - | 54 of 54 (1 to 54, no gaps) |
| Exact "اال" substring anywhere in the law | 240 | 0 |
| Words starting with "اال" | 180 | 0 |
| Words starting with "واال" | 36 | 0 |
| Split-word candidates on line breaks | 907 | 240 joined occurrences, 185 distinct forms |

The 53 negation matches include "وال" and "فال" forms, which are fixed to "ولا" and "فلا".

## Fixes with examples (before -> after)

Examples come from the PyMuPDF text in [traffic_law_2008_pymupdf.txt](../data/processed/traffic_law_2008_pymupdf.txt). Line breaks are shown as "\n".

1. **"ال" -> "لا" before negated verbs** (`fix_negations`)
   - Before: `ما ال يزيد على تسعة اشخاص`
   - After: `ما لا يزيد على تسعة اشخاص`
   - Only a standalone "ال" (or "وال" / "فال") before a listed verb changes. Words such as "الكتاب" are not touched.

2. **Words split across a line break** (`join_line_breaks`, data-driven)
   - Two fragments are joined only if their concatenated form occurs as a whole word elsewhere in the cleaned text. Otherwise the line break stays.
   - The full scan found 907 line-break candidates; 240 occurrences were joined (185 distinct forms). Examples:
   - `ل` + `م` -> `لم`
   - `الترخي` + `ص` -> `الترخيص`
   - `استع` + `مال` -> `استعمال`
   - `مجهز` + `ة` -> `مجهزة`
   - `فا` + `رغة` -> `فارغة`
   - Not joined when the concatenated word is absent from the cleaned reference: `ادنا` + `ه`, `ن` + `شره`, and `ال` + `قرينة`.

3. **Known wrong words** (`fix_known_words`; list unchanged)
   - `االصالح` -> `الاصلاح`: before `صاحب المحل او ورشة االصالح`, after `صاحب المحل او ورشة الاصلاح`
   - `ثالثين` -> `ثلاثين`: before `مرور ثالثين يوما`, after `مرور ثلاثين يوما`
   - `االمن` -> `الأمن`: before `مديرية االمن العام`, after `مديرية الأمن العام`
   - `االدارة` -> `الإدارة`: before `االدارة المختصة`, after `الإدارة المختصة`
   - `االحكام` -> `الأحكام`: before `تحدد االحكام والشروط`, after `تحدد الأحكام والشروط`
   - `الحاالت` -> `الحالات`: before `الحاالت التالية`, after `الحالات التالية`
   - Whole known phrases are corrected instead of changing every standalone `اال` token:
     - `اال في` -> `إلا في`
     - `اال من قبل` -> `إلا من قبل`
     - `افراد اال\nمن العام` -> `افراد الأمن العام`
   - The generic `اال` -> `إلا` word correction was removed because it corrupted the split phrase `الأمن العام`.

4. **Space between "المادة" and its number** (`fix_article_spacing`)
   - Before: `المادة1` -> After: `المادة 1`
   - Before: `المادة` on one line and `47` on the next -> After: `المادة 47` (article 47)

5. **Double alef anywhere in a word** (`fix_double_alef`)
   - Rule: replace every `اال` substring with `الا`. Examples: `االستعمال` -> `الاستعمال`, `باالضافة` -> `بالاضافة`, `للحاالت` -> `للحالات`.
   - The exact `"اال"` count in the raw law text was 240; after cleaning it is 0.
   - The raw text had 180 words starting with "اال" and 36 starting with "واال"; after cleaning, both counts are 0.

6. **Other manual-review corrections**
   - `اآللة` -> `الآلة`, and other `اآل` forms -> `الآل...`: 10 malformed forms -> 0.
   - `وال تزيد` -> `ولا تزيد`: 13 raw occurrences -> 0 incorrect occurrences after cleaning (14 correct `ولا تزيد` phrases in the cleaned text).
   - The scrambled article 31 penalty text was restored to `لا تقل عن (50) خمسين دينارا ولا تزيد على (100) مائة دينار`: 1 malformed phrase / 2 attached numbers -> 0.
   - Article 32's reversed text was restored to `إلا إذا دفع المخالف قيمة الحد الأدنى من المخالفة فورا`; the original page confirms it continues item 1 before item 2.
   - `الجر ا او لرفع` -> `الجر او الرفع`: 1 occurrence -> 0.
   - Across all chunks, Arabic-digit and digit-Arabic adjacency errors: 2 -> 0.

7. **Arabic normalization** (`normalize_arabic`)
   - Maps أ / إ / آ to ا and ى to ي, and removes tatweel and Arabic diacritics.
   - The original chunk text is preserved in `text`; `text_normalized` stores the normalized version.
   - The same helper is available for user queries in Phase 3. User-query handling is not part of Phase 2.

## Chunking

- The file is read page by page, so every chunk has the page where it starts.
- A chunk starts at each heading line `المادة N`. A chunk starts again at each lettered paragraph (`أ .`, `ب.`, ...).
- Metadata: `article_number`, `paragraph` (the letter, or null when the article has no lettered paragraphs), `source` (`traffic_law_2008.pdf`), `page`, `text`, and `text_normalized`.
- The title and publication text before article 1 is not in any chunk.
- Result: 127 chunks, 54 articles, article numbers 1 to 54 with no gaps. Article 47 is present.

## Tests

- 15 tests in [tests/test_phase2_cleaning.py](../tests/test_phase2_cleaning.py). They cover: known negation phrases (including "وال تزيد"); the split "الأمن العام" phrase; malformed alif-madda forms; the known "الجر او الرفع" phrase; article 31 penalty number order and spacing; the Article 32 exception clause; normal words starting with "ال" unchanged; line-break joining; Arabic normalization; preservation of original chunk text; article spacing; "لا يجوز" present and "ال يجوز" absent; all 54 articles in chunks.
- `pytest`: 26 passed (8 from Phase 1, 15 from Phase 2 and 3 from Phase 3). `pip check`: no broken requirements.

## Visual check

- [phase2_page1.png](evidence/phase2_page1.png) shows the printed page 1. It confirms "المادة 1", "ما لا يزيد على تسعة" and "ما لم تدل القرينة" as printed. At 110 dpi I could not confirm the hamza in "الأمن" from the image.
- [phase2_article32_source.png](evidence/phase2_article32_source.png) confirms the Article 32 wording and that the exception clause continues item 1 before item 2.

## Limits (known and not fixed)

- **Normalization is a retrieval form, not a spelling repair.** The original `text` remains intact; Phase 3 should apply `normalize_arabic()` to user queries too. No entries were added to the known-word list for hamza.
- **Split words without a matching whole word in the cleaned text stay split.** This is intentional; 667 of the 907 candidates were not joined.
- **Paragraph letters come from the PDF text layer as they are.** Phase 1 already noted that some letters are in the wrong place. Chunks use the letter as written.
- Page footers and number-only lines (for example `1`, `2`) stay in the chunk text.
- The `page` value is the page where the chunk starts. A chunk that continues on the next page keeps the first page.

## Next step

Phase 3 (embeddings and vector DB) is not started. It needs your approval first.
