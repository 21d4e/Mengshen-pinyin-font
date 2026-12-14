#!/usr/bin/env python
"""Make a bundled font file again from the font upstream distributes.

    python tools/make_bundled_fonts.py sans-base SarasaGothicSC-Regular.ttf
    python tools/make_bundled_fonts.py sans-letters SarasaMonoSC-Regular.ttf

The input is the font taken out of the upstream archive that
res/fonts/sources.toml names. The result is written to --out (default: a file
of the same name in the current folder, never over the bundled one) and its
SHA-256 is compared with the one sources.toml records: the bundled file is
the file this makes, byte for byte.

That holds with the fontTools uv.lock pins. A new fontTools can compile a
table differently; the fonts then still hold the same glyphs.

The other bundled files cannot be made again: see their `changes` in
sources.toml.
"""

import argparse
import hashlib
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "res" / "fonts"

# The letters the pinyin uses that Sarasa Mono SC has, and the space
LETTERS = " abcdefghijklmnopqrstuvwxyzàáèéêìíòóùúüāēěīńňōūǎǐǒǔǖǘǚǜǹɑḿếề"


def other_base_fonts_cover() -> set[int]:
    """The code points the serif and handwritten base fonts cover."""
    covered: set[int] = set()
    for font in (
        FONTS / "serif" / "SourceHanSerifCN-Regular.ttf",
        FONTS / "handwritten" / "XiaolaiMonoSC-without-Hangul-Regular.ttf",
    ):
        covered |= set(TTFont(font, lazy=True).getBestCmap() or {})
    return covered


def cut_down(upstream: Path, code_points: set[int], options: subset.Options) -> TTFont:
    font = cast(TTFont, subset.load_font(str(upstream), options))
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=code_points)
    subsetter.subset(font)
    return font


def sans_base(upstream: Path) -> TTFont:
    """Sarasa Gothic SC, cut down to what the other two styles cover.

    The whole font has 48,741 glyphs; with the pinyin glyphs the build adds,
    that is over the 65,535 a TrueType font can hold.
    """
    options = subset.Options(
        layout_features="*",
        name_IDs="*",
        name_languages="*",
        glyph_names=True,
        notdef_glyph=True,
        notdef_outline=True,
        recommended_glyphs=True,
    )
    return cut_down(upstream, other_base_fonts_cover(), options)


def sans_letters(upstream: Path) -> TTFont:
    """The pinyin letters of Sarasa Mono SC, each drawn with its own contours.

    The build copies a letter by its contours, so a letter drawn with
    components (í as a stem and a mark) would lose them.
    """
    options = subset.Options(
        layout_features=[],
        hinting=False,
        glyph_names=True,
        name_languages="*",
        notdef_outline=True,
    )
    font = cut_down(upstream, {ord(letter) for letter in LETTERS}, options)
    glyf = font["glyf"]
    glyphs = font.getGlyphSet()
    drawn = {}
    for name in font.getGlyphOrder():
        if glyf[name].isComposite():
            recording = DecomposingRecordingPen(glyphs)
            glyphs[name].draw(recording)
            pen = TTGlyphPen(None)
            recording.replay(pen)
            drawn[name] = pen.glyph()
    for name, glyph in drawn.items():
        glyf[name] = glyph
    return font


@dataclass(frozen=True)
class Bundled:
    """One bundled file this tool makes."""

    path: str
    upstream_sha256: str
    make: Callable[[Path], TTFont]
    # head.modified of the bundled file: when it was first made
    modified: int


BUNDLED = {
    "sans-base": Bundled(
        "sans/SarasaGothicSC-Regular.ttf",
        "9b5be484045c34fa9e606963cc44a2ee6bd57417e5056d5dd5daf074ab02082c",
        sans_base,
        3879626606,
    ),
    "sans-letters": Bundled(
        "sans/latin-alphabet-of-SarasaMonoSC-Regular.ttf",
        "5b772d5570ca1f09e478c530ef3570934c3979a139e0d018e3fa7e6a8716105d",
        sans_letters,
        3879942756,
    ),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recorded_sha256(path: str) -> str:
    listed = tomllib.loads((FONTS / "sources.toml").read_text(encoding="utf-8"))
    return next(str(font["sha256"]) for font in listed["font"] if font["path"] == path)


def save(font: TTFont, modified: int, out: Path) -> None:
    """Write the font as the bundled files were written.

    Every glyph is compiled again and the bounds are calculated again. The
    post table gets format 2.0: otfccbuild writes the names of the glyphs the
    build adds (`X.ss00`) only then, and the checks find glyphs by name.
    """
    post = cast(Any, font["post"])
    post.formatType = 2.0
    post.extraNames = []
    post.mapping = {}
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyf[name].expand(glyf)
    font["head"].modified = modified
    font.recalcTimestamp = False
    font.recalcBBoxes = True
    font.save(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("file", choices=sorted(BUNDLED))
    parser.add_argument("upstream", type=Path, help="the font from the archive")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)

    bundled = BUNDLED[args.file]
    if sha256(args.upstream) != bundled.upstream_sha256:
        print(
            f"{args.upstream} is not the font {bundled.path} was made from "
            f"(SHA-256 {bundled.upstream_sha256}): see its entry in "
            "res/fonts/sources.toml.",
            file=sys.stderr,
        )
        return 2
    out = args.out or Path(Path(bundled.path).name)
    if out.resolve() == (FONTS / bundled.path).resolve():
        print(
            "--out is the bundled file itself; write somewhere else.", file=sys.stderr
        )
        return 2
    save(bundled.make(args.upstream), bundled.modified, out)
    if sha256(out) != recorded_sha256(bundled.path):
        print(f"{out} differs from the bundled {bundled.path}.", file=sys.stderr)
        return 1
    print(f"{out} is the bundled {bundled.path}, byte for byte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
