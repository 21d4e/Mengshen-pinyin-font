"""长 and 長 read zhǎng in titles and in words for growth and age.

The default reading is cháng (长城), so 市長, 校長 and 長大 need a phrase each.
chang_phrases.tsv lists them for the traditional script, together with the longer
strings of both scripts that keep cháng where such a word appears by chance
(湖南省长沙市 has 省长, 1947年長篇小說 has 年長).
"""

import unicodedata
from functools import cache
from pathlib import Path

import pytest

from mengshen.phonics.phrase_source import load_phrases, load_reading_table

FIXTURE = Path(__file__).resolve().parent / "chang_phrases.tsv"
ROWS = [
    unicodedata.normalize("NFC", line).split("\t")
    for line in FIXTURE.read_text(encoding="utf-8").splitlines()
    if line and not line.startswith("#")
]


@cache
def _phrases() -> dict[str, str]:
    return {p.text: "/".join(p.readings) for p in load_phrases()}


@pytest.mark.parametrize("char", ["长", "長"])
def test_the_default_reading_stays(char):
    assert load_reading_table()[char][0] == "cháng"


@pytest.mark.parametrize(("phrase", "reading"), ROWS, ids=[row[0] for row in ROWS])
def test_phrase_has_the_reading(phrase, reading):
    assert _phrases().get(phrase) == reading
