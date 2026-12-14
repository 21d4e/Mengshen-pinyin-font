"""The lines of text the README introduction images are checked on."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location(
    "make_intro_images", ROOT / "tools" / "make_intro_images.py"
)
assert spec is not None
assert spec.loader is not None
make_intro_images = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_intro_images)


def test_a_coloured_character_stays_in_its_phrase():
    body = "<div class=note><p class=zh>银<em>行</em></p><p class=zh><em>行</em>走</p></div>"

    assert make_intro_images.shown_lines(body) == ["银行", "行走"]


def test_text_without_chinese_is_left_out():
    body = "<p class=sub>A font that writes pinyin for you.</p><p class=zh>音乐</p>"

    assert make_intro_images.shown_lines(body) == ["音乐"]


def test_every_image_has_lines_to_check():
    counts = dict.fromkeys(make_intro_images.CHARACTER_LISTS, "1 / 1")

    for page in make_intro_images.PAGES:
        assert make_intro_images.shown_lines(page.body.format(**counts))


def test_every_style_has_an_image():
    from mengshen.config.styles import STYLES

    shown = sorted(page.font for page in make_intro_images.PAGES)
    assert shown == sorted(style.output_file for style in STYLES.values())
