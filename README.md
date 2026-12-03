# Jordan Traffic Law RAG

A learning project: a RAG system that answers Arabic questions about the Jordanian Traffic Law (قانون السير الأردني), with answers that cite the article number (المادة).

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Data

- `data/raw/traffic_law_2008.pdf`: the indexed 2008 PDF (Law No. 49 of 2008). The index does not establish the current law.
- `data/raw/traffic_law_2023_draft.pdf`: a draft amendment, not confirmed as law. Used only from Phase 6, always tagged as draft.

## Phase 1: PDF extraction

Extracts the 2008 law with PyMuPDF and pdfplumber and saves both outputs to `data/processed/`:

```powershell
py src\extract_pdf.py
```

See `docs/PROGRESS.md` for the comparison and the chosen method.

## Phase 4: local question answering

The demo reuses the existing Chroma index and BGE-M3. It sends questions and
retrieved passages only to Ollama on `127.0.0.1:11434`; it has no hosted
fallback. Start Ollama and make an approved model available locally before
running it. No model is assumed or downloaded by the demo.

```powershell
.\.venv\Scripts\python.exe src\rag_answer.py --model "<approved-model>" "شو يعني مركبة؟" "إذا سقت سيارة بدون رخصة شو العقوبة؟" "هل لازم يكون عندي تأمين حتى أرخص السيارة؟"
```

Answers cite the model-selected supporting article and paragraph when available
and label the source as the indexed 2008 PDF. The model is instructed to refuse
when the retrieved passages do not answer the exact question, but citation
selection and factual support still require live verification. Phase 4 remains
in progress until the three answers are checked with an approved local model.
