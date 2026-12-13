"""Draw what a Mengshen font shows (default, every IVS reading, text) as a PNG.

Usage (run from anywhere):
  uv run --with pillow --with fonttools --with freetype-py \
      --with "uharfbuzz>=0.56.3" python render_glyphs.py FONT [FONT ...]
      --chars 欸誒呣 [--text "背着手"] [--size 90] [--out sheet.png]

- --chars: one row per character: the default glyph, then each variation
  sequence the font's cmap format 14 table has for it. Each cell is labelled
  with the selector and the glyph HarfBuzz chose.
- --text: one more row, the string shaped as an application shapes it, so
  the readings a phrase changes (`rclt`) show.
- Several fonts: one block per font, stacked vertically.

HarfBuzz shapes and FreeType draws the glyphs it chose. Pillow's own layout
ignores variation selectors and GSUB, so it would draw the default reading
in every cell.
"""

import argparse
import sys
from pathlib import Path

import freetype
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

LABEL_FONTS = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
]


def label_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in LABEL_FONTS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def ivs_selectors(font: TTFont) -> dict[int, list[int]]:
    """Map base code point -> sorted selectors that have a glyph."""
    result: dict[int, list[int]] = {}
    for table in font["cmap"].tables:
        if table.format != 14:
            continue
        for selector, pairs in table.uvsDict.items():
            for base, _glyph in pairs:
                result.setdefault(base, []).append(selector)
    return {base: sorted(set(selectors)) for base, selectors in result.items()}


class Shaped:
    """A font that shapes text with HarfBuzz and draws it with FreeType."""

    def __init__(self, path: str, size: int) -> None:
        self.path = path
        self.size = size
        self.tt = TTFont(path, lazy=True)
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.face = freetype.Face(path)
        self.face.set_pixel_sizes(0, size)

    def shape(self, text: str) -> list[tuple[int, float, float, float]]:
        """(glyph id, x advance, x offset, y offset) of each glyph of
        `text`, in pixels, with the features that are on by default."""
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb_font, buffer)
        scale = self.size / self.upem
        return [
            (
                info.codepoint,
                pos.x_advance * scale,
                pos.x_offset * scale,
                pos.y_offset * scale,
            )
            for info, pos in zip(
                buffer.glyph_infos, buffer.glyph_positions, strict=True
            )
        ]

    def names(self, text: str) -> list[str]:
        return [self.order[glyph] for glyph, *_ in self.shape(text)]

    def width(self, text: str) -> int:
        return int(sum(advance for _, advance, _, _ in self.shape(text)))

    def draw(self, image: Image.Image, x: float, baseline: float, text: str) -> None:
        for glyph, advance, dx, dy in self.shape(text):
            self.face.load_glyph(
                glyph, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING
            )
            slot = self.face.glyph
            bitmap = slot.bitmap
            if bitmap.width and bitmap.rows:
                # The pitch may be wider than the row: take each row's pixels.
                rows = [
                    bytes(
                        bitmap.buffer[
                            r * bitmap.pitch : r * bitmap.pitch + bitmap.width
                        ]
                    )
                    for r in range(bitmap.rows)
                ]
                mask = Image.frombytes("L", (bitmap.width, bitmap.rows), b"".join(rows))
                at = (
                    int(x + dx + slot.bitmap_left),
                    int(baseline - dy - slot.bitmap_top),
                )
                image.paste("black", at, mask)
            x += advance


def render_block(font_path: str, chars: str, text: str | None, size: int):
    font = Shaped(font_path, size)
    small = label_font(max(12, size // 7))
    title = label_font(max(14, size // 5))
    selectors = ivs_selectors(font.tt)
    cell_w, cell_h = int(size * 1.8), int(size * 1.7)
    label_h = int(size * 0.5)
    # The pinyin stands above the em box, so the baseline sits low in a cell.
    baseline = int(size * 1.45)

    rows: list[list[tuple[str, str]]] = []
    for ch in chars:
        # Label with the code point only: system label fonts lack rare hanzi.
        cells = [(ch, f"U+{ord(ch):04X} default")]
        for sel in selectors.get(ord(ch), []):
            cells.append((ch + chr(sel), f"U+{sel:04X}"))
        rows.append(cells)

    width = max([len(r) for r in rows] + [1]) * cell_w + 20
    text_w = font.width(text) + 40 if text else 0
    width = max(width, text_w, 400)
    height = 40 + len(rows) * (cell_h + label_h) + (cell_h if text else 0)

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 8), Path(font_path).name, font=title, fill="#555")
    y = 40
    for cells in rows:
        for i, (s, label) in enumerate(cells):
            x = 10 + i * cell_w
            font.draw(img, x, y + baseline, s)
            draw.text((x, y + cell_h), label, font=small, fill="#666")
            shown = " ".join(font.names(s))
            draw.text((x, y + cell_h + label_h // 2), shown, font=small, fill="#999")
        y += cell_h + label_h
    if text:
        font.draw(img, 10, y + baseline, text)
    return img


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("fonts", nargs="+", help="font files (.ttf/.otf)")
    p.add_argument("--chars", default="", help="characters, one row each")
    p.add_argument("--text", help="one more row: a string, shaped")
    p.add_argument("--size", type=int, default=90)
    p.add_argument("--out", default="glyph_sheet.png")
    args = p.parse_args(argv)
    if not args.chars and not args.text:
        p.error("give --chars and/or --text")

    blocks = [render_block(f, args.chars, args.text, args.size) for f in args.fonts]
    sheet = Image.new(
        "RGB",
        (max(b.width for b in blocks), sum(b.height for b in blocks)),
        "white",
    )
    y = 0
    for b in blocks:
        sheet.paste(b, (0, y))
        y += b.height
    sheet.save(args.out)
    print(Path(args.out).resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
