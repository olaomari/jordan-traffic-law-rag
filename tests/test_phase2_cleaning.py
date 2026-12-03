"""Phase 2 checks: cleaning rules and article chunks (see docs/SPEC.md)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chunk_law import PDF_PATH, chunk_pages, read_cleaned_pages  # noqa: E402
from clean_text import clean_text, join_line_breaks, normalize_arabic  # noqa: E402


def test_negation_fix_turns_al_into_la():
    assert clean_text("ال يجوز") == "لا يجوز"
    assert clean_text("فال يجوز") == "فلا يجوز"
    assert clean_text("وال تزيد") == "ولا تزيد"


def test_normal_words_starting_with_al_are_unchanged():
    assert clean_text("الكتاب يجوز") == "الكتاب يجوز"


def test_standalone_aal_is_corrected_as_a_known_phrase():
    cleaned = clean_text("افراد اال\nمن العام")
    assert cleaned == "افراد الأمن العام"
    assert clean_text("اال من قبل") == "إلا من قبل"
    assert clean_text("لا يجوز نقل ملكيتها اال بعد رفع القيد") == "لا يجوز نقل ملكيتها إلا بعد رفع القيد"
    assert clean_text("اال\nماكن") == "الأماكن"
    assert clean_text("المركبة اال . نشائية") == "المركبة الإنشائية"


def test_alif_madda_words_are_reordered():
    assert clean_text("اآللة") == "الآلة"
    assert clean_text("اآللية") == "الآلية"


def test_known_ger_lift_phrase_is_repaired():
    assert clean_text("الجر ا او لرفع") == "الجر او الرفع"


def test_scrambled_penalty_numbers_are_restored_and_spaced():
    text = "لا تقل عن50) خمسين دينارا وال\n( على\nتزيد100\n: التالية\nالمخالفات\nمن\nايا\nارتكب\nمن\nكل\nدينار\nمائة\n)"
    cleaned = clean_text(text)
    assert "لا تقل عن (50) خمسين دينارا" in cleaned
    assert "ولا تزيد على (100) مائة دينار كل من ارتكب أيا من المخالفات التالية" in cleaned


def test_article_32_exception_clause_and_number_order_are_restored():
    text = "القانون . فورا المخالفة من الأدنى الحد قيمة المخالف دفع اذا الا 2. وللمخالف دفع"
    assert clean_text(text) == (
        "القانون إلا إذا دفع المخالف قيمة الحد الأدنى من المخالفة فورا. "
        "2. وللمخالف دفع"
    )


def test_line_break_split_word_is_joined_when_law_contains_it():
    assert join_line_breaks("الترخي\nص", reference="نص عن الترخيص") == "الترخيص"


def test_line_break_is_kept_when_joined_word_is_not_in_law():
    assert join_line_breaks("الترخي\nص", reference="نص آخر") == "الترخي\nص"


def test_double_alef_anywhere_in_a_word_is_fixed():
    assert clean_text("االصالح") == "الاصلاح"
    assert clean_text("االستعمال") == "الاستعمال"
    assert clean_text("باالضافة") == "بالاضافة"
    assert clean_text("للحاالت") == "للحالات"


def test_normalize_arabic_letters_marks_and_tatweel():
    assert normalize_arabic("أإآى") == "اااي"
    assert normalize_arabic("مُـحَمَّد") == "محمد"


def test_chunks_preserve_original_text_and_add_normalized_text():
    chunks = chunk_pages(["المادة 1\nأ . مُـحَمَّد"])
    assert chunks[0]["text"] == "أ . مُـحَمَّد"
    assert chunks[0]["text_normalized"] == "ا . محمد"


def test_article_number_gets_space_after_word():
    assert clean_text("المادة1") == "المادة 1"


def test_cleaned_law_has_la_and_no_al_before_negation():
    cleaned = "\n".join(read_cleaned_pages(PDF_PATH))
    assert "لا يجوز" in cleaned
    assert "ال يجوز" not in cleaned
    assert "اال" not in cleaned


def test_chunks_cover_all_54_articles():
    chunks = chunk_pages(read_cleaned_pages(PDF_PATH))
    assert sorted({c["article_number"] for c in chunks}) == list(range(1, 55))
