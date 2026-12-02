# Phase 1 report: PDF extraction (PyMuPDF vs pdfplumber)

Source: `data/raw/traffic_law_2008.pdf` (Law No. 49 of 2008).
Outputs: `data/processed/traffic_law_2008_pymupdf.txt` and `data/processed/traffic_law_2008_pdfplumber.txt`.
Produced by `src/extract_pdf.py`.

## 1. Examples (3 per method)

### PyMuPDF

1. **"ال" instead of "لا"** (article 2, paragraph ب):
   `ب. ال يجوز استعمال اي مركبة في المملكة ...`
   The correct text is "لا يجوز".
2. **Word split across lines**:
   `ادارة الترخي` followed by a new line with `ص`.
   The correct word is "الترخيص".
3. **Digits glued to "المادة" and to words**:
   `المادة1` (article 1) and `لسنة2008` (inside the law name).

### pdfplumber

1. **Reversed characters, so the phrase is stored as "زوجي لا"**:
   raw line: `. اهل ةررقملا تاحوللا لمحتو ةصخرمو ةلجسم نكت مل ام ةكلمملا يف ةبكرم يا لامعتسا زوجي لا .ب`
   after reversing the line: `ب. ال يجوز استعمال اي مركبة في المملكة ما لم تكن مسجلة ومرخصة وتحمل اللوحات المقررة لها .`
2. **Reversed digits**:
   raw: `17/8/2008 خيراتب ...`
   after reversing the line: `... بتاريخ 8002/8/71`. The date and year are reversed.
3. **Reversed parentheses and words in reversed order**:
   raw: `... لمعيو )2008 ةنسل ريسلا نوناق( نوناقلا اذه ىمسي`
   after reversing the line: `يسمى هذا القانون (قانون السير لسنة 8002) ويعمل به ...`
   The parentheses are mirrored in the raw text, and the year is reversed after reversal.

## 2. Phrase counts

| Method | Raw "لا يجوز" | Raw "ال يجوز" | After reversing each line: "لا يجوز" | After reversing each line: "ال يجوز" |
|---|---|---|---|---|
| PyMuPDF | 0 | 10 | not applicable | not applicable |
| pdfplumber | 0 | 0 | 0 | 10 |

**Why pdfplumber differs.** pdfplumber writes Arabic in visual order, so each phrase is stored reversed. The raw text contains "زوجي لا" 10 times. Reversing each line turns it into "ال يجوز" 10 times. So after reversal, both methods show the same 10 "ال يجوز" and no "لا يجوز". The raw counts of 0 are a storage-order effect, not a correct result.

## 3. Known issues

| Issue | PyMuPDF | pdfplumber |
|---|---|---|
| "ال" instead of "لا" (e.g., "ال يجوز") | 10 occurrences | 10 occurrences (after reversal) |
| "االمن" instead of "الامن" | 8 occurrences | 0 in raw text; the reversed form was not checked |
| Words split across lines (e.g., "الترخي / ص") | Present (example above) | Not checked |
| Digits glued to "المادة" (e.g., "المادة1") | 57 occurrences of "المادة" + digit | Not glued, but digits are reversed after line reversal |
| Parentheses split across lines | 35 lines where "(" is not closed on the same line (heuristic count) | Parentheses are mirrored in raw text |
| Reversed characters | No | Yes, the whole text is in visual order |
| Reversed digits (e.g., 2008 → 8002) | No | Yes, after line reversal |

## 4. Visual check

Page 3 of the PDF was checked visually and shows "لا يجوز". The error is therefore in the PDF text layer that both extractors read, not in the document image. The rendered page is saved as [phase1_page3.png](evidence/phase1_page3.png).

## 5. Recommendation

Use **PyMuPDF**.

- Its text is in logical reading order, so Arabic words read correctly without extra processing.
- Digits and parentheses keep the correct direction, except the glued-digit issue.
- pdfplumber needs every line reversed before the Arabic reads correctly, and that reversal breaks digits (2008 → 8002, dates) and flips parentheses. Fixing that would add a second, risky cleaning step.
- Both methods share the "ال" error, so Phase 2 must fix it (and "االمن", glued digits, and split lines) whichever method is used.
