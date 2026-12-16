#!/usr/bin/env python
"""Look words up in the dictionaries built into macOS (Dictionary.app).

Prints one tab-separated line per record: word, dictionary, headword, text.
The default dictionaries are the three used to check readings in
u21d4e/Mengshen-pinyin-font#81: 现代汉语规范词典, 牛津英汉汉英词典 and
超級クラウン中日辞典. They must be turned on in Dictionary.app's settings.

Run from the repo root (stdlib only, macOS only):

    python .claude/skills/reading-triage/scripts/dict_lookup.py 框 难得
    python .claude/skills/reading-triage/scripts/dict_lookup.py --dict 牛津 < words.txt
    python .claude/skills/reading-triage/scripts/dict_lookup.py --list

Choosing a dictionary needs the undocumented DCS* functions of Dictionary
Services; the public DCSCopyTextDefinition searches only the default set.
They may change in a later macOS. Do not commit what the dictionaries print:
the text belongs to their publishers.
"""

# cspell:words DCS

import argparse
import ctypes
import sys
from collections.abc import Iterable, Iterator

UTF8 = 0x08000100  # kCFStringEncodingUTF8
PLAIN_TEXT = 3  # record data version that DCSRecordCopyData returns as text

# Short name -> the names the dictionary has in Chinese, Japanese or English UIs.
DEFAULT_DICTS = {
    "規範": ("现代汉语规范词典", "Standard Dictionary of Contemporary Chinese"),
    "牛津": (
        "牛津英汉汉英词典",
        "Oxford Chinese Dictionary",
        "Simplified Chinese - English",
    ),
    "クラウン": ("超級クラウン中日辞典", "Simplified Chinese - Japanese"),
}

_VP = ctypes.c_void_p


def _load() -> tuple[ctypes.CDLL, ctypes.CDLL]:
    cf = ctypes.CDLL(
        "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
    )
    cs = ctypes.CDLL("/System/Library/Frameworks/CoreServices.framework/CoreServices")
    sigs = [
        (cf.CFStringCreateWithCString, [_VP, ctypes.c_char_p, ctypes.c_uint32], _VP),
        (cf.CFStringGetLength, [_VP], ctypes.c_long),
        (
            cf.CFStringGetMaximumSizeForEncoding,
            [ctypes.c_long, ctypes.c_uint32],
            ctypes.c_long,
        ),
        (
            cf.CFStringGetCString,
            [_VP, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32],
            ctypes.c_bool,
        ),
        (cf.CFSetGetCount, [_VP], ctypes.c_long),
        (cf.CFSetGetValues, [_VP, ctypes.POINTER(_VP)], None),
        (cf.CFArrayGetCount, [_VP], ctypes.c_long),
        (cf.CFArrayGetValueAtIndex, [_VP, ctypes.c_long], _VP),
        (cf.CFRelease, [_VP], None),
        (cs.DCSCopyAvailableDictionaries, [], _VP),
        (cs.DCSDictionaryGetName, [_VP], _VP),
        (cs.DCSCopyRecordsForSearchString, [_VP, _VP, _VP, _VP], _VP),
        (cs.DCSRecordGetHeadword, [_VP], _VP),
        (cs.DCSRecordCopyData, [_VP, ctypes.c_long], _VP),
    ]
    for fn, args, res in sigs:
        fn.argtypes, fn.restype = args, res
    return cf, cs


class Dictionaries:
    def __init__(self) -> None:
        self.cf, self.cs = _load()
        found = self.cs.DCSCopyAvailableDictionaries()
        count = self.cf.CFSetGetCount(found)
        refs = (_VP * count)()
        self.cf.CFSetGetValues(found, refs)
        # The set owns the dictionaries; keep it alive for the whole run.
        self._set = found
        self.by_name = {self._str(self.cs.DCSDictionaryGetName(d)): d for d in refs}

    def _str(self, ref: int | None) -> str:
        if not ref:
            return ""
        size = (
            self.cf.CFStringGetMaximumSizeForEncoding(
                self.cf.CFStringGetLength(ref), UTF8
            )
            + 1
        )
        buf = ctypes.create_string_buffer(size)
        if not self.cf.CFStringGetCString(ref, buf, size, UTF8):
            return ""
        return buf.value.decode("utf-8")

    def lookup(self, dictionary: int, word: str) -> Iterator[tuple[str, str]]:
        query = self.cf.CFStringCreateWithCString(None, word.encode("utf-8"), UTF8)
        try:
            records = self.cs.DCSCopyRecordsForSearchString(
                dictionary, query, None, None
            )
        finally:
            self.cf.CFRelease(query)
        if not records:
            return
        try:
            for i in range(self.cf.CFArrayGetCount(records)):
                record = self.cf.CFArrayGetValueAtIndex(records, i)
                data = self.cs.DCSRecordCopyData(record, PLAIN_TEXT)
                text = self._str(data)
                if data:
                    self.cf.CFRelease(data)
                yield (
                    self._str(self.cs.DCSRecordGetHeadword(record)),
                    " ".join(text.split()),
                )
        finally:
            self.cf.CFRelease(records)


def resolve(available: Iterable[str], wanted: list[str]) -> list[tuple[str, str]]:
    """Map each wanted short or full name to (label, dictionary name)."""
    names = set(available)
    picked = []
    for want in wanted:
        candidates = DEFAULT_DICTS.get(want, (want,))
        # A name can carry the reverse dictionary after " / " (超級クラウン中日辞典 / クラウン日中辞典).
        name = next(
            (
                n
                for c in candidates
                for n in sorted(names)
                if n == c or n.startswith(c + " / ")
            ),
            None,
        )
        if name is None:
            sys.exit(
                f"dictionary not found: {want} (turn it on in Dictionary.app, or see --list)"
            )
        picked.append((want, name))
    return picked


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "words",
        nargs="*",
        help="words to look up; read from stdin, one per line, if none",
    )
    parser.add_argument(
        "--dict",
        action="append",
        help=f"short name ({', '.join(DEFAULT_DICTS)}) or full name; repeatable. Default: all three",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print the names of the available dictionaries",
    )
    args = parser.parse_args()

    if sys.platform != "darwin":
        sys.exit("dict_lookup.py needs macOS Dictionary Services")
    dicts = Dictionaries()
    if args.list:
        print("\n".join(sorted(dicts.by_name)))
        return
    picked = resolve(dicts.by_name, args.dict or list(DEFAULT_DICTS))
    words = args.words or (line.strip() for line in sys.stdin)
    for word in words:
        if not word:
            continue
        for label, name in picked:
            for headword, text in dicts.lookup(dicts.by_name[name], word):
                print(f"{word}\t{label}\t{headword}\t{text}")


if __name__ == "__main__":
    main()
