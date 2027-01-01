"""Traditional 長 reads zhǎng in titles and in words for growth and age.

The default reading of 長 is cháng (長城), so 市長, 校長 and 長大 need a phrase
each. traditional_chang_phrases.tsv lists them, together with the longer strings
that keep cháng where such a word appears by chance (湖南省長沙市).
"""

import unicodedata
from functools import cache
from pathlib import Path

import pytest

from mengshen.phonics.phrase_source import load_phrases, load_reading_table

FIXTURE = Path(__file__).resolve().parent / "traditional_chang_phrases.tsv"
ROWS = [
    unicodedata.normalize("NFC", line).split("\t")
    for line in FIXTURE.read_text(encoding="utf-8").splitlines()
    if line and not line.startswith("#")
]


@cache
def _phrases() -> dict[str, str]:
    return {p.text: "/".join(p.readings) for p in load_phrases()}


def test_the_default_reading_stays():
    assert load_reading_table()["長"][0] == "cháng"


@pytest.mark.parametrize(("phrase", "reading"), ROWS, ids=[row[0] for row in ROWS])
def test_phrase_has_the_reading(phrase, reading):
    assert _phrases().get(phrase) == reading
