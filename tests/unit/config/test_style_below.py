"""The sans style with the pinyin below the hanzi (a trial for issue #19).

It is made from the same two fonts as the sans style. The tests measure those
fonts, so that the pinyin neither touches a hanzi nor leaves the line.
"""

from dataclasses import replace

import pytest
from fontTools.ttLib import TTFont

from mengshen.config import FontType, NameID, PinyinPosition, style_below, style_of
from mengshen.config.styles import STYLES
from mengshen.scripts.retrieve_latin_alphabet import ALPHABET

ABOVE = style_of(FontType.SANS)
BELOW = style_below(FontType.SANS)
CANVAS = BELOW.metadata.pinyin_canvas


def letter_reach() -> tuple[float, float]:
    """The lowest and highest y of the pinyin letters, from their baseline."""
    font = TTFont(BELOW.alphabet_font)
    cmap = font.getBestCmap() or {}
    glyphs = [font["glyf"][cmap[ord(c)]] for c in ALPHABET if ord(c) in cmap]
    advance_height, _ = font["vmtx"][cmap[ord("ǚ")]]
    scale = CANVAS.height / advance_height
    lowest = float(min(g.yMin for g in glyphs) * scale)
    highest = float(max(g.yMax for g in glyphs) * scale)
    return lowest, highest


def test_it_is_not_one_of_the_styles_ci_and_the_release_build():
    assert BELOW not in STYLES.values()


def test_only_the_place_of_the_pinyin_differs_from_the_sans_style():
    assert CANVAS.position is PinyinPosition.BELOW
    assert ABOVE.metadata.pinyin_canvas.position is PinyinPosition.ABOVE
    canvas = replace(
        CANVAS,
        base_line=ABOVE.metadata.pinyin_canvas.base_line,
        position=PinyinPosition.ABOVE,
    )
    assert replace(BELOW.metadata, pinyin_canvas=canvas) == ABOVE.metadata
    assert (BELOW.base_font, BELOW.alphabet_font) == (
        ABOVE.base_font,
        ABOVE.alphabet_font,
    )


def test_it_installs_beside_the_sans_style():
    """Two fonts with one family or PostScript name replace each other."""
    shared = {NameID.FAMILY, NameID.FULL_NAME, NameID.POSTSCRIPT_NAME, NameID.UNIQUE_ID}

    def names(style) -> set[str]:
        return {e["nameString"] for e in style.name_table if e["nameID"] in shared}

    assert names(ABOVE).isdisjoint(names(BELOW))
    assert "Mengshen Sans Below" in names(BELOW)
    assert BELOW.output_file == "Mengshen-Sans-Below.ttf"


def test_the_pinyin_starts_under_the_common_hanzi():
    """No hanzi of the common block reaches the tallest letter."""
    font = TTFont(BELOW.base_font)
    cmap = font.getBestCmap() or {}
    hanzi = [font["glyf"][name] for u, name in cmap.items() if 0x4E00 <= u <= 0x9FFF]
    bottoms = sorted(g.yMin for g in hanzi if g.numberOfContours)
    _, highest = letter_reach()

    assert CANVAS.base_line + highest <= bottoms[0]


def test_the_pinyin_ends_inside_the_descent_of_the_font():
    lowest, _ = letter_reach()
    descender = TTFont(BELOW.base_font)["hhea"].descender

    assert CANVAS.base_line + lowest >= descender - CANVAS.height


@pytest.mark.parametrize("font_type", [FontType.SERIF, FontType.HANDWRITTEN])
def test_no_other_style_has_a_version_below_yet(font_type):
    with pytest.raises(ValueError, match="no version with the pinyin below"):
        style_below(font_type)
