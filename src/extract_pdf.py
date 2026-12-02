"""Extract text from the 2008 traffic law PDF with PyMuPDF and pdfplumber."""

from pathlib import Path

import pdfplumber
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "data" / "raw" / "traffic_law_2008.pdf"
OUT_DIR = ROOT / "data" / "processed"


def extract_with_pymupdf(pdf_path: Path) -> str:
    with pymupdf.open(pdf_path) as doc:
        return "\n".join(page.get_text() for page in doc)


def extract_with_pdfplumber(pdf_path: Path) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "pymupdf": extract_with_pymupdf(PDF_PATH),
        "pdfplumber": extract_with_pdfplumber(PDF_PATH),
    }
    for name, text in outputs.items():
        out_path = OUT_DIR / f"traffic_law_2008_{name}.txt"
        out_path.write_text(text, encoding="utf-8")
        print(f"{name}: {len(text)} chars -> {out_path}")


if __name__ == "__main__":
    main()
