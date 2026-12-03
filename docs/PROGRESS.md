# Progress

| Phase | Status | Notes |
|-------|--------|-------|
| 1 - Setup and PDF extraction | Done, awaiting approval | PyMuPDF recommended. Outputs in `data/processed/`. PyMuPDF extracts "ال يجوز" 10 times. pdfplumber stores the text reversed: 0 raw matches, and 10 "ال يجوز" after reversing each line. Page 3 shows "لا يجوز", so the error is in the PDF text layer. Details in [phase1_report.md](phase1_report.md). Orchestrator review: round 2 ready to approve ([phase1_review.md](reviews/phase1_review.md)). `pip check` passes, `.gitignore` covers `.pytest_cache/`, visual evidence in [docs/evidence/](evidence/phase1_page3.png). |
| 2 - Cleaning and chunking | Done, awaiting approval | All 54 articles in [chunks.json](../data/processed/chunks.json) (180 chunks; original and normalized text, with sequential `part` metadata). Every chunk is at or below 400 BGE-M3 tokens. Manual review fixes: `إلا من العام` 1 -> 0, malformed `اآل...` 10 -> 0, article 31's scrambled penalty numbers 1 phrase / 2 attached numbers -> 0, Article 32's reversed exception clause 1 -> 0, and `الجر ا او لرفع` 1 -> 0. Exact `اال` anywhere in the law: 240 -> 0. Details in [phase2_report.md](phase2_report.md). Phase 2 change review pending. |
| 3 - Embeddings and vector DB | Done, awaiting approval | BGE-M3 dense embeddings stored in a local Chroma cosine index; chunks and queries use `normalize_arabic()`, with original text retained for display and citations. Rebuilt 180 chunk vectors across all 54 articles (maximum 386 tokens); article 2 has one chunk for each of its 46 definitions. All 7 sample questions retrieved the expected top article after the cleaning fixes. Full suite: 26 passed; `pip check` passes. Details in [phase3_report.md](phase3_report.md); reviewer verdict in [phase3_review.md](reviews/phase3_review.md). |
| 4 - Basic RAG | Not started | |
| 5 - Evaluation | Not started | |
| 6 - Improvements | Not started | |
| 7 - LangGraph agent | Not started | |
| 8 - FastAPI + Docker | Not started | |
| 9 - Kubernetes deployment + README for GitHub | Not started | |
