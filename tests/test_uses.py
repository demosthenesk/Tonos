"""Οι εφαρμογές κάθε ήχου: ρητά γραμμένες, με πηγή, μετάφραση και το είδος της τεκμηρίωσης."""
import re

import pytest
from test_app import app, ctl, win  # noqa: F401  (τα ίδια περιβάλλοντα δοκιμής)

from tonos import i18n
from tonos.presets import (BY_ID, CHAKRA_NOTE, NOISE_USES, PRESETS, SOURCES, USE_NAMES, USE_STATUS, USE_STIMULUS, USES, all_entries, uses_of)
from tonos.synth import AM, BB, PN, PT, WN, Spec
from tonos.texts import use_line, uses_note

GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")


def test_every_entry_has_uses_or_an_explicit_none():
    assert set(USES) == {e.id for e in all_entries()}


@pytest.mark.parametrize("e", all_entries(), ids=lambda e: e.id)
def test_labels_come_from_the_entry(e):
    assert len({t for t, _, _ in USES[e.id]}) == len(USES[e.id])
    for tag, status, refs in USES[e.id]:
        assert tag in USE_NAMES and status in USE_STATUS
        assert refs and set(refs) <= set(e.sources)
        # το είδος δεν μπορεί να είναι καλύτερο από τους βαθμούς του καταλόγου
        if status == "E":
            assert {"A", "B"} & set(e.grade)
        if status in "SU":
            assert {"A", "B", "C"} & set(e.grade)
        if status == "D":
            assert getattr(e, "claim", None) or "D" in e.grade or e.id == "info-schumann"
    if set(e.grade) == {"D"}:
        assert {s for _, s, _ in USES[e.id]} == {"D"}
    if set(e.grade) == {"N"}:
        assert {s for _, s, _ in USES[e.id]} == {"N"}


def test_translations():
    used = {t for u in USES.values() for t, _, _ in u} | {t for t, _, _ in NOISE_USES}
    assert used == set(USE_NAMES)
    for el, en in [*USE_NAMES.values(), *USE_STATUS.values(), *USE_STIMULUS.values()]:
        assert GREEK.search(el) and en and not GREEK.search(en)
    assert len({v[0] for v in USE_NAMES.values()}) == len({v[1] for v in USE_NAMES.values()}) == len(USE_NAMES)


def test_telepathy_belongs_only_to_noise():
    assert not any(t == "telepathy" for u in USES.values() for t, _, _ in u)
    for k in (WN, PN):
        assert [(t, s) for t, s, _ in uses_of(Spec(k, 440))[0]] == [("telepathy", "D")]
    assert all(n in SOURCES for _, _, r in NOISE_USES for n in r)
    # θόρυβος φόντου πίσω από τόνο δεν είναι το ερέθισμα των πειραμάτων
    assert uses_of(Spec(PT, 123, noise="white")) == ((), "", False)


def test_custom_frequency_matches_only_exactly():
    assert uses_of(Spec(PT, 852))[0] == USES["pt-852"]
    for s in (Spec(PT, 852.001), Spec(PT, 851), Spec(AM, 852), Spec(AM, 7.83), Spec(BB, 7.83)):
        assert uses_of(s) == ((), "", False)
    both = uses_of(Spec(BB, 6, 300))[0]
    assert set(both) == set(USES["bb-6-250"]) | set(USES["bb-6-340"])


def test_wording():
    i18n.set_language("el")
    assert use_line(("sleep", "S", (1,))) == ("Ύπνος", "Μελετήθηκε [1]")
    assert use_line(USES["pt-528"][0], BY_ID["pt-528"].studied) == ("Στρες και ένταση", "Μελετήθηκε (με μουσική) [28]")
    assert "με μουσική" not in use_line(USES["pt-528"][2], "MT")[1]
    assert "καταγεγραμμένη" in uses_note((), False) and "δεν αναφέρει" in uses_note((), True)
    i18n.set_language("en")
    assert use_line(("sleep", "N", (1,))) == ("Sleep", "Studied, no effect found [1]")


def test_field_filter_and_search(win, ctl):
    page = win.pages["player"]
    ctl.load("cat", "pt-852")
    assert "Διαίσθηση" in page.uses_label.text() and "Ισχυρισμός χωρίς απόδειξη [23]" in page.uses_label.text()
    ctl.edit(freq=853.0)
    assert "καταγεγραμμένη" in page.uses_label.text()
    ctl.edit(kind=PN)
    assert "Ganzfeld" in page.uses_label.text()
    p = win.pages["catalogue"]

    def shown():
        return {p.entries[p.list.item(i).data(0x0100)].id for i in range(p.list.count())}
    p.use.setCurrentIndex(p.use.findData("sleep"))
    p.fill()
    assert shown() == {k for k, u in USES.items() if any(t == "sleep" for t, _, _ in u)}
    p.use.setCurrentIndex(0)
    for q in ("Intuition", "διαίσθηση"):
        p.search.setText(q)
        assert "pt-852" in shown()
    p.search.setText("")
    assert len(shown()) == len(PRESETS) + 20


CHAKRAS = (396, 417, 528, 639, 741, 852, 963)


def test_chakras_are_unproven_claims_with_added_sources(win, ctl):
    p = win.pages["catalogue"]
    names = [p.use.itemText(i) for i in range(p.use.count())]
    first = names.index(USE_NAMES["chakra1"][0])
    assert names.index("Αγάπη") < names.index("Άγχος") < names.index("Διάθεση") < names.index("Ύπνος")
    assert names[first:first + 7] == [USE_NAMES[f"chakra{n}"][0] for n in range(1, 8)]
    for n, f in enumerate(CHAKRAS, 1):
        tag = f"chakra{n}"
        assert [k for k, u in USES.items() if any(t == tag for t, _, _ in u)] == [f"pt-{f}"]
        use = next(u for u in USES[f"pt-{f}"] if u[0] == tag)
        assert use[1] == "D" and min(use[2]) > 54
        assert "με μουσική" not in use_line(use, BY_ID[f"pt-{f}"].studied)[1]
        assert CHAKRA_NOTE[0] in uses_note(USES[f"pt-{f}"], True)
        ctl.load("cat", f"pt-{f}")
        assert USE_NAMES[tag][0] in win.pages["player"].uses_label.text()
        for q in USE_NAMES[tag][0].split("(")[1].rstrip(")"), USE_NAMES[tag][1].split("(")[1].rstrip(")"):
            p.search.setText(q)
            assert f"pt-{f}" in {p.entries[p.list.item(i).data(0x0100)].id for i in range(p.list.count())}
    for q in ("τσάκρα", "chakra", "ΤΣΑΚΡΑ"):
        p.search.setText(q)
        assert [p.entries[p.list.item(i).data(0x0100)].id for i in range(p.list.count())] == [f"pt-{f}" for f in CHAKRAS]
    p.search.setText("")
    assert "528" in uses_note(USES["pt-528"], True) and "936" in uses_note(USES["pt-963"], True)
    assert CHAKRA_NOTE[0] not in uses_note(USES["pt-440"], True)
