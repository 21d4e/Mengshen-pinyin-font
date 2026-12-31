"""Taiwan place names with 崁 and 舺.

舺 defaults to xiá (pinyin.txt's first reading), so 艋舺 keeps its place-name
reading jiǎ through a phrases.txt entry, attested in pinyin-data (cc_cedict.txt).
赤崁楼 reads kàn, the default of 崁 and the reading of the dictionaries (#240).
"""

import unicodedata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
PHRASES = ROOT / "res" / "phonics" / "duo_yin_zi" / "phrases.txt"

# word -> reading
# cspell:disable
EXPECTED_PHRASES = {
    "赤崁楼": "chì/kàn/lóu",
    "赤崁樓": "chì/kàn/lóu",
    "艋舺": "měng/jiǎ",
}
# cspell:enable


def _phrases() -> dict[str, str]:
    table = {}
    for line in PHRASES.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#") or ":" not in line:
            continue
        text, reading = line.split(":", 1)
        table[text.strip()] = unicodedata.normalize("NFC", reading.strip())
    return table


@pytest.mark.parametrize("word", list(EXPECTED_PHRASES))
def test_phrase_present_with_reading(word):
    assert _phrases().get(word) == unicodedata.normalize("NFC", EXPECTED_PHRASES[word])
