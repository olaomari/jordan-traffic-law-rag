"""Split the cleaned traffic law into article and paragraph chunks (Phase 2).

The text is read page by page so every chunk knows the page it starts on.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

import pymupdf  # PyMuPDF
from transformers import AutoTokenizer

from clean_text import clean_text, normalize_arabic

ROOT = Path(__file__).resolve().parent.parent
PDF_PATH = ROOT / "data" / "raw" / "traffic_law_2008.pdf"
CLEAN_TXT_PATH = ROOT / "data" / "processed" / "traffic_law_2008_clean.txt"
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.json"
SOURCE = "traffic_law_2008.pdf"
TOKENIZER_NAME = "BAAI/bge-m3"
MAX_CHUNK_TOKENS = 400

ARTICLE_HEADING = re.compile(r"^المادة (\d+)$")
# A lettered paragraph starts a line, e.g. "أ ." or "ب.".
PARAGRAPH_MARKER = re.compile(r"^([\u0621-\u064A]|هـ)\s*[.)]")
NUMBERED_ITEM = re.compile(r"^\s*(\d{1,2})\s*\.\s*(.*)$")
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?؟؛])\s+")

ARTICLE_2_WRAPPED_LABELS = (
    ("الحافلة المتوسطة", "(سيارة الركوب", ")المتوسطة"),
    ("مركبة النقل", "المشترك"),
    ("المركبة ذات", "الاستخدام الخاص"),
    ("اجهزة الرقابة", "المرروية"),
    ("قاع دة المركبة", ")(الشاصي"),
    ("الطول الإجمالي", "للمركبة"),
    ("العرض الإجمالي", "للمركبة"),
    ("الارتفاع الإجمالي", "للمركبة"),
    ("وزن المركبة", "فارغة"),
    ("الوزن الإجمالي", "للمركبة"),
    ("الوزن الصافي", "لحمولة المركبة"),
)


@lru_cache(maxsize=1)
def _bge_tokenizer():
    return AutoTokenizer.from_pretrained(TOKENIZER_NAME)


def _token_count(text: str, tokenizer) -> int:
    normalized = normalize_arabic(text)
    return len(tokenizer.encode(normalized, add_special_tokens=True, truncation=False))


def _single_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _wrapped_label_start(lines: list[str], index: int, label: str) -> int:
    label = _single_line(label)
    for parts in ARTICLE_2_WRAPPED_LABELS:
        previous = _single_line(lines[index - 1]) if index else ""
        if not label.endswith(parts[-1]) and previous != parts[-1]:
            continue
        start = index - len(parts)
        if start >= 0 and tuple(_single_line(line) for line in lines[start:index]) == parts:
            return start
    return index if label else index - 1


def _article_2_starts(lines: list[str]) -> list[int]:
    starts = []
    for index, line in enumerate(lines):
        if ":" not in line:
            continue
        label = line.split(":", 1)[0].strip()
        if index == 0 and label == "الت":
            continue
        if label:
            start = _wrapped_label_start(lines, index, label)
        elif line.strip() == ":" and index > 0 and lines[index - 1].strip() != "قرينة":
            start = _wrapped_label_start(lines, index, "")
        elif (
            starts
            and line.lstrip().startswith(":")
            and lines[index - 1].strip() != "قرينة"
            and lines[index - 1].strip() != ":"
        ):
            start = _wrapped_label_start(lines, index, "")
        else:
            continue
        starts.append(start)
    return sorted(set(starts))


def _article_2_definitions(text: str) -> list[str]:
    lines = text.splitlines()
    starts = _article_2_starts(lines)
    if not starts:
        return [_single_line(text)]

    starts[0] = 0
    return [
        _single_line("\n".join(lines[start:end]))
        for start, end in zip(starts, starts[1:] + [len(lines)])
        if _single_line("\n".join(lines[start:end]))
    ]


def _numbered_items(text: str) -> list[str]:
    items = []
    current = []
    found_item = False

    for line in text.splitlines():
        marker = NUMBERED_ITEM.match(line)
        if marker:
            if current:
                items.append(_single_line("\n".join(current)))
            found_item = True
            number, first_line = marker.groups()
            body = first_line.strip()
            current = [f"{number}. {body}".strip()]
        elif current:
            current.append(line)
        elif line.strip():
            current.append(line)

    if current:
        items.append(_single_line("\n".join(current)))
    return items if found_item else [_single_line(text)]


def _hard_token_split(text: str, tokenizer) -> list[str]:
    chunks = []
    current = ""

    def split_word(word: str) -> list[str]:
        pieces = []
        remaining = word
        while remaining:
            low, high = 1, len(remaining)
            while low < high:
                middle = (low + high + 1) // 2
                if _token_count(remaining[:middle], tokenizer) <= MAX_CHUNK_TOKENS:
                    low = middle
                else:
                    high = middle - 1
            pieces.append(remaining[:low])
            remaining = remaining[low:]
        return pieces

    for word in text.split():
        if _token_count(word, tokenizer) > MAX_CHUNK_TOKENS:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(split_word(word))
            continue

        candidate = f"{current} {word}".strip()
        if current and _token_count(candidate, tokenizer) > MAX_CHUNK_TOKENS:
            chunks.append(current)
            current = word
        else:
            current = candidate

    if current:
        chunks.append(current)
    return chunks


def _split_long_text(text: str, tokenizer) -> list[str]:
    sentences = [sentence.strip() for sentence in SENTENCE_BOUNDARY.split(text) if sentence.strip()]
    if len(sentences) > 1:
        chunks = []
        current = ""
        for sentence in sentences:
            candidate = f"{current} {sentence}".strip()
            if current and _token_count(candidate, tokenizer) > MAX_CHUNK_TOKENS:
                chunks.append(current)
                current = sentence
            else:
                current = candidate
            if _token_count(current, tokenizer) > MAX_CHUNK_TOKENS:
                chunks.extend(_hard_token_split(current, tokenizer))
                current = ""
        if current:
            chunks.append(current)
        return chunks
    return _hard_token_split(text, tokenizer)


def _split_to_limit(pieces: list[str], tokenizer) -> list[str]:
    chunks = []
    current = ""
    for piece in pieces:
        piece = _single_line(piece)
        if not piece:
            continue
        if _token_count(piece, tokenizer) > MAX_CHUNK_TOKENS:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_split_long_text(piece, tokenizer))
            continue

        candidate = f"{current} {piece}".strip()
        if current and _token_count(candidate, tokenizer) > MAX_CHUNK_TOKENS:
            chunks.append(current)
            current = piece
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def _split_chunk(chunk: dict, tokenizer) -> list[str]:
    text = chunk["text"]
    if _token_count(_single_line(text), tokenizer) <= MAX_CHUNK_TOKENS:
        return [_single_line(text)]

    if chunk["article_number"] == 2:
        pieces = _article_2_definitions(text)
        return [
            part
            for piece in pieces
            for part in (
                [piece]
                if _token_count(piece, tokenizer) <= MAX_CHUNK_TOKENS
                else _split_long_text(piece, tokenizer)
            )
        ]

    pieces = _numbered_items(text)
    return _split_to_limit(pieces, tokenizer)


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
            marker = PARAGRAPH_MARKER.match(line) if article != 2 else None
            if marker:
                paragraph = marker.group(1)
                current = {"article_number": article, "paragraph": paragraph,
                           "text": "", "source": SOURCE, "page": page_number}
                chunks.append(current)
            current["text"] = (current["text"] + "\n" + line).strip()

    tokenizer = _bge_tokenizer()
    output = []
    article_parts = {}
    for chunk in chunks:
        if not chunk["text"]:
            continue
        for text in _split_chunk(chunk, tokenizer):
            article_number = chunk["article_number"]
            part = article_parts.get(article_number, 0) + 1
            article_parts[article_number] = part
            output.append({
                **chunk,
                "part": part,
                "text": text,
                "text_normalized": normalize_arabic(text),
            })
    return output


def main() -> None:
    pages = read_cleaned_pages(PDF_PATH)
    CLEAN_TXT_PATH.write_text("\n".join(pages), encoding="utf-8")
    chunks = chunk_pages(pages)
    CHUNKS_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    articles = {c["article_number"] for c in chunks}
    print(f"Chunks: {len(chunks)}, articles: {len(articles)}")


if __name__ == "__main__":
    main()
