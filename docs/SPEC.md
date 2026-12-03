# Specification

## Goal

Answer Arabic questions about the Jordanian Traffic Law with grounded answers and article citations.

## Phases

### Phase 1 - Setup and PDF extraction

- Create `requirements.txt`, `README.md`, `.gitignore` (ignore `.venv`). The `.venv` already exists.
- Install `pymupdf` and `pdfplumber`.
- Compare PyMuPDF and pdfplumber on `data/raw/traffic_law_2008.pdf`. Save each output to `data/processed/` as `.txt`.
- Known extraction issues to detect:
  - "لا" extracted as "ال" (e.g., "ال يجوز", "االمن").
  - Spaces inside words ("الترخي ص").
  - Paragraph letters (أ، ب، ج) in wrong positions.
  - Reversed parentheses.
- **Done when:** a short report compares both methods with 3 examples each, counts "لا يجوز" vs "ال يجوز", and recommends one method.

### Phase 2 - Cleaning and chunking

- Clean the Arabic text and fix the known issues.
- The PDF text layer replaces "لا" with "ال". Examples: "ال يجوز" -> "لا يجوز", "االمن" -> "الأمن", "ثالثين" -> "ثلاثين". Fix it with targeted rules and a list of known words, not a blind replace, so normal words starting with "ال" stay unchanged.
- Join words split across line breaks (e.g., "الترخي" + "ص" -> "الترخيص").
- Add a space between "المادة" and its number (e.g., "المادة1" -> "المادة 1").
- Save before/after examples of every fix in docs/phase2_report.md.
- Add a test proving "لا يجوز" appears and "ال يجوز" does not appear after cleaning.
- Split by article (مادة) and paragraph, with metadata: `article_number`, `paragraph`, `source`, `page`, and `part`; keep each chunk at or below 400 BGE-M3 tokens.
- **Done when:** `data/processed/chunks.json` exists and all 54 articles are present.

### Phase 3 - Embeddings and vector DB

- Embedding model: BGE-M3.
- Vector DB: FAISS or Chroma.
- Apply the same Arabic normalization to chunks and user queries (أ/إ/آ -> ا, ى -> ي, remove tatweel and diacritics). Keep the original text for display and citations.
- **Done when:** a similarity search returns the right article for 5 sample questions.

### Phase 4 - Basic RAG

- Question, then retrieve, then answer in Arabic with article citation.
- LLM choice: TBD - ask me before starting this phase.
- **Done when:** answers cite articles and refuse when the answer is not found.

### Phase 5 - Evaluation

- Test set of 20-30 Arabic questions with expected articles.
- Measure retrieval accuracy and answer faithfulness.

### Phase 6 - Improvements

- Hybrid search.
- Reranking.
- Query rewriting.
- Add the 2023 draft, tagged as draft.

### Phase 7 - LangGraph agent

- Flow: retrieve, then check relevance, then answer or refuse.

### Phase 8 - FastAPI + Docker

- Build a FastAPI service and package it with Docker.

### Phase 9 - Kubernetes deployment + README for GitHub

- Deploy to Kubernetes.
- Write the README for GitHub.
