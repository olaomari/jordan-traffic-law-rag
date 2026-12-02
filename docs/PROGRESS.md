# Progress

| Phase | Status | Notes |
|-------|--------|-------|
| 1 - Setup and PDF extraction | Done, awaiting approval | PyMuPDF recommended. Outputs in `data/processed/`. PyMuPDF extracts "ال يجوز" 10 times. pdfplumber stores the text reversed: 0 raw matches, and 10 "ال يجوز" after reversing each line. Page 3 shows "لا يجوز", so the error is in the PDF text layer. Details in [phase1_report.md](phase1_report.md). Orchestrator review: round 2 ready to approve ([phase1_review.md](reviews/phase1_review.md)). `pip check` passes, `.gitignore` covers `.pytest_cache/`, visual evidence in [docs/evidence/](evidence/phase1_page3.png). |
| 2 - Cleaning and chunking | Done, awaiting approval | All 54 articles in [chunks.json](../data/processed/chunks.json) (127 chunks; original and normalized text). "ال يجوز" 10 -> 0, "لا يجوز" 10. Start-of-word "اال" / "واال" forms: 180 / 36 -> 0. Of 907 split-word candidates, 240 joined because their whole form appears elsewhere in cleaned text. Details in [phase2_report.md](phase2_report.md). Review: round 3 ready to approve ([phase2_review.md](reviews/phase2_review.md)). 18 tests pass. |
| 3 - Embeddings and vector DB | Not started | Use `normalize_arabic()` for user queries so they match chunk `text_normalized`; no Phase 3 work has started. Do not widen the known-word list for hamza. |
| 4 - Basic RAG | Not started | |
| 5 - Evaluation | Not started | |
| 6 - Improvements | Not started | |
| 7 - LangGraph agent | Not started | |
| 8 - FastAPI + Docker | Not started | |
| 9 - Kubernetes deployment + README for GitHub | Not started | |
