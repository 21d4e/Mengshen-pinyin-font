#!/usr/bin/env python
"""List every character whose reading differs between two built fonts, in sentences.

sim_regress.py and phrase_check.py look at words that a word list or phrases.txt
holds. A reader also meets a character in sayings no list has (长不大, 长着), and
a new default reading can break those. This shapes each sentence with both fonts
and prints the changed readings with the characters around them, the most
frequent first. It gives no verdict: read the list and judge each context.

    python .claude/skills/reading-triage/scripts/sentence_diff.py \\
        --base "$RUN/build/base/serif.ttf" --head "$RUN/build/head/serif.ttf" \\
        --sentences <scratchpad>/cmn_sentences.tsv [--chars 长脏]

The sentence file has one sentence per line. In a tab-separated line the last
column is the sentence, as in the export of Tatoeba:
https://downloads.tatoeba.org/exports/per_language/cmn/cmn_sentences.tsv.bz2
"""

import argparse
import collections
from pathlib import Path

from phrase_check import Shaper


def main() -> None:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    p.add_argument("--base", required=True, type=Path, help="font before the change")
    p.add_argument("--head", required=True, type=Path, help="font after the change")
    p.add_argument("--sentences", required=True, type=Path)
    p.add_argument("--chars", help="only sentences with one of these characters")
    p.add_argument("--around", type=int, default=3, help="context on each side")
    p.add_argument("--limit", type=int, default=400, help="contexts per change")
    args = p.parse_args()

    base, head = Shaper(args.base, {}), Shaper(args.head, {})
    wanted = set(args.chars or "")
    found: dict[tuple[str, str, str], collections.Counter[str]] = {}
    checked = skipped = 0
    for line in args.sentences.read_text(encoding="utf-8").splitlines():
        text = line.rsplit("\t", 1)[-1].strip()
        if not text or (wanted and not wanted & set(text)):
            continue
        old, new = base.shape(text), head.shape(text)
        if not len(text) == len(old) == len(new):
            skipped += 1  # a ligature or a mark: glyphs and characters do not line up
            continue
        checked += 1
        for i, (char, before, after) in enumerate(zip(text, old, new)):
            if before == after or (wanted and char not in wanted):
                continue
            context = (
                f"{text[max(0, i - args.around) : i]}[{char}]"
                f"{text[i + 1 : i + 1 + args.around]}"
            )
            key = (char, before or "-", after or "-")
            found.setdefault(key, collections.Counter())[context] += 1

    print(f"{checked} sentences compared, {skipped} skipped")
    for (char, before, after), contexts in sorted(
        found.items(), key=lambda item: -item[1].total()
    ):
        print(f"\n{char} {before} -> {after}: {contexts.total()}")
        shown = [f"{c}×{n}" if n > 1 else c for c, n in contexts.most_common()]
        print("  " + " ".join(shown[: args.limit]))


if __name__ == "__main__":
    main()
