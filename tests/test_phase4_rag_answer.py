"""Provider-independent Phase 4 answer flow tests."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import rag_answer  # noqa: E402
from vector_search import SearchResult  # noqa: E402


class FakeArabicLanguageModel:
    def __init__(self, answer):
        self.answer = answer
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.answer


def test_answer_uses_retrieved_articles_and_labels_indexed_2008_pdf(monkeypatch):
    results = [
        SearchResult(
            article_number=5,
            paragraph="أ",
            source="traffic_law_2008.pdf",
            page=3,
            text="يشترط تقديم عقد تأمين ساري المفعول.",
            distance=0.1,
        ),
        SearchResult(
            article_number=5,
            paragraph="ب",
            source="traffic_law_2008.pdf",
            page=4,
            text="نص آخر من المادة نفسها.",
            distance=0.2,
        ),
    ]
    calls = []

    def fake_search(query, top_k):
        calls.append((query, top_k))
        return results

    monkeypatch.setattr(rag_answer, "search", fake_search)
    language_model = FakeArabicLanguageModel(json.dumps({
        "answer": "يلزم تقديم عقد تأمين ساري المفعول.",
        "passages": [1],
    }))

    response = rag_answer.answer_question(
        "ما المطلوب لتسجيل المركبة؟", language_model, top_k=3
    )

    assert calls == [("ما المطلوب لتسجيل المركبة؟", 3)]
    assert "المادة 5" in response
    assert "المادة 6" not in response
    assert "الاستشهاد: المادة 5، الفقرة أ" in response
    assert "الفقرة ب" not in response
    assert "traffic_law_2008.pdf" in response
    assert "2008 المفهرس" in response
    assert "يشترط تقديم عقد تأمين ساري المفعول." in language_model.prompts[0]
    assert "المقطع 1" in language_model.prompts[0]


def test_empty_retrieval_returns_arabic_fallback_without_calling_model(monkeypatch):
    def empty_search(query, top_k):
        assert query
        assert top_k >= 1
        return []

    monkeypatch.setattr(rag_answer, "search", empty_search)
    language_model = FakeArabicLanguageModel("يجب ألا يظهر هذا الجواب.")

    response = rag_answer.answer_question("سؤال بلا دليل", language_model)

    assert response == "لم أجد في النصوص المسترجعة ما يكفي للإجابة عن هذا السؤال."
    assert language_model.prompts == []


def test_model_can_refuse_irrelevant_retrieved_passages():
    result = SearchResult(5, None, "traffic_law_2008.pdf", 3, "نص قانوني", 0.1)
    model = FakeArabicLanguageModel(json.dumps({
        "answer": rag_answer.INSUFFICIENT_EVIDENCE,
        "passages": [],
    }))

    response = rag_answer.answer_question("سؤال مختلف", model, retriever=lambda q, k: [result])

    assert response == rag_answer.INSUFFICIENT_EVIDENCE


def test_citations_include_only_selected_articles_and_available_paragraphs():
    results = [
        SearchResult(2, None, "traffic_law_2008.pdf", 1, "تعريف", 0.1),
        SearchResult(5, "ب", "traffic_law_2008.pdf", 3, "نص", 0.2),
        SearchResult(5, "ب", "traffic_law_2008.pdf", 4, "نص آخر", 0.3),
    ]
    model = FakeArabicLanguageModel(json.dumps({"answer": "إجابة", "passages": [2, 1, 3]}))

    response = rag_answer.answer_question("سؤال", model, retriever=lambda q, k: results)

    assert "الاستشهاد: المادة 5، الفقرة ب؛ المادة 2\n" in response


@pytest.mark.parametrize("passages", [[], [0], [2], [True], ["1"]])
def test_rejects_missing_or_invalid_supporting_passages(passages):
    result = SearchResult(5, None, "traffic_law_2008.pdf", 3, "نص قانوني", 0.1)
    model = FakeArabicLanguageModel(json.dumps({"answer": "إجابة", "passages": passages}))

    with pytest.raises(ValueError):
        rag_answer.answer_question("سؤال", model, retriever=lambda q, k: [result])


def test_rejects_other_sources_before_calling_model():
    result = SearchResult(5, None, "traffic_law_2023_draft.pdf", 3, "نص", 0.1)
    model = FakeArabicLanguageModel("unused")

    with pytest.raises(ValueError, match="2008 PDF"):
        rag_answer.answer_question("سؤال", model, retriever=lambda q, k: [result])
    assert model.prompts == []


def test_ollama_request_is_local_and_uses_structured_response(monkeypatch):
    requests = []

    class FakeResponse:
        status = 200

        def read(self):
            return json.dumps({"response": '{"answer":"نص","passages":[1]}'}).encode()

    class FakeConnection:
        def __init__(self, host, port, timeout):
            requests.append((host, port, timeout))

        def request(self, method, path, body, headers):
            requests.append((method, path, json.loads(body), headers))

        def getresponse(self):
            return FakeResponse()

        def close(self):
            requests.append("closed")

    monkeypatch.setattr(rag_answer.http.client, "HTTPConnection", FakeConnection)
    response = rag_answer.OllamaLanguageModel("approved-model").generate("سؤال")

    assert json.loads(response) == {"answer": "نص", "passages": [1]}
    assert requests[0][:2] == ("127.0.0.1", 11434)
    method, path, payload, _ = requests[1]
    assert (method, path) == ("POST", "/api/generate")
    assert payload["model"] == "approved-model"
    assert payload["stream"] is False
    assert payload["format"] == rag_answer.RESPONSE_FORMAT
    assert requests[2] == "closed"


def test_ollama_errors_are_not_silenced(monkeypatch):
    class FakeResponse:
        status = 404

        def read(self):
            return b'{"error":"model not found"}'

    class FakeConnection:
        def __init__(self, *args, **kwargs):
            pass

        def request(self, *args, **kwargs):
            pass

        def getresponse(self):
            return FakeResponse()

        def close(self):
            pass

    monkeypatch.setattr(rag_answer.http.client, "HTTPConnection", FakeConnection)
    with pytest.raises(RuntimeError, match="model not found"):
        rag_answer.OllamaLanguageModel("missing-model").generate("سؤال")
