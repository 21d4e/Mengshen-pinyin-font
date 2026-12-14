"""The name records each font is built with."""

import tomllib
from pathlib import Path

import pytest

from mengshen.config import ProjectPaths
from mengshen.config.font_name_tables import HANDWRITTEN, SANS, SERIF, NameID
from mengshen.config.styles import STYLES

WINDOWS = 3
WINDOWS_UNICODE_BMP = 1
ENGLISH, SIMPLIFIED_CHINESE, TRADITIONAL_CHINESE, JAPANESE = 1033, 2052, 1028, 1041

TABLES = pytest.mark.parametrize(
    "table", [SERIF, HANDWRITTEN, SANS], ids=["serif", "handwritten", "sans"]
)


@TABLES
def test_every_record_is_a_windows_unicode_record(table):
    """Current macOS reads the Windows records too, so the Mac ones only repeat them."""
    other = {
        (entry["platformID"], entry["encodingID"], entry["nameID"]) for entry in table
    } - {(WINDOWS, WINDOWS_UNICODE_BMP, entry["nameID"]) for entry in table}

    assert other == set()


@TABLES
def test_records_are_sorted_by_language_then_name_id(table):
    keys = [(entry["languageID"], entry["nameID"]) for entry in table]

    assert keys == sorted(keys)
    assert len(keys) == len(set(keys))


@TABLES
def test_the_family_and_full_name_are_given_in_each_language(table):
    names = {
        (entry["languageID"], entry["nameID"]): entry["nameString"] for entry in table
    }

    for language in (ENGLISH, SIMPLIFIED_CHINESE, TRADITIONAL_CHINESE, JAPANESE):
        assert names[language, NameID.FAMILY] == names[language, NameID.FULL_NAME]


@TABLES
def test_the_postscript_name_is_the_family_without_spaces_and_the_weight(table):
    names = {
        entry["nameID"]: entry["nameString"]
        for entry in table
        if entry["languageID"] == ENGLISH
    }

    family = names[NameID.FAMILY].replace(" ", "")
    assert names[NameID.POSTSCRIPT_NAME] == f"{family}-{names[NameID.SUBFAMILY]}"
    assert names[NameID.UNIQUE_ID].endswith(";" + names[NameID.POSTSCRIPT_NAME])


@TABLES
def test_the_copyright_keeps_the_project_name_in_hanzi(table):
    copyrights = [entry["nameString"] for entry in table if entry["nameID"] == 0]

    assert copyrights
    assert all("萌神" in text for text in copyrights)


def _upstream_notices(font: Path) -> list[str]:
    """The copyright notices the license of a bundled font carries."""
    fonts = ProjectPaths().fonts_dir
    listed = tomllib.loads((fonts / "sources.toml").read_text(encoding="utf-8"))
    entry = next(e for e in listed["font"] if fonts / e["path"] == font)
    license_file = fonts / str(entry["license_file"])
    header = license_file.read_text(encoding="utf-8").split("\n\n")
    notices = [line.strip() for line in header[0].splitlines() if "Copyright" in line]
    return notices or [str(entry["copyright"])]


@pytest.mark.parametrize("style", STYLES.values(), ids=lambda style: style.name)
def test_the_copyright_keeps_the_notices_of_the_fonts_it_is_made_from(style):
    """The licenses ask that their copyright notices stay with every copy."""
    copyrights = {
        entry["nameString"] for entry in style.name_table if entry["nameID"] == 0
    }

    for font in (style.base_font, style.alphabet_font):
        for notice in _upstream_notices(font):
            assert all(notice in text for text in copyrights), notice


@TABLES
def test_the_license_is_recorded(table):
    recorded = {entry["nameID"] for entry in table}

    assert {NameID.LICENSE, NameID.LICENSE_URL} <= recorded
