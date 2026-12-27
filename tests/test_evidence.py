"""Η σελίδα «Τεκμηρίωση»: κάθε βαθμός εξηγείται, τα πλήθη συμφωνούν και τα σήματα ανοίγουν τον σωστό βαθμό."""
import pytest
from test_app import app, ctl, wait, win  # noqa: F401  (τα ίδια περιβάλλοντα δοκιμής)

from tonos import i18n
from tonos.evidence import COMBINED, GRADE_INFO, USES_INFO, grade_counts
from tonos.presets import GRADES, SOURCES, USE_STATUS, all_entries
from tonos.qt import QPushButton

ENTRIES = {e.id: e for e in all_entries()}


def test_every_grade_in_the_data_is_explained():
    assert {g for e in all_entries() for g in e.grade} == set(GRADES) == set(GRADE_INFO)
    assert list(GRADES) == list(GRADE_INFO)


def test_examples_are_real_entries_with_that_grade():
    for g, (_, _, entry, _, refs) in GRADE_INFO.items():
        assert ENTRIES[entry].grade == (g,)
        assert refs and set(refs) <= set(ENTRIES[entry].sources) <= set(SOURCES)
    assert {"/".join(ENTRIES[e].grade) for e, _, _ in COMBINED} == {"A/B", "C/N", "B/Ø", "A/D"}
    for e, _, refs in COMBINED:
        assert refs and set(refs) <= set(ENTRIES[e].sources)
        assert ENTRIES[e].grade_note


def test_labels_are_those_of_the_uses_field():
    assert [n for n, _ in USES_INFO] == [USE_STATUS[k] for k in "SED"]


@pytest.mark.parametrize("lang", ("el", "en"))
def test_counts_and_links_to_the_catalogue(win, lang):  # noqa: F811
    i18n.set_language(lang)
    win.build()
    win.go("catalogue")
    cat = win.pages["catalogue"]
    cat.search.setText("432")
    for g in GRADES:
        win.go("evidence")
        link = win.pages["evidence"].links[g]
        total, playable = grade_counts(g)
        assert f" {total} " in link.text() + " " and playable <= total
        link.click()
        assert win.current == "catalogue" and cat.grade.currentData() == g
        assert cat.search.text() == "" and cat.list.count() == total
        assert all(g in cat.entries[cat.list.item(i).data(0x0100)].grade for i in range(total))


def test_badges_open_their_grade(win, ctl):  # noqa: F811
    win.show()
    win.resize(1180, 780)
    ctl.load("cat", "pt-528")
    for source in ("player", "catalogue"):
        if source == "catalogue":
            win.go("catalogue")
            p = win.pages["catalogue"]
            p.search.setText("528")
            ids = [p.entries[p.list.item(i).data(0x0100)].id for i in range(p.list.count())]
            p.list.setCurrentRow(ids.index("pt-528"))
        for g in ("C", "N", "D"):
            win.go(source)
            wait(60)
            badge = next(b for b in win.pages[source].evidence.findChildren(QPushButton) if b.text() == g and b.isVisible())
            assert badge.focusPolicy() & 0x1 and g in badge.accessibleName() and len(badge.accessibleName()) > 12
            badge.click()
            page = win.pages["evidence"]
            wait(400)
            assert win.current == "evidence"
            top = page.cards[g].y() - page.area.verticalScrollBar().value()
            assert 0 <= top <= 40, (g, top)
            assert page.links[g].hasFocus() or win.focusWidget() is page.links[g]
