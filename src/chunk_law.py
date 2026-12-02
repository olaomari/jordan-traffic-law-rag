"""Split the cleaned traffic law into article and paragraph chunks (Phase 2).

The text is read page by page so every chunk knows the page it starts on.
"""

import json
import re
from pathlib import Path

import pymupdf  # PyMuPDF

from clean_text import clean_text, normalize_arabic

ROOT = Path(__file__).resolve().parent.parent
PDF_PATH = ROOT / "data" / "raw" / "traffic_law_2008.pdf"
CLEAN_TXT_PATH = ROOT / "data" / "processed" / "traffic_law_2008_clean.txt"
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.json"
SOURCE = "traffic_law_2008.pdf"

ARTICLE_HEADING = re.compile(r"^المادة (\d+)$")
# A lettered paragraph starts a line, e.g. "أ ." or "ب.".
PARAGRAPH_MARKER = re.compile(r"^([\u0621-\u064A]|هـ)\s*[.)]")


def read_cleaned_pages(pdf_path: Path) -> list[str]:
    with pymupdf.open(pdf_path) as doc:
        raw_pages = [page.get_text() for page in doc]
    pages_without_joins = [clean_text(page, reference="") for page in raw_pages]
    reference = "\n".join(pages_without_joins)
    return [clean_text(page, reference) for page in raw_pages]


def chunk_pages(pages: list[str]) -> list[dict]:
    chunks = []
    article = None
    paragraph = None
    current = None

    for page_number, page_text in enumerate(pages, start=1):
        for line in page_text.split("\n"):
            if not line:
                continue
            heading = ARTICLE_HEADING.match(line)
            if heading:
                article = int(heading.group(1))
                paragraph = None
                current = {"article_number": article, "paragraph": None,
                           "text": "", "source": SOURCE, "page": page_number}
                chunks.append(current)
                continue
            if article is None:
                continue  # Title and publication details before article 1.
            marker = PARAGRAPH_MARKER.match(line)
            if marker:
                paragraph = marker.group(1)
                current = {"article_number": article, "paragraph": paragraph,
                           "text": "", "source": SOURCE, "page": page_number}
                chunks.append(current)
            current["text"] = (current["text"] + " " + line).strip()
    return [
        {**chunk, "text_normalized": normalize_arabic(chunk["text"])}
        for chunk in chunks
        if chunk["text"]
    ]


def main() -> None:
    pages = read_cleaned_pages(PDF_PATH)
    CLEAN_TXT_PATH.write_text("\n".join(pages), encoding="utf-8")
    chunks = chunk_pages(pages)
    CHUNKS_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    articles = {c["article_number"] for c in chunks}
    print(f"Chunks: {len(chunks)}, articles: {len(articles)}")


if __name__ == "__main__":
    main()
