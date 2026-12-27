"""Η εφαρμογή Android χρησιμοποιεί τον ίδιο κατάλογο και τα ίδια κείμενα, και κανένα κείμενό της δεν λείπει από μία γλώσσα."""
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent / "android"
GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
STRING = r'"(?:[^"\\]|\\.)*"'
JOINED = rf"{STRING}(?:\s*\+\s*{STRING})*"
SOURCES = sorted((ROOT / "app/src/main/java").rglob("*.kt"))

pytestmark = pytest.mark.skipif(not ROOT.exists(), reason="χωρίς τον κώδικα Android")


def test_exported_data_is_current():
    s = importlib.util.spec_from_file_location("export_data", ROOT / "export_data.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    for path, make in m.FILES.items():
        assert path.read_text(encoding="utf-8") == m.dump(make()), f"τρέξτε android/export_data.py ({path.name})"


@pytest.mark.parametrize("path", SOURCES, ids=lambda p: p.name)
def test_every_text_has_both_languages(path):
    code = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
    code = "\n".join(re.sub(r"(^|\s)//.*$", "", line) for line in code.splitlines())
    problems = []

    def check(m):
        el, en = ("".join(x[1:-1] for x in re.findall(STRING, g)).replace("!!", "") for g in m.groups())
        values = [sorted(re.findall(r"\$\{[^}]*\}|\$\w+", t)) for t in (el, en)]
        if not GREEK.search(re.sub(r"\$\{[^}]*\}", "", el)) or GREEK.search(re.sub(r"\$\{[^}]*\}", "", en)) or values[0] != values[1]:
            problems.append((el, en))
        return "tr()"
    rest = re.sub(rf"\btr\(\s*({JOINED})\s*,\s*({JOINED})\s*\)", check, code)
    # με αριθμούς όπως «0,1» και «0.1» η σύγκριση των τιμών αρκεί· εδώ ελέγχεται ότι δεν έμεινε ελληνικό κείμενο έξω από tr()
    for s in re.findall(STRING, rest):
        if GREEK.search(s) and s not in ('"Ελληνικά"', '"σ"', '"Ø"', '"ΆΈΉΊΌΎΏ"') and "@Deprecated(" + s not in rest:
            problems.append(s)
    assert not problems, problems


def test_no_internet_permission():
    manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    assert set(re.findall(r'uses-permission android:name="android\.permission\.(\w+)"', manifest)) == {
        "FOREGROUND_SERVICE", "FOREGROUND_SERVICE_MEDIA_PLAYBACK", "POST_NOTIFICATIONS", "WAKE_LOCK"}
