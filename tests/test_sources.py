"""Οι αριθμοί [1]–[54] είναι ίδιοι με του καταλόγου. Οι προσθήκες του προγράμματος παίρνουν τους επόμενους."""
import re
from pathlib import Path

import pytest

from tonos.presets import SOURCES, SOURCES_NOTE

LINES = Path(__file__).with_name("catalogue_sources.txt").read_text(encoding="utf-8").splitlines()
CATALOGUE = Path(__file__).resolve().parents[3] / "Κατάλογος_Ακουστικών_Συχνοτήτων_0.1-22000_Hz.md"


def words(text):
    return set(re.findall(r"[a-z]{3,}|\d{4,}", text.lower().replace("12.500", "12500")))


def test_same_number_same_source():
    assert [int(line.split(".")[0]) for line in LINES] == list(range(1, 55))
    for line in LINES:
        n, rest = line.split(". ", 1)
        title, url = rest.rsplit(" ", 1)
        ours = SOURCES[int(n)]
        assert ours[1] == url, n
        assert words(ours[0]) == words(title), n


def test_additions_come_after_the_catalogue():
    assert list(SOURCES) == list(range(1, 57))
    for text in SOURCES_NOTE:
        assert "[54]" in text and "[55]" in text and "[56]" in text


@pytest.mark.skipif(not CATALOGUE.exists(), reason="ο κατάλογος του χρήστη δεν είναι σε αυτόν τον υπολογιστή")
def test_list_matches_the_catalogue_file():
    text = CATALOGUE.read_text(encoding="utf-8")
    assert re.findall(r"^(\d+\. .*https?://\S+)\s*$", text, re.M) == LINES
