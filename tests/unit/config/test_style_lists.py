"""Every hand-written list of the styles names the styles of the style table.

`mengshen.config.styles.STYLES` is the one definition. Shell scripts,
workflows and the scripts of the skills cannot import it, so they repeat the
names; this fails, naming the place, when one of them falls behind.
"""

import re
from pathlib import Path
from typing import get_args

import pytest
import yaml

from mengshen.config import ProjectPaths
from mengshen.config.styles import STYLE_NAMES, STYLES

ROOT = ProjectPaths().project_root
OUTPUT_FILES = [style.output_file for style in STYLES.values()]
# Mengshen-Serif.ttf -> Serif
OUTPUT_WORDS = [Path(name).stem.removeprefix("Mengshen-") for name in OUTPUT_FILES]


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def found(pattern: str, path: str) -> str:
    """The one group `pattern` captures in the file at `path`."""
    match = re.search(pattern, text(path), re.MULTILINE)
    assert match, f"{path} no longer has a line like {pattern}"
    return str(match.group(1))


def words(listed: str) -> list[str]:
    return [str(word) for word in re.findall(r"[A-Za-z_]+", listed)]


@pytest.mark.parametrize(
    "path", ["scripts/build-fonts.sh", "scripts/check-built-fonts.sh"]
)
def test_a_script_builds_or_checks_every_style_by_default(path):
    assert words(found(r"\|\| styles=\((.*)\)$", path)) == list(STYLE_NAMES)
    assert found(r"^\s+([a-z|]+)\) styles\+=", path).split("|") == list(STYLE_NAMES)


def test_the_check_script_knows_the_font_of_every_style():
    arms = re.findall(
        r"^\s+(\w+)\)\s+name=([\w-]+);", text("scripts/check-built-fonts.sh"), re.M
    )
    assert arms == [
        (style.name, Path(style.output_file).stem) for style in STYLES.values()
    ]


def test_ci_builds_every_style():
    workflow = yaml.safe_load(text(".github/workflows/ci-pipeline.yml"))
    matrices = [
        job["strategy"]["matrix"]["font-style"]
        for job in workflow["jobs"].values()
        if "font-style" in job.get("strategy", {}).get("matrix", {})
    ]
    assert matrices == [list(STYLE_NAMES)]


def test_the_release_reads_the_version_of_every_font():
    listed = found(r"for style in \((.*)\)$", ".github/workflows/release.yml")
    assert words(listed) == OUTPUT_WORDS


def test_the_built_font_test_opens_every_font():
    listed = found(
        r"^FONT_FILES = \[(.*)\]$", "tests/integration/test_built_font_gsub.py"
    )
    assert re.findall(r'"([^"]+)"', listed) == OUTPUT_FILES


def test_font_studio_offers_every_style():
    from webapp.backend.schemas import BuiltinSelectRequest

    assert (
        get_args(BuiltinSelectRequest.model_fields["style"].annotation) == STYLE_NAMES
    )


def test_a_bug_report_can_name_every_style():
    template = yaml.safe_load(text(".github/ISSUE_TEMPLATE/bug_report.yml"))
    [dropdown] = [item for item in template["body"] if item.get("id") == "font-style"]
    assert dropdown["attributes"]["options"][: len(OUTPUT_WORDS)] == OUTPUT_WORDS


@pytest.mark.parametrize(
    "path",
    [
        ".claude/skills/phrase-interference/scripts/check.py",
        ".claude/skills/reading-triage/scripts/phrase_check.py",
    ],
)
def test_a_skill_checks_every_style_by_default(path):
    assert words(found(r"^STYLES = \((.*)\)$", path)) == list(STYLE_NAMES)


def test_the_verify_skill_reports_on_every_font():
    doctor = text(".claude/skills/verify/scripts/doctor.py")
    listed = re.findall(r'^\s+"(\w+)": \("\w+\.ttf", "([\w-]+\.ttf)"\),$', doctor, re.M)
    assert listed == [(style.name, style.output_file) for style in STYLES.values()]
