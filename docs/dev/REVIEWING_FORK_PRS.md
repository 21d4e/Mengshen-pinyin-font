# Reviewing a pull request from a fork

A pull request from a fork brings code that this repository's CI will run and files that nobody here made. This page is the order to look at it in. It was written after the first one, the pull request that added the sans style.

## 1. Read before approving the workflow run

CI does not start on a fork's pull request until a maintainer approves the run. The setting is "require approval for first-time contributors" (Settings, Actions, General): it asks for every push of someone who has no merged pull request yet, and never again once one is merged.

Approving runs the pull request's code on the CI runner. Workflows triggered by `pull_request` get a read-only token and no secrets, so the risk is what the code does on the runner, not what it can reach in the repository. Before approving, read the diff of:

- `.github/` (workflows, actions and the pins of the actions)
- `scripts/`, `hk.pkl`, `.mise.toml`
- `pyproject.toml` and `uv.lock` (new or changed dependencies)
- anything the build runs: `src/mengshen/`, `tools/`, `tests/conftest.py`

Approve again after each push, and read what the push changed first. A force-push replaces the commits you read.

## 2. Check the binaries by hand

CI cannot tell where a font came from. It only checks that each file under `res/fonts/` is the one `res/fonts/sources.toml` describes. For each file added:

- Compare its SHA-256, or that of the upstream file it was made from, with the upstream release.
- Read its name table (family, version, copyright, license) and compare with what the pull request says.
- Count its glyphs and compare its cmap with the fonts already in the repository. A subset that is larger than it needs to be takes glyph budget from readings.
- Confirm the license allows modification and redistribution, and that the copyright notice in `src/mengshen/config/font_name_tables.py` is the font's own.
- Rerun the processing steps the `README.md` next to the font gives, when they can be rerun, and compare the result.

## 3. Do not run the fork's code on your machine

Review the diff, and take the built fonts from CI. Each `Build Font (<style>)` job uploads its font as an artifact (`font-serif`, `font-handwritten`, `font-sans`) and a picture of it (`glyphs-serif` and so on: every reading of 着 and 行, and a line of text). Look at the pictures first: a font can pass every check and still look wrong.

```bash
gh run download <run-id> -n font-sans -D /tmp/pr-fonts
```

Draw the characters with the glyph view (`.claude/skills/font-glyph-view/render_glyphs.py`) and look at the image. `scripts/check-built-fonts.sh` passing is not enough: it once passed a font whose pinyin letters were badly spaced.

## 4. Look for what the pull request did not touch

A change that adds something of a kind (a style, a font, a check) usually has to appear in several places. The tests name most of them (`tests/unit/config/test_style_lists.py` for a style). Also check `.gitignore`, the three READMEs, `docs/spec/FONT_SPEC.md` and `CLAUDE.md`.

## 5. Changes by a maintainer

Ask before pushing to the contributor's branch. Small follow-ups are often simpler as a separate pull request after the merge, and that keeps the contributor's commit theirs.

## 6. Merge

- Squash-merge. The title becomes the commit and the changelog line, so fix the title first if it does not describe the change.
- A pull request that changes `.github/workflows/` cannot be merged with a `gh` token that lacks the `workflow` scope ("refusing to allow an OAuth App to create or update workflow"). Merge it in the browser.
- Merge font-changing pull requests one at a time, and wait for the release pull request to be updated before merging it.
- master requires `Build Fonts (all styles)`, which passes only when every `Build Font (<style>)` job passed, so a new style needs no change to the branch protection.

## 7. Afterwards

Thank the contributor on the pull request, and add them to the acknowledgments in the READMEs.
