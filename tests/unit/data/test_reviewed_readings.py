"""Readings corrected after a check against three dictionaries (#238 to #241).

All 2,249 phrases and the 4,488 characters with two or more readings were
compared with 现代汉语规范词典, 牛津英汉汉英词典 and 超級クラウン中日辞典.

- reviewed_defaults.tsv: characters that got another default reading. The set of
  readings is unchanged.
- reviewed_phrases.tsv: phrases with a corrected reading, and phrases added so
  that words with the old default keep reading right (市长 after 长 became cháng).
- REMOVED: readings whose only evidence was a slip in the phrase data.
- KEPT: phrases that were questioned and stay as they are.
"""

import unicodedata
from functools import cache
from pathlib import Path

import pytest

from mengshen.phonics.phrase_source import load_phrases, load_reading_table

DATA = Path(__file__).resolve().parent


def _rows(name: str) -> list[list[str]]:
    return [
        unicodedata.normalize("NFC", line).split("\t")
        for line in (DATA / name).read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]


DEFAULTS = _rows("reviewed_defaults.tsv")
PHRASES = _rows("reviewed_phrases.tsv")

# cspell:disable
# (character, removed reading, readings that stay)
REMOVED = [
    ("想", "xiǎn", ["xiǎng", "xiang"]),
    ("双", "huāng", ["shuāng"]),
    ("雙", "huāng", ["shuāng"]),
    ("炸", "dàn", ["zhà", "zhá"]),
    ("爆", "zhà", ["bào", "bó"]),
    ("三", "sā", ["sān"]),
    ("堆", "tuī", ["duī"]),
    ("门", "mēn", ["mén"]),
]

# Neutral-tone readings added for 闹哄 nàohong and 翘棱 qiáoleng.
ADDED = [("哄", "hong"), ("棱", "leng")]

# Both readings are in the dictionaries; the current one stays.
KEPT = {
    "当日": "dāng/rì",
    "拨弄": "bō/nòng",
    "佣钱": "yòng/qián",
    "教训": "jiào/xùn",
    "露水": "lù/shuǐ",
}
# cspell:enable


@cache
def _table() -> dict[str, list[str]]:
    return load_reading_table()


@cache
def _phrases() -> dict[str, str]:
    return {p.text: "/".join(p.readings) for p in load_phrases()}


@pytest.mark.parametrize(
    ("code", "char", "old", "readings"), DEFAULTS, ids=[r[1] for r in DEFAULTS]
)
def test_default_reading_is_the_reviewed_one(code, char, old, readings):
    assert f"U+{ord(char):04X}" == code
    assert _table()[char] == readings.split(",")
    assert old in readings.split(",")[1:]


@pytest.mark.parametrize(("char", "removed", "stay"), REMOVED)
def test_reading_without_evidence_is_gone(char, removed, stay):
    assert removed not in _table()[char]
    assert _table()[char] == stay


@pytest.mark.parametrize(("char", "reading"), ADDED)
def test_neutral_reading_is_last(char, reading):
    assert _table()[char][-1] == reading


@pytest.mark.parametrize(
    ("phrase", "reading", "old"), PHRASES, ids=[r[0] for r in PHRASES]
)
def test_phrase_has_the_reviewed_reading(phrase, reading, old):
    assert _phrases().get(phrase) == reading
    assert reading != old


@pytest.mark.parametrize("phrase", list(KEPT))
def test_questioned_phrase_stays(phrase):
    assert _phrases().get(phrase) == unicodedata.normalize("NFC", KEPT[phrase])
