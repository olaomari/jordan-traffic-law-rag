"""Answer Arabic questions using the indexed 2008 PDF and a local Ollama model."""

import argparse
import http.client
import json
from collections.abc import Callable, Sequence
from typing import Protocol

from vector_search import BgeM3Embedder, SearchResult, search

INDEXED_SOURCE = "traffic_law_2008.pdf"
SOURCE_LABEL = (
    "المصدر: ملف قانون السير الأردني لعام 2008 المفهرس "
    "(traffic_law_2008.pdf)"
)
INSUFFICIENT_EVIDENCE = "لم أجد في النصوص المسترجعة ما يكفي للإجابة عن هذا السؤال."

RESPONSE_FORMAT = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "passages": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["answer", "passages"],
}


class LanguageModel(Protocol):
    def generate(self, prompt: str) -> str:
        """Return a JSON answer and the supporting passage numbers."""


class OllamaLanguageModel:
    """Use only the Ollama server on this machine; never a hosted fallback."""

    def __init__(self, model: str) -> None:
        if not model.strip():
            raise ValueError("An Ollama model name is required")
        self.model = model

    def generate(self, prompt: str) -> str:
        payload = json.dumps(
            {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": RESPONSE_FORMAT,
                "options": {"temperature": 0},
            },
            ensure_ascii=False,
        ).encode("utf-8")
        connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=180)
        try:
            connection.request(
                "POST", "/api/generate", body=payload,
                headers={"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            if response.status != 200:
                raise RuntimeError(f"Ollama returned HTTP {response.status}: {body}")
        finally:
            connection.close()
        data = json.loads(body)
        if not isinstance(data, dict) or not isinstance(data.get("response"), str):
            raise ValueError("Ollama returned an invalid response")
        return data["response"]


Retriever = Callable[[str, int], Sequence[SearchResult]]


def _prompt_for(question: str, results: Sequence[SearchResult]) -> str:
    evidence = []
    for index, result in enumerate(results, start=1):
        paragraph = f"، الفقرة {result.paragraph}" if result.paragraph else ""
        evidence.append(
            f"[المقطع {index}، المادة {result.article_number}{paragraph}، الصفحة {result.page}، "
            f"المصدر: {result.source}]\n{result.text}"
        )
    context = "\n\n".join(evidence)
    return (
        "أجب باللغة العربية اعتمادًا حصريًا على المقاطع القانونية أدناه. "
        "أجب عن السؤال المحدد فقط ولا تستخدم معلومات خارج المقاطع. "
        "أعد كائن JSON يحتوي على answer للإجابة وpassages لقائمة أرقام "
        "المقاطع التي تدعم الإجابة فقط. لا تذكر الاستشهادات في answer. "
        "إذا لم تكن المقاطع كافية للإجابة عن السؤال المحدد، أعد answer بالضبط: "
        f"{INSUFFICIENT_EVIDENCE} واجعل passages قائمة فارغة.\n\n"
        f"السؤال: {question}\n\nالمقاطع القانونية:\n{context}"
    )


def answer_question(
    question: str,
    language_model: LanguageModel,
    top_k: int = 5,
    retriever: Retriever | None = None,
) -> str:
    """Retrieve law chunks, generate an Arabic answer, and cite retrieved articles."""
    if not question.strip():
        raise ValueError("The question cannot be empty")
    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    retrieve = retriever or search
    results = [
        result
        for result in retrieve(question, top_k)
        if result.text.strip() and result.article_number > 0
    ]
    if not results:
        return INSUFFICIENT_EVIDENCE
    if any(result.source != INDEXED_SOURCE for result in results):
        raise ValueError("Retrieved passage is not from the indexed 2008 PDF")

    response = json.loads(language_model.generate(_prompt_for(question, results)))
    if not isinstance(response, dict):
        raise ValueError("The language model must return a JSON object")
    answer = response.get("answer")
    passages = response.get("passages")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The language model returned an invalid answer")
    if not isinstance(passages, list) or any(
        type(number) is not int or number < 1 or number > len(results)
        for number in passages
    ):
        raise ValueError("The language model returned invalid passage numbers")
    answer = answer.strip()
    if answer == INSUFFICIENT_EVIDENCE:
        if passages:
            raise ValueError("An insufficient-evidence answer must not cite passages")
        return INSUFFICIENT_EVIDENCE
    if not passages:
        raise ValueError("The language model returned an answer without supporting passages")

    selected = (results[number - 1] for number in passages)
    citations = dict.fromkeys(
        f"المادة {result.article_number}"
        + (f"، الفقرة {result.paragraph}" if result.paragraph else "")
        for result in selected
    )
    citations = "؛ ".join(citations)
    return f"{answer}\n\nالاستشهاد: {citations}\n{SOURCE_LABEL}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Approved local Ollama model name")
    parser.add_argument("questions", nargs="+", help="Arabic question(s)")
    args = parser.parse_args()

    model = OllamaLanguageModel(args.model)
    embedder = BgeM3Embedder()
    for question in args.questions:
        print(f"\nالسؤال: {question}")
        print(
            answer_question(
                question, model,
                retriever=lambda query, top_k: search(query, top_k, embedder=embedder),
            )
        )


if __name__ == "__main__":
    main()
