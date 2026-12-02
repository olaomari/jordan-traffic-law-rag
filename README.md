# Jordan Traffic Law RAG

A learning project: a RAG system that answers Arabic questions about the Jordanian Traffic Law (قانون السير الأردني), with answers that cite the article number (المادة).

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Data

- `data/raw/traffic_law_2008.pdf`: the law in force (Law No. 49 of 2008). Main source.
- `data/raw/traffic_law_2023_draft.pdf`: a draft amendment, not confirmed as law. Used only from Phase 6, always tagged as draft.

## Phase 1: PDF extraction

Extracts the 2008 law with PyMuPDF and pdfplumber and saves both outputs to `data/processed/`:

```powershell
py src\extract_pdf.py
```

See `docs/PROGRESS.md` for the comparison and the chosen method.
