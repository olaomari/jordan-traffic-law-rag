# Phase 3 report - Embeddings and vector search

## Chunking and indexing

- `src/chunk_law.py` splits article 2 into one chunk per definition and splits other oversized chunks at numbered-item or sentence boundaries. Each chunk preserves its article number and has a sequential `part` field.
- The law now produces 180 chunks covering all 54 articles. BGE-M3 tokenization reports a maximum of 386 tokens per chunk, below the 400-token target and the model's 512-token input limit.
- Both chunk text and user queries pass through `normalize_arabic()` (أ/إ/آ -> ا, ى -> ي, remove tatweel and diacritics). Original chunk text remains available for display and citations.
- BGE-M3 (`BAAI/bge-m3`) dense embeddings are stored in the local Chroma cosine index at `data/processed/chroma_db/`.

## Manual cleaning regression check

The full generated chunk file was searched after a manual search test exposed text-layer errors. Before counts are from the pre-fix chunks, except `وال تزيد`, which is counted in the PDF extraction because the existing cleaner already fixed its contiguous occurrences. After counts are from the regenerated clean text and chunks.

| Error pattern | Before | After |
|---|---:|---:|
| Incorrect `إلا من العام` | 1 | 0 |
| Malformed `اآل...` forms | 10 | 0 |
| Raw `وال تزيد` negation phrases | 13 | 0 (`ولا تزيد`: 14 correct phrases) |
| Article 31 scrambled penalty phrase | 1 phrase / 2 attached numbers | 0 |
| Article 32 reversed exception clause | 1 | 0 |
| `الجر ا او لرفع` split | 1 | 0 |
| Arabic-letter/digit adjacency errors | 2 | 0 |

The repair uses known full phrases, restores article 31's `عن (50)` and `على (100)` number positions, and spaces numeric boundaries. Chunks still cover all 54 articles; the largest chunk remains 386 BGE-M3 tokens. The Chroma index was rebuilt from the corrected chunks.

Build and search with:

```powershell
.\.venv\Scripts\python.exe src\chunk_law.py
.\.venv\Scripts\python.exe src\vector_search.py build
.\.venv\Scripts\python.exe src\vector_search.py search "هل يلزم تقديم عقد تأمين لتجديد ترخيص المركبة؟"
```

## Sample retrieval

Each question was sent through BGE-M3 and Chroma; the table shows the top result. The expected articles were checked against the current-law chunks in `data/processed/chunks.json`.

| Sample question | Expected article | Retrieved article |
|---|---:|---:|
| هل يلزم تقديم عقد تأمين لتجديد ترخيص المركبة؟ | 5 | 5 |
| هل يجوز قيادة المركبة دون رخصة قيادة سارية المفعول؟ | 15 | 15 |
| هل يمكن للسائق الذي يحمل رخصة أجنبية قيادة مركبة أجنبية في الأردن؟ | 16 | 16 |
| ما عقوبة قيادة المركبة بسرعة تزيد على الحد المقرر بأكثر من خمسين كيلومترا في الساعة؟ | 30 | 30 |
| من يتولى التحقيق في الحوادث المرورية وتنظيم تقاريرها؟ | 47 | 47 |
| ما تعريف المركبة ذات الاستخدام الخاص؟ | 2 | 2 |
| من هو السائق حسب تعريفات القانون؟ | 2 | 2 |

Result: **7 of 7** questions retrieved the expected article as the top result. The index build reported 180 chunk vectors.

## Tests and checks

- `pytest tests\test_phase3_vector_search.py tests\test_phase2_cleaning.py -q`: 18 passed.
- Full `pytest -q`: 26 passed.
- `pip check`: no broken requirements.
- All seven sample questions retrieved their expected top article after the index rebuild.
- The 2023 draft was not used.
