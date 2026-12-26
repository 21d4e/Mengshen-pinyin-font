"""Configuration management module."""

from . import font_name_tables
from .build_inputs import BuildInputs
from .font_config import (
    FontConstants,
    FontMetadata,
    FontType,
    HanziCanvas,
    PinyinCanvas,
    PinyinPosition,
)
from .font_name_tables import (
    FONT_REVISION,
    HANDWRITTEN,
    SANS,
    SANS_BELOW,
    SERIF,
    VERSION,
    FontNameEntry,
    NameID,
)
from .paths import ProjectPaths
from .styles import STYLE_NAMES, Style, style_below, style_named, style_of

__all__ = [
    "FONT_REVISION",
    "HANDWRITTEN",
    "SANS",
    "SANS_BELOW",
    "SERIF",
    "STYLE_NAMES",
    "VERSION",
    "BuildInputs",
    "FontConstants",
    "FontMetadata",
    "FontNameEntry",
    "FontType",
    "HanziCanvas",
    "NameID",
    "PinyinCanvas",
    "PinyinPosition",
    "ProjectPaths",
    "Style",
    "font_name_tables",
    "style_below",
    "style_named",
    "style_of",
]
