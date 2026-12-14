---
name: font-glyph-view
description: Mengshen 拼音フォントのグリフを PNG にして目視確認するスキル。フォントと漢字を指定すると、既定の読みと IVS で選べる全ての読み（cmap format 14）を一覧画像にする。任意の文字列の描画も可。「グリフを表示して」「拼音が出ているか画像で見せて」「IVS の読みを一覧で見たい」と言われたら使う。$ARGUMENTS にフォントパスや文字を渡せる。
---

# font-glyph-view

ビルドしたフォント（または任意の .ttf/.otf）を HarfBuzz で整形し、選ばれたグリフを FreeType で描いて、PNG で確認する。IVS で選んだ読みも、語句の中で替わる読み（`rclt`）も、アプリが表示するとおりに出る。

## 手順

1. 対象を決める（$ARGUMENTS に無ければ既定を使う）
   - フォント: 既定は `outputs/Mengshen-Serif.ttf`、`outputs/Mengshen-Handwritten.ttf`、`outputs/Mengshen-Sans.ttf`（存在するもの）。作業ツリーで作業中ならその作業ツリーの `outputs/`。
   - 文字: `--chars` に漢字を並べる（1 文字 = 1 行。既定の読み + 全 IVS の読み。各マスの下に、セレクタと、選ばれたグリフの名前が出る）。
   - 文字列: `--text` で任意の文字列を 1 行描画する。整形するので、語句の読み（`银行` の háng など）が出る。
2. 実行する。出力はスクラッチパッド（無ければ `.claude/tmp/`）に置く。

```bash
uv run --with pillow --with fonttools --with freetype-py --with "uharfbuzz>=0.56.3" \
  python .claude/skills/font-glyph-view/render_glyphs.py \
  outputs/Mengshen-Serif.ttf outputs/Mengshen-Handwritten.ttf outputs/Mengshen-Sans.ttf \
  --chars 欸誒呣嗯 --text "背着手行不行银行" --out <scratchpad>/glyph_sheet.png
```

1. 生成した PNG を Read で確認し、ユーザーには SendUserFile（display: render）で送る。
2. 所見を報告する: 拼音の欠け・はみ出し・重なり、IVS の番号と読みの対応（ラベルはセレクタのコードポイント。萌神は U+E01E0 が拼音なし (ss00)、U+E01E0+n が n 番目の読み）。

## 注意

- CI の Build Font ジョブも、このスクリプトで書体ごとの画像（成果物 `glyphs-<書体>`）を作る。引数を変えるときは `.github/workflows/ci-pipeline.yml` の呼び出しも確かめる。
- 整形は HarfBuzz（uharfbuzz 0.56.3 以上。それより古い版は、グリフが 32,768 を超えるフォントで別のグリフを選ぶ）、描画は FreeType。CoreText / DirectWrite / Android の表示とは一致しない場合がある（最終確認は実機）。
- IVS の一覧はフォントの cmap format 14 から取る。読みは画像の拼音で読める。表と照らすなら `outputs/merged-mapping-table.txt` の該当行と突き合わせる。
- `python` は bare で OK（uv 管理）。`uv run --with` は一時環境なのでプロジェクトの venv を汚さない。
