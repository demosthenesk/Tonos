"""Κάθε χαρακτήρας που δείχνει το πρόγραμμα υπάρχει στη γραμματοσειρά που έρχεται μαζί του: πουθενά κουτάκια."""
import ast
import unicodedata
from pathlib import Path

import pytest
from test_app import app, win  # noqa: F401  (τα ίδια περιβάλλοντα δοκιμής)
from test_app import ctl  # noqa: F401

from tonos.qt import QLabel, QPushButton, QtGui, QFontInfo
from tonos.ui.style import CHARS, FONT, FONT_FILES, load_fonts, missing_chars

SRC = Path(__file__).parent.parent / "tonos"


def shown():
    """Οι χαρακτήρες όλων των κειμένων του κώδικα (όχι των σχολίων), και τα κεφαλαία τους."""
    out = set()
    for p in SRC.rglob("*.py"):
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                out |= set(n.value) | set(n.value.upper())
    return {c for c in out if ord(c) > 126 and unicodedata.category(c) not in ("Cf", "Mn", "Cc")}


def test_the_list_of_characters_is_complete():
    assert not shown() - set(CHARS)


@pytest.mark.parametrize("name", FONT_FILES)
def test_the_font_file_has_every_character(app, name):  # noqa: F811
    f = QtGui.QRawFont(str(SRC / "fonts" / name), 16)
    assert f.isValid() and f.familyName() == FONT
    missing = [c for c in CHARS + "".join(map(chr, range(32, 127))) if not f.supportsCharacter(ord(c))]
    assert not missing


def test_the_program_uses_its_own_font(win):  # noqa: F811
    assert set(load_fonts()) == {FONT} and missing_chars() == []
    for key in ("player", "catalogue", "evidence", "mine", "export", "settings", "info"):
        win.go(key)
        for w in win.pages[key].findChildren(QLabel) + win.pages[key].findChildren(QPushButton):
            w.ensurePolished()
            assert QFontInfo(w.font()).family() == FONT


def test_licence_is_shipped():
    assert "SIL OPEN FONT LICENSE" in (SRC / "fonts/OFL.txt").read_text(encoding="utf-8")
    root = SRC.parent / "packaging"
    assert "tonos/fonts/*" in (root / "tonos.spec").read_text(encoding="utf-8")
    assert "tonos/fonts/*" in (root / "xp/tonos_xp.spec").read_text(encoding="utf-8")
