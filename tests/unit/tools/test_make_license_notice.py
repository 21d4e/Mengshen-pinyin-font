"""The license notice a release carries next to its fonts."""

import importlib.util
from pathlib import Path

from mengshen.config import ProjectPaths

ROOT = ProjectPaths().project_root
spec = importlib.util.spec_from_file_location(
    "make_license_notice", ROOT / "tools" / "make_license_notice.py"
)
assert spec is not None
assert spec.loader is not None
make_license_notice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_license_notice)


def test_the_notice_opens_with_the_license_of_the_project():
    notice = make_license_notice.notice()
    project = (ROOT / "LICENSE").read_text(encoding="utf-8")

    assert notice.startswith(project)


def test_the_notice_names_every_bundled_font_with_its_copyright_and_license():
    notice = make_license_notice.notice()

    for entry in make_license_notice.sources():
        assert entry["family"] in notice
        assert entry["copyright"] in notice
        text = (ROOT / "res" / "fonts" / entry["license_file"]).read_text(
            encoding="utf-8"
        )
        assert text.replace("\r\n", "\n").strip() in notice


def test_a_license_text_two_fonts_share_appears_once():
    notice = make_license_notice.notice()
    sarasa = (ROOT / "res/fonts/licenses/Sarasa-LICENSE.txt").read_text(
        encoding="utf-8"
    )

    assert notice.count(sarasa.strip()) == 1


def test_the_command_writes_the_notice(tmp_path: Path):
    out = tmp_path / "notice.txt"

    assert make_license_notice.main(["--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == make_license_notice.notice()
