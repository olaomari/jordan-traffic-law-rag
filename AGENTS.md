# Jordan Traffic Law RAG - Agent Rules

## Project

- A learning project: a RAG system that answers questions in Arabic about the Jordanian Traffic Law (قانون السير الأردني).
- Read `docs/SPEC.md` for requirements and `docs/PROGRESS.md` for current status before doing anything.

## Environment

- Windows + PowerShell. Never use Linux syntax (`&&`, `source`, `mkdir -p`).
- Python via `py`. Virtual env in `.venv`, activate with `.\.venv\Scripts\Activate.ps1`.
- Every library the code imports directly must be added to `requirements.txt`. Indirect dependencies do not need to be listed, but pip check must pass.
- Tests in tests/ and pytest are part of the project.
- `.gitignore` must ignore `.venv/`, `.pytest_cache/` and `__pycache__/`.

## Working rules

- Work on ONE phase at a time. Never start the next phase without my approval.
- Do not change files outside the scope of the current phase.
- Do not invent facts or numbers. If something is unclear, stop and ask me.
- After finishing, update `docs/PROGRESS.md`.
- Explain what you did in simple language, as if I will explain it in a job interview.
- Keep chat replies short (max 15 lines). Report files in docs/ may be longer.
- Visual checks must be saved as evidence in `docs/evidence/`.

## Data rules

- `data/raw/traffic_law_2008.pdf` = the law in force (Law No. 49 of 2008). Main source.
- `data/raw/traffic_law_2023_draft.pdf` = a DRAFT amendment, not confirmed as law. Use only from Phase 6, always tagged as draft.
- Every answer must cite the article number (المادة). If the answer is not in the law, say so. Never guess.
