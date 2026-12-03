"""Clean the Arabic text of the 2008 traffic law (Phase 2).

Each rule fixes one known problem of the PDF text layer. A rule only changes
words that match a known wrong form, so normal words starting with "ال" stay unchanged.
"""

import re

ARABIC = "\u0600-\u06FF"
ARABIC_TRANSLATION = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"})
ARABIC_MARKS = re.compile(r"[\u064B-\u065F\u0670\u0640]")

# The PDF text layer writes "ال" where the law says "لا" before these words.
NEGATIONS = ["يجوز", "تقل", "تزيد", "يزيد", "يسمح", "يمكن", "يكون", "يحمل", "تخوله", "يعرف"]
NEGATION_PREFIXES = (("ال", "لا"), ("وال", "ولا"), ("فال", "فلا"))

KNOWN_PHRASES = (
    (r"الا\s+من\s+العام", "الأمن العام"),
    (r"الا\s+في", "إلا في"),
    (r"الا\s+من\s+اماكن", "إلا من أماكن"),
    (r"الا\s+من\s+قبل", "إلا من قبل"),
    (r"الا\s*\.?\s*بعد", "إلا بعد"),
    (r"الا\s*\.?\s*ماكن", "الأماكن"),
    (r"الا\s*\.?\s*نشائية", "الإنشائية"),
    (r"الا\s*\.?\s*حكام", "الأحكام"),
    (r"الا\s*\.?\s*جراءا\s*ت", "الإجراءات"),
    (r"الا\s*\.?\s*مانة", "الأمانة"),
    (r"الجر\s+ا\s+او\s+لرفع", "الجر او الرفع"),
)

# A line break inside a word: the text before it, and the first word after it.
LINE_BREAK = re.compile(rf"(?<![{ARABIC}])([{ARABIC}]+)[^\S\n]*\n[^\S\n]*(?=([{ARABIC}]+))")

# Whole-word fixes: wrong form -> correct form.
KNOWN_WORDS = {
    "ثالثين": "ثلاثين",
    "االمن": "الأمن",
    "واالمن": "والأمن",
    "االماكن": "الأماكن",
    "واالماكن": "والأماكن",
    "االجمالي": "الإجمالي",
    "االردنية": "الأردنية",
    "االردني": "الأردني",
    "االردنيين": "الأردنيين",
    "الحاالت": "الحالات",
    "وحاالت": "وحالات",
    "مجاالت": "مجالات",
    "واالنظمة": "والأنظمة",
    "االنظمة": "الأنظمة",
    "االجنبية": "الأجنبية",
    "االمامية": "الأمامية",
    "االمامي": "الأمامي",
    "الوكاالت": "الوكالات",
    "وكاالت": "وكالات",
    "االحكام": "الأحكام",
    "االنطالق": "الانطلاق",
    "االشخاص": "الأشخاص",
    "االشارة": "الإشارة",
    "االدنى": "الأدنى",
    "االيمن": "الأيمن",
    "االلتزام": "الالتزام",
    "االطفال": "الأطفال",
    "االنوار": "الأنوار",
    "االدارات": "الإدارات",
    "واالدارات": "والإدارات",
    "االدارة": "الإدارة",
    "االستخدام": "الاستخدام",
    "االغراض": "الأغراض",
    "واالغراض": "والأغراض",
    "االجهزة": "الأجهزة",
    "االبحاث": "الأبحاث",
    "االصول": "الأصول",
    "االشغال": "الأشغال",
    "واالسكان": "والإسكان",
    "االجتماعات": "الاجتماعات",
    "االولى": "الأولى",
    "االرقام": "الأرقام",
    "االنشائية": "الإنشائية",
    "االرصفة": "الأرصفة",
    "االوقات": "الأوقات",
    "االجور": "الأجور",
    "االجرة": "الأجرة",
    "واالوزان": "والأوزان",
    "االقل": "الأقل",
    "االحتياطية": "الاحتياطية",
    "واالنفاق": "والإنفاق",
    "االعفاء": "الإعفاء",
    "واالعفاء": "والإعفاء",
    "واالحتفاظ": "والاحتفاظ",
    "االطراف": "الأطراف",
    "واالجراءات": "والإجراءات",
    "االعمال": "الأعمال",
    "االعضاء": "الأعضاء",
    "االستعانة": "الاستعانة",
    "االحصائية": "الإحصائية",
    "االسرة": "الأسرة",
    "واالخوة": "والإخوة",
    "واالخوات": "والأخوات",
    "االمتناع": "الامتناع",
    "االشتعال": "الاشتعال",
    "االتجاه": "الاتجاه",
    "االتجاهات": "الاتجاهات",
    "واالختصاص": "والاختصاص",
    "االرتفاع": "الارتفاع",
    "االصالح": "الاصلاح",
}


