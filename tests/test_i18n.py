"""Κανένα κείμενο δεν λείπει από κάποια γλώσσα.

Ελέγχεται ο ίδιος ο κώδικας: κάθε tr() έχει ελληνικό και αγγλικό κείμενο, και κανένα ελληνικό κείμενο δεν υπάρχει
έξω από tr() ή από τα ζεύγη του presets.py.
"""
import ast
import re
from pathlib import Path

import pytest

from tonos.ui.style import CHARS
from tonos import evidence, i18n, presets, texts
from tonos.i18n import num, parse_number, set_language, system_language, tr
from tonos.synth import KINDS, Spec

SRC = Path(__file__).resolve().parent.parent / "tonos"
FILES = sorted(SRC.rglob("*.py"))
GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
# κείμενα που είναι σωστά ίδια στις δύο γλώσσες ή σκόπιμα ελληνικά
ALLOWED = {"Ελληνικά", "ς", "σ", CHARS}
SAME_OK = re.compile(r"^[\d\s–.,\-HzA-Z]*$")


def text_of(node):
    """Σταθερό κείμενο ενός str ή f-string, με {} στη θέση των τιμών."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    return None


def docstrings(tree):
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and n.body and \
                isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant):
            yield n.body[0].value


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(SRC)))
def test_source_strings(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    covered = {id(d) for d in docstrings(tree)}
    problems = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "tr" and \
                not any(isinstance(a, ast.Starred) for a in n.args):
            pair = [text_of(a) for a in n.args]
            if len(pair) != 2 or None in pair:
                problems.append(f"{n.lineno}: το tr() θέλει δύο σταθερά κείμενα")
                continue
            el, en = pair
            if not el.strip() or not en.strip() or GREEK.search(en) or not GREEK.search(el):
                problems.append(f"{n.lineno}: {pair}")
            if el.count("{}") != en.count("{}"):
                problems.append(f"{n.lineno}: διαφορετικό πλήθος τιμών {pair}")
            if (el[0] == " ", el[-1] == " ") != (en[0] == " ", en[-1] == " "):
                problems.append(f"{n.lineno}: διαφορετικά κενά στα άκρα {pair}")
            covered |= {id(x) for a in n.args for x in ast.walk(a)}
    if path.name not in ("presets.py", "evidence.py"):         # μόνο ζεύγη δεδομένων, ελέγχονται παρακάτω
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in covered and \
                    GREEK.search(n.value) and n.value not in ALLOWED:
                problems.append(f"{n.lineno}: ελληνικό κείμενο έξω από tr(): {n.value!r}")
    assert not problems, "\n".join(problems)


def pairs():
    for i, t in enumerate([*evidence.INTRO, evidence.COMBINED_INTRO, *(c[1] for c in evidence.COMBINED),
                           *(t for u in evidence.USES_INFO for t in u)]):
        yield f"evidence {i}", t
    for g, (title, wrong, _, example, _) in evidence.GRADE_INFO.items():
        yield from ((f"grade {g} title", title), (f"grade {g} not", wrong), (f"grade {g} example", example))
    for g, t in presets.GRADES.items():
        yield f"grade {g}", t
    for e in presets.all_entries():
        for f in ("finding", "claim", "note", "why", "grade_note", "range"):
            t = getattr(e, f, ())
            if t:
                yield f"{e.id}.{f}", t


@pytest.mark.parametrize("name,pair", list(pairs()), ids=lambda x: x if isinstance(x, str) else "")
def test_preset_texts(name, pair):
    assert len(pair) == 2, name
    el, en = pair
    assert el.strip() and en.strip()
    assert not GREEK.search(en)
    assert GREEK.search(el) or SAME_OK.match(el)
    # ίδιοι αριθμοί και στις δύο γλώσσες (το κόμμα γίνεται τελεία)
    nums = [set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d)", ".", t))) for t in pair]
    assert nums[0] == nums[1]


def test_every_kind_and_code_has_a_name_in_both_languages():
    codes = [*KINDS, *(e.code for e in presets.INFO_ENTRIES), *(p.studied for p in presets.PRESETS if p.studied)]
    for c in codes:
        set_language("el")
        el = texts.kind_name(c)
        set_language("en")
        assert el != texts.kind_name(c) and not GREEK.search(texts.kind_name(c))


def test_generated_texts_have_no_greek_in_english():
    set_language("en")
    for p in presets.PRESETS:
        for t in (p.title(), p.grade_text, texts.describe(p.spec), texts.headline(p.spec),
                  texts.advice(p.spec, False)[0], texts.advice(p.spec, True)[0]):
            assert not GREEK.search(t)
    for e in presets.INFO_ENTRIES:
        assert not GREEK.search(e.title() + e.grade_text)
    for t in (*texts.safety_points(), texts.high_tone_question(), texts.out_of_reach(32000), *(texts.advice(s, False)[0] for s in (
            Spec("PT", 5), Spec("AM", 1000), Spec("BB", 100, 30, True), Spec("BB", 200), Spec("PT", 9000), Spec("PT", 20000)))):
        assert not GREEK.search(t)


def test_system_language():
    assert system_language(["el_GR.UTF-8"]) == "el"
    assert system_language(["el"]) == "el"
    assert system_language(["en_US.UTF-8", "el_GR"]) == "en"
    assert system_language(["de-DE"]) == "en"
    assert system_language(["C"]) == "en"


def test_numbers_follow_the_language():
    set_language("el")
    assert (num(7.83), num(440.0), num(0.1), num(1000)) == ("7,83", "440", "0,1", "1000")
    set_language("en")
    assert (num(7.83), num(440.0)) == ("7.83", "440")


def test_both_decimal_separators_in_both_languages():
    for lang in i18n.LANGUAGES:
        set_language(lang)
        assert parse_number("7,83") == parse_number("7.83") == parse_number(" 7.83 ") == 7.83
        for bad in ("", "a", "1,2,3", "1.2,3", "-5", "1e3", "٣"):
            with pytest.raises(ValueError):
                parse_number(bad)
    set_language("el")
    assert tr("α", "a") == "α"
