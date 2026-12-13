"""res/fonts/sources.toml describes every font file the repository bundles."""

import hashlib
import tomllib

import pytest
from fontTools.ttLib import TTFont

from mengshen.config import ProjectPaths

FONTS = ProjectPaths().fonts_dir
SOURCES = tomllib.loads((FONTS / "sources.toml").read_text(encoding="utf-8"))["font"]
LISTED = {entry["path"]: entry for entry in SOURCES}
BUNDLED = sorted(
    str(path.relative_to(FONTS))
    for path in FONTS.rglob("*")
    if path.suffix.lower() in (".ttf", ".otf", ".ttc")
)


def test_every_bundled_font_is_listed_and_nothing_else():
    assert sorted(LISTED) == BUNDLED


@pytest.mark.parametrize("path", BUNDLED)
def test_a_bundled_font_is_the_file_the_list_describes(path):
    entry = LISTED[path]
    digest = hashlib.sha256((FONTS / path).read_bytes()).hexdigest()
    names = TTFont(FONTS / path, lazy=True)["name"]

    assert digest == entry["sha256"]
    assert names.getDebugName(1) == entry["family"]
    assert names.getDebugName(5) == entry["version"]
    assert names.getDebugName(0) == entry["copyright"]


@pytest.mark.parametrize("entry", SOURCES, ids=lambda entry: entry["path"])
def test_an_entry_says_where_the_font_came_from_and_under_what_license(entry):
    for key in ("upstream", "license", "license_source", "changes", "used_for"):
        assert entry.get(key, "").strip(), f"{entry['path']} has no {key}"


@pytest.mark.parametrize("entry", SOURCES, ids=lambda entry: entry["path"])
def test_the_license_text_of_a_bundled_font_is_in_the_repository(entry):
    text = (FONTS / entry["license_file"]).read_text(encoding="utf-8")
    assert len(text) > 100


def test_every_license_text_belongs_to_a_bundled_font():
    kept = sorted(
        str(path.relative_to(FONTS)) for path in (FONTS / "licenses").iterdir()
    )
    assert kept == sorted({entry["license_file"] for entry in SOURCES})
