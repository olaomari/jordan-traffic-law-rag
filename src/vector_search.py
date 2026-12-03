"""Build and query a Chroma index over normalized traffic-law chunks."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, Sequence

import chromadb

from clean_text import normalize_arabic

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.json"
DB_PATH = ROOT / "data" / "processed" / "chroma_db"
COLLECTION_NAME = "jordan_traffic_law"
MODEL_NAME = "BAAI/bge-m3"


class Embedder(Protocol):
    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        """Return one dense vector for each input text."""


class BgeM3Embedder:
    def __init__(self) -> None:
        from FlagEmbedding import BGEM3FlagModel

        self.model = BGEM3FlagModel(MODEL_NAME, use_fp16=False)

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        encoded = self.model.encode(list(texts), batch_size=4, max_length=512)
        return encoded["dense_vecs"].tolist()


@dataclass(frozen=True)
class SearchResult:
    article_number: int
    paragraph: str | None
    source: str
    page: int
    text: str
    distance: float


def build_index(
    chunks_path: Path = CHUNKS_PATH,
    db_path: Path = DB_PATH,
    embedder: Embedder | None = None,
) -> int:
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    if not chunks:
        raise ValueError(f"No chunks found in {chunks_path}")

    active_embedder = embedder or BgeM3Embedder()
    vectors = active_embedder.encode([chunk["text_normalized"] for chunk in chunks])
    if len(vectors) != len(chunks):
        raise ValueError("The embedder must return one vector per chunk")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(db_path))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    existing_ids = collection.get()["ids"]
    if existing_ids:
        collection.delete(ids=existing_ids)

    collection.upsert(
        ids=[f"chunk-{index}" for index in range(len(chunks))],
        embeddings=vectors,
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[
            {
                "article_number": chunk["article_number"],
                "paragraph": chunk["paragraph"] or "",
                "source": chunk["source"],
                "page": chunk["page"],
            }
            for chunk in chunks
        ],
    )
    return len(chunks)


def search(
    query: str,
    top_k: int = 5,
    db_path: Path = DB_PATH,
    embedder: Embedder | None = None,
) -> list[SearchResult]:
    if not query.strip():
        raise ValueError("The search query cannot be empty")
    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    client = chromadb.PersistentClient(path=str(db_path))
    collection = client.get_collection(name=COLLECTION_NAME)
    count = collection.count()
    if count == 0:
        raise RuntimeError("The Chroma collection is empty; build the index first")

    active_embedder = embedder or BgeM3Embedder()
    query_vector = active_embedder.encode([normalize_arabic(query)])[0]
    matches = collection.query(
        query_embeddings=[query_vector],
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"],
    )

    results = []
    for text, metadata, distance in zip(
        matches["documents"][0],
        matches["metadatas"][0],
        matches["distances"][0],
    ):
        results.append(
            SearchResult(
                article_number=int(metadata["article_number"]),
                paragraph=metadata["paragraph"] or None,
                source=str(metadata["source"]),
                page=int(metadata["page"]),
                text=text,
                distance=float(distance),
            )
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build", help="Create or refresh the local Chroma index")
    search_parser = commands.add_parser("search", help="Search the indexed law")
    search_parser.add_argument("query", help="Arabic question or search phrase")
    search_parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    if args.command == "build":
        print(f"Indexed chunks: {build_index()}")
        return

    for result in search(args.query, top_k=args.top_k):
        paragraph = f", الفقرة {result.paragraph}" if result.paragraph else ""
        print(
            f"المادة {result.article_number}{paragraph} "
            f"({result.source}, الصفحة {result.page}; distance={result.distance:.4f})"
        )
        print(result.text)


if __name__ == "__main__":
    main()
