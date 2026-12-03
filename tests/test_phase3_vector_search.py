"""Phase 3 checks: normalized embedding search and preserved citations."""

import json
import sys
from pathlib import Path

import pytest
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chunk_law import PDF_PATH, chunk_pages, read_cleaned_pages  # noqa: E402
from vector_search import build_index, search  # noqa: E402


class FakeEmbedder:
    def __init__(self):
        self.inputs = []

    def encode(self, texts):
        self.inputs.extend(texts)
        return [[1.0, 0.0] if "احكام" in text else [0.0, 1.0] for text in texts]


def test_index_search_normalizes_query_and_preserves_original_chunk(tmp_path):
    chunks_path = tmp_path / "chunks.json"
    chunks_path.write_text(
        json.dumps(
            [
                {
                    "article_number": 5,
                    "paragraph": "أ",
                    "text": "أَحكام تسجيل المركبات",
                    "text_normalized": "احكام تسجيل المركبات",
                    "source": "traffic_law_2008.pdf",
                    "page": 3,
                },
                {
                    "article_number": 6,
                    "paragraph": None,
                    "text": "رقم المركبة",
                    "text_normalized": "رقم المركبة",
                    "source": "traffic_law_2008.pdf",
                    "page": 4,
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    embedder = FakeEmbedder()
    db_path = tmp_path / "chroma"

    assert build_index(chunks_path, db_path, embedder) == 2
    results = search("أَحكام", top_k=1, db_path=db_path, embedder=embedder)

    assert embedder.inputs[-1] == "احكام"
    assert len(results) == 1
    assert results[0].article_number == 5
    assert results[0].paragraph == "أ"
    assert results[0].text == "أَحكام تسجيل المركبات"
    assert results[0].source == "traffic_law_2008.pdf"
    assert results[0].page == 3


def test_search_rejects_empty_query_and_non_positive_top_k(tmp_path):
    with pytest.raises(ValueError, match="cannot be empty"):
        search("  ", db_path=tmp_path)
    with pytest.raises(ValueError, match="at least 1"):
        search("استفسار", top_k=0, db_path=tmp_path)


def test_all_law_chunks_respect_bge_m3_limit_and_keep_coverage():
    tokenizer = AutoTokenizer.from_pretrained("BAAI/bge-m3")
    chunks = chunk_pages(read_cleaned_pages(PDF_PATH))
    token_counts = [
        len(tokenizer.encode(chunk["text_normalized"], add_special_tokens=True, truncation=False))
        for chunk in chunks
    ]

    assert max(token_counts) <= 512
    assert max(token_counts) <= 400
    assert sorted({chunk["article_number"] for chunk in chunks}) == list(range(1, 55))
    assert any(
        chunk["article_number"] == 3 and "لا يجوز استعمال" in chunk["text"]
        for chunk in chunks
    )
    article_2_parts = [
        chunk["part"] for chunk in chunks if chunk["article_number"] == 2
    ]
    assert article_2_parts == list(range(1, 47))
    assert any(
        chunk["text"].startswith("وزن المركبة فارغة")
        for chunk in chunks
        if chunk["article_number"] == 2
    )
