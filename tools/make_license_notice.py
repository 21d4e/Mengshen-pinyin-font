#!/usr/bin/env python
"""Write the license notice a release carries next to its fonts.

    python tools/make_license_notice.py --out outputs/Mengshen-LICENSES.txt

The notice is the project's LICENSE, then each bundled font
(res/fonts/sources.toml) with its copyright notice, then each license text
(res/fonts/licenses) once. The built fonts are made from those fonts, and
their licenses ask that the notices travel with them.
"""

import argparse
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "res" / "fonts"
RULE = "=" * 76


def sources() -> list[dict[str, str]]:
    listed = tomllib.loads((FONTS / "sources.toml").read_text(encoding="utf-8"))
    return list(listed["font"])


def notice() -> str:
    parts = [(ROOT / "LICENSE").read_text(encoding="utf-8").rstrip("\n")]
    parts += [RULE, "The Mengshen fonts are made from these fonts."]
    for entry in sources():
        parts.append(
            "\n".join(
                [
                    f"{entry['family']} ({entry['version']})",
                    f"  {entry['copyright']}",
                    f"  {entry['upstream']}",
                    f"  License: {entry['license']}",
                    f"  Text: {Path(entry['license_file']).name}, below",
                ]
            )
        )
    for name in dict.fromkeys(entry["license_file"] for entry in sources()):
        text = (FONTS / name).read_text(encoding="utf-8").replace("\r\n", "\n")
        parts += [RULE, Path(name).name, text.strip()]
    return "\n\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.write_text(notice(), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
