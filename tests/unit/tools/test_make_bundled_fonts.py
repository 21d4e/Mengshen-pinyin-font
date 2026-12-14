"""The tool that makes a bundled font again from the upstream font."""

import importlib.util
import tomllib
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[3]
FONTS = ROOT / "res" / "fonts"
spec = importlib.util.spec_from_file_location(
    "make_bundled_fonts", ROOT / "tools" / "make_bundled_fonts.py"
)
assert spec is not None
assert spec.loader is not None
make_bundled_fonts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_bundled_fonts)


def test_a_font_that_is_not_the_upstream_one_is_refused(tmp_path, capsys):
    other = FONTS / "serif" / "mplus-1m-medium.ttf"
    out = tmp_path / "out.ttf"

    assert make_bundled_fonts.main(["sans-letters", str(other), "--out", str(out)]) == 2
    assert not out.exists()
    assert "sources.toml" in capsys.readouterr().err


def test_every_file_it_makes_is_a_bundled_file():
    listed = tomllib.loads((FONTS / "sources.toml").read_text(encoding="utf-8"))
    paths = {font["path"] for font in listed["font"]}

    assert {bundled.path for bundled in make_bundled_fonts.BUNDLED.values()} <= paths


def test_the_recorded_times_are_those_of_the_bundled_files():
    for bundled in make_bundled_fonts.BUNDLED.values():
        font = TTFont(FONTS / bundled.path, lazy=True)

        assert font["head"].modified == bundled.modified


def test_the_letters_are_the_ones_the_bundled_letter_font_maps():
    font = TTFont(FONTS / "sans" / "latin-alphabet-of-SarasaMonoSC-Regular.ttf")

    assert sorted(font.getBestCmap() or {}) == sorted(
        map(ord, make_bundled_fonts.LETTERS)
    )
