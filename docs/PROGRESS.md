# Progress

| Phase | Status | Notes |
|-------|--------|-------|
| 1 - Setup and PDF extraction | Done, awaiting approval | PyMuPDF recommended. Outputs in `data/processed/`. PyMuPDF extracts "ال يجوز" 10 times. pdfplumber stores the text reversed: 0 raw matches, and 10 "ال يجوز" after reversing each line. Page 3 shows "لا يجوز", so the error is in the PDF text layer. Details in [phase1_report.md](phase1_report.md). Orchestrator review: round 2 ready to approve ([phase1_review.md](reviews/phase1_review.md)). `pip check` passes, `.gitignore` covers `.pytest_cache/`, visual evidence in [docs/evidence/](evidence/phase1_page3.png). |
| 2 - Cleaning and chunking | Not started | |
| 3 - Embeddings and vector DB | Not started | |
| 4 - Basic RAG | Not started | |
| 5 - Evaluation | Not started | |
| 6 - Improvements | Not started | |
| 7 - LangGraph agent | Not started | |
| 8 - FastAPI + Docker | Not started | |
| 9 - Kubernetes deployment + README for GitHub | Not started | |
