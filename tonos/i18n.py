"""Γλώσσα διεπαφής.

Κάθε κείμενο γράφεται δίγλωσσο στο σημείο που χρησιμοποιείται: tr("ελληνικά", "English"). Έτσι δεν υπάρχουν κλειδιά
που μπορεί να λείπουν από μία γλώσσα· το tests/test_i18n.py ελέγχει ότι κανένα ελληνικό κείμενο δεν μένει εκτός tr().
"""
import os
import sys

LANGUAGES = {"el": "Ελληνικά", "en": "English"}
_lang = "en"


def set_language(code: str):
    global _lang
    _lang = code if code in LANGUAGES else "en"


def language() -> str:
    return _lang


def tr(el: str, en: str) -> str:
    return el if _lang == "el" else en


def system_language(names=None) -> str:
    """'el' αν η γλώσσα του συστήματος είναι ελληνική, αλλιώς 'en'."""
    if names is None:
        names = []
        if sys.platform.startswith("linux"):
            # Η σειρά του gettext. Το LANGUAGE είναι λίστα προτίμησης: μετρά η πρώτη.
            names = [os.environ.get(v, "").split(":")[0] for v in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")]
        names = [n for n in names if n]
        if not names:
            from tonos.qt import QLocale
            names = list(QLocale.system().uiLanguages())
    first = names[0].lower().replace("_", "-") if names else ""
    return "el" if first.split("-")[0].split(".")[0] == "el" else "en"


def num(v: float, decimals: int = 3) -> str:
    """Αριθμός χωρίς περιττά μηδενικά, με το δεκαδικό σημείο της γλώσσας."""
    s = f"{v:.{decimals}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",") if _lang == "el" else s


def hz(v: float) -> str:
    return f"{num(v)} Hz"


def parse_number(text: str) -> float:
    """Δέχεται και κόμμα και τελεία ως υποδιαστολή, σε κάθε γλώσσα. ValueError αν δεν είναι αριθμός."""
    t = text.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
    if not t or t.count(".") > 1 or not t.replace(".", "").isascii() or not t.replace(".", "").isdigit():
        raise ValueError(text)
    return float(t)
