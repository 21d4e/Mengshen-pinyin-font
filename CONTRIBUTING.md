# Contributing

Thank you for helping with the Mengshen pinyin fonts. This page says what a pull request needs before it can be merged. The [Build Guide](./docs/dev/BUILD.md) has the setup, the build and every command in detail.

A wrong reading needs no pull request: open an issue with the [bug report form](https://github.com/u21d4e/Mengshen-pinyin-font/issues/new/choose) and give the character or phrase, the reading the font shows and the reading you expect.

## Before you start

- For a new style, a new feature or a change to how readings are chosen, open an issue first. Whether the project wants it is decided there, before you spend time on the code.
- A fix for a bug, a document or a test can go straight to a pull request.

## Set up

```bash
git clone https://github.com/<you>/Mengshen-pinyin-font.git
cd Mengshen-pinyin-font
git submodule update --init res/pinyin-data
mise install && mise run setup
```

`mise run setup` installs the Python packages and the git hooks. The hooks lint, type-check and spell-check what you commit, and run the unit tests when you push. Do not skip them: CI runs the same checks.

## Make the change

- **Write the failing test first** for a change to `res/phonics/unicode_mapping_table/overwrite.txt`, `res/phonics/duo_yin_zi/phrases.txt` or `src/`. Run it, see it fail, then make the change. Documents, CI settings and prototypes need no test.
- **Do not edit generated files.** `outputs/*` and `docs/DUOYINZI_DICTIONARY.md` are generated. Change the source and regenerate, in this order:

  ```bash
  python -m mengshen.phonics.make_unicode_pinyin_map_table
  python -m mengshen.phonics.make_pattern_table
  python tools/make_duoyinzi_dictionary.py
  ```

- **Keep the pull request to one subject.** A fix and an unrelated cleanup are two pull requests.
- After `scripts/build-fonts.sh` or the integration tests, run `git status`. If `tmp/json` changed and you did not mean it to, restore it with `git checkout -- tmp/json`.

## Check it

```bash
PYTHONPATH=src python -m pytest tests/unit -q    # the unit tests
scripts/check-lint.sh                            # Ruff
scripts/check-types.sh                           # ty
```

A change that can alter the fonts (readings, phrases, `src/mengshen/`, a base font) is also checked on the built fonts:

```bash
scripts/build-fonts.sh          # all styles; add a style name to build one
scripts/check-built-fonts.sh    # every reading shows, the GSUB parses, yomilint passes
```

**Look at the result.** The checks cannot see everything: a font whose pinyin letters were badly spaced once passed them all. Draw the characters you changed and put the image in the pull request. With Chrome installed, `python tools/make_intro_images.py` draws the README images from the built fonts.

## Open the pull request

- **Title**: `type(scope): subject` in English, for example `fix(sans): take the pinyin letters from a fixed-width font`. Pull requests are squash-merged, so the title becomes the commit on master and one line of the changelog. CI rejects a title in another form.

  | Type | Use it for | In the changelog |
  | --- | --- | --- |
  | `feat` | A new feature or style | Yes (raises the minor version) |
  | `data` | Readings and phrases | Yes |
  | `fix` | A bug fix, with its test | Yes |
  | `perf` | A faster build | Yes |
  | `docs`, `test`, `refactor`, `ci`, `chore` | What a user of the fonts does not see | No |

- **Description**: why the change is needed, what changed, and what you checked and how. Say what you did not check.
- **CI**: on your first pull request a maintainer has to approve the workflow run before CI starts, and again after each push until one of your pull requests is merged. If the checks stay at "waiting for approval", leave a comment.
- A maintainer merges. Merging a pull request does not release it: releases go out with the next release pull request.

## Adding a font file

A pull request that adds or replaces a font under `res/fonts/` is reviewed file by file, because CI cannot tell where a binary came from. Add an entry to [`res/fonts/sources.toml`](./res/fonts/sources.toml), and give the details in a `README.md` next to the font (see [`res/fonts/sans/README.md`](./res/fonts/sans/README.md)). A test fails for a font file that the list does not describe. Record all of this:

- The upstream project, the release and the URL of the file you downloaded.
- The SHA-256 of the downloaded file.
- The license, and the copyright notice exactly as the font's name table gives it.
- Every step that turned the download into the committed file (making a subset, removing glyphs, decomposing), as commands someone else can run to get the same file.

The license must allow modification and redistribution (the fonts so far are under the SIL Open Font License or an equivalent).

## Adding a style

A style is a base font for the characters and a font for the pinyin letters.

- **The pinyin letters must come from a fixed-width font, drawn with their own contours.** The build places every letter at one width and copies each letter without its components. The build stops when a font breaks either rule. When the base font's own Latin is proportional, take the letters from a fixed-width font of the same family.
- Define the style in `src/mengshen/config/styles.py` and its name table in `src/mengshen/config/font_name_tables.py`.
- Run `PYTHONPATH=src python -m pytest tests/unit/config -q`. `test_style_lists.py` fails for each place that lists the styles by hand (scripts, workflows, the bug report form, the skills) until it names the new one.
- Add the built font's yomilint baseline (`tools/yomilint/README.md`), a preview image and the README lines.
- Tell the maintainer that the new `Build Font (<style>)` check has to be made a required check.

## Language

Write issues, pull request descriptions and comments in any language you like. Only commit subjects and pull request titles are in English, because they become the changelog.
