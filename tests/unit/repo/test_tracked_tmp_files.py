"""Git tracks nothing a build writes.

`tmp/json` holds the dump of each base font (tens of thousands of glyph
files) and the pinyin letters, and `outputs` holds the built fonts.
`git add -A` once committed a dump and an old font whose names
`.gitignore` did not list; CI and a release then upload every
`outputs/*.ttf`, so a tracked font would ship with the ones just built.
"""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]

# The reading tables the generation scripts write, which the build reads
GENERATED_TABLES = [
    "outputs/duoyinzi_multi.json",
    "outputs/duoyinzi_overlap.json",
    "outputs/duoyinzi_single.txt",
    "outputs/merged-mapping-table.txt",
]
# The example docs/spec/FONT_SPEC.md links
TMP_EXAMPLES = ["tmp/json/Sawarabi_GSUB.json"]


def _tracked(directory: str) -> list[str]:
    if not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    listed = subprocess.run(
        ["git", "ls-files", directory],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return sorted(listed.stdout.splitlines())


def test_outputs_tracks_only_the_reading_tables():
    assert _tracked("outputs") == GENERATED_TABLES


def test_tmp_tracks_only_the_example_the_spec_links():
    assert _tracked("tmp") == TMP_EXAMPLES