def join_line_breaks(text: str, reference: str | None = None) -> str:
    """Join a word split across a line break, but only if the joined word appears in the reference (the law)."""
    reference = text if reference is None else reference
    joinable = set()
    for match in LINE_BREAK.finditer(text):
        word = match.group(1) + match.group(2)
        if re.search(rf"(?<![{ARABIC}]){word}(?![{ARABIC}])", reference):
            joinable.add(word)

    def join_if_known(match: re.Match) -> str:
        word = match.group(1) + match.group(2)
        return match.group(1) if word in joinable else match.group(0)

    return LINE_BREAK.sub(join_if_known, text)


def fix_double_alef(text: str) -> str:
    # Replace the PDF text-layer form anywhere, including inside words:
    # "االصالح" -> "الاصلاح", "باالضافة" -> "بالاضافة".
    return text.replace("اال", "الا")


def fix_alif_madda_forms(text: str) -> str:
    return text.replace("اآل", "الآ")


def fix_negations(text: str) -> str:
    for wrong_prefix, correct_prefix in NEGATION_PREFIXES:
        for verb in NEGATIONS:
            pattern = rf"(?<![{ARABIC}]){wrong_prefix}\s+{verb}(?![{ARABIC}])"
            text = re.sub(pattern, f"{correct_prefix} {verb}", text)
    return text


def fix_known_phrases(text: str) -> str:
    for wrong, right in KNOWN_PHRASES:
        pattern = rf"(?<![{ARABIC}]){wrong}(?![{ARABIC}])"
        text = re.sub(pattern, right, text)
    return text


def fix_number_phrases(text: str) -> str:
    # Restore penalty clauses whose words and figures were reversed by PDF reading order.
    article_32_pattern = (
        r"\.\s*فورا\s+المخالفة\s+من\s+الأدنى\s+الحد\s+قيمة\s+المخالف\s+"
        r"دفع\s+اذا\s+الا\s+2\."
    )
    text = re.sub(
        article_32_pattern,
        "إلا إذا دفع المخالف قيمة الحد الأدنى من المخالفة فورا. 2.",
        text,
    )
    pattern = (
        r"وال\s*\(\s*على\s*تزيد\s*100\s*:\s*التالية\s*المخالفات\s*"
        r"من\s*ايا\s*ارتكب\s*من\s*كل\s*دينار\s*مائة\s*\)"
    )
    return re.sub(
        pattern,
        "ولا تزيد على (100) مائة دينار كل من ارتكب أيا من المخالفات التالية",
        text,
    )


def fix_number_spacing(text: str) -> str:
    text = re.sub(rf"(?<=[{ARABIC}])(?=\d)", " ", text)
    text = re.sub(rf"(?<=\d)(?=[{ARABIC}])", " ", text)
    return re.sub(r"(?<=عن)\s*(\d+)\)", r" (\1)", text)


def fix_known_words(text: str) -> str:
    for wrong, right in KNOWN_WORDS.items():
        text = re.sub(rf"(?<![{ARABIC}]){wrong}(?![{ARABIC}])", right, text)
    return text


def fix_article_spacing(text: str) -> str:
    # Also joins "المادة" and its number when the PDF puts them on separate lines (article 47).
    return re.sub(r"المادة\s*(\d+)", r"المادة \1", text)


def normalize_spaces(text: str) -> str:
    lines = [re.sub(r"[^\S\n]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(lines)


def normalize_arabic(text: str) -> str:
    """Normalize common Arabic letter variants and remove diacritics and tatweel."""
    return ARABIC_MARKS.sub("", text).translate(ARABIC_TRANSLATION)


def clean_text(text: str, reference: str | None = None) -> str:
    text = join_line_breaks(text, reference)
    text = fix_negations(text)
    text = fix_known_words(text)
    text = fix_double_alef(text)
    text = fix_alif_madda_forms(text)
    text = fix_known_phrases(text)
    text = fix_number_phrases(text)
    text = fix_article_spacing(text)
    text = fix_number_spacing(text)
    return normalize_spaces(text)
