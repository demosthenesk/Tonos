"""Επισήμανση ακουστικών: ο κανόνας κρίνει από τον τύπο και από ό,τι ακούγεται, όχι από τον ρυθμό."""
import pytest
from test_app import app, ctl, win  # noqa: F401  (τα ίδια περιβάλλοντα δοκιμής)

from tonos.presets import BY_ID, PRESETS
from tonos.synth import AM, BB, MB, PN, PT, WN, Spec


@pytest.mark.parametrize("spec, want", [
    (Spec(PT, 90), 1), (Spec(PT, 20), 1), (Spec(PT, 149.9), 1), (Spec(PT, 150), 0), (Spec(PT, 440), 0),
    (Spec(PT, 5), 0), (Spec(PT, 12500), 0), (Spec(PT, 22000), 0),
    (Spec(AM, 4, 250), 0), (Spec(AM, 4, 100), 1), (Spec(AM, 90, 100), 0), (Spec(MB, 4, 250), 0), (Spec(MB, 4, 100), 1),
    (Spec(MB, 100, 100), 0), (Spec(BB, 4, 250), 2), (Spec(BB, 4, 60), 2), (Spec(WN), 0), (Spec(PN), 0),
    (Spec(PT, 90, noise="pink"), 1)])
def test_rule(spec, want):
    assert spec.headphones() == want


def test_catalogue_counts():
    n = [p.spec.headphones() for p in PRESETS]
    assert n.count(2) == sum(p.spec.kind == BB for p in PRESETS)
    assert {p.id for p in PRESETS if p.spec.headphones() == 1} == {
        "mb-6", "mb-10", "mb-40", "pt-20", "pt-90", "pt-100", "pt-110", "pt-111", "pt-120", "pt-125", "pt-130"}


def test_player_and_catalogue_show_it(win, ctl):  # noqa: F811
    note = win.pages["player"].headphones
    for i, text in (("pt-90", "Συνιστώνται"), ("bb-10-340", "Απαραίτητα"), ("pt-440", ""), ("pt-16000", "")):
        ctl.load("cat", i)
        assert text in note.text.text() and note.isHidden() == (not text)
    cat = win.pages["catalogue"]
    rows = {cat.entries[cat.list.item(i).data(256)].id: cat.list.item(i).text() for i in range(cat.list.count())}
    assert rows["pt-90"].endswith("Συνιστώνται ακουστικά") and "ακουστικά" in rows["bb-10-340"]
    assert "ακουστικά" not in rows["am-90"] and "ακουστικά" not in rows["pt-440"]


@pytest.mark.parametrize("new, volume", [
    (Spec(PT, 440), 20), (Spec(BB, 10, 340), 20), (Spec(PN), 20), (Spec(PT, 60), 80), (Spec(PT, 5), 80)])
def test_volume_falls_when_leaving_a_low_tone(ctl, new, volume):  # noqa: F811
    ctl.load("cat", "pt-90")
    ctl.set_volume(80)
    ctl._set(new)
    assert ctl.volume == volume and ctl.volume_reset == (volume == 20)
    assert BY_ID["pt-90"].spec.low()
