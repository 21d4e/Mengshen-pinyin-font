# sans のフォント

## ベースフォント

`SarasaGothicSC-Regular.ttf` は Sarasa Gothic SC Regular を、ほかの2書体の
ベースフォント（Source Han Serif CN と Xiaolai Mono SC）がカバーする
コードポイントの和集合にサブセット化したものです。

本家の Sarasa Gothic SC は 48,741 グリフを持ち、生成される拼音グリフを
加えると TrueType の上限 65,535 グリフを超えてしまうため、そのままでは
ベースフォントにできません（Xiaolai のベースフォントが
`XiaolaiMonoSC-without-Hangul` とハングルを除いた版であるのと同じ事情です）。
サブセット化により 35,210 グリフになり、ビルド後の総グリフ数は上限に
収まります。

あわせて `post` テーブルを format 3.0 から 2.0 に変換し、グリフ名を
持たせています。本家の Sarasa は format 3.0（グリフ名なし）ですが、
otfccbuild は format 2.0 でないと生成グリフの名前（`X.ss00` など）を
出力フォントに書き込まず、名前で照合する検査（aalt・yomilint）が
成立しません。ほかの2書体のベースフォントはいずれも format 2.0 です。

サブセット化は fontTools で行いました（レイアウト機能・グリフ名・
ヒンティングは保持）:

```python
from fontTools import subset

opts = subset.Options(
    layout_features="*",
    name_IDs="*",
    name_languages="*",
    glyph_names=True,
    notdef_glyph=True,
    notdef_outline=True,
    recommended_glyphs=True,
)
```

この加工は `tools/make_bundled_fonts.py` にまとめてあります。上流のフォントを渡すと、
同梱しているファイルとバイト単位で同じものができます（2 つとも確認済み。
`uv.lock` が固定する fontTools での結果です）:

```bash
python tools/make_bundled_fonts.py sans-base SarasaGothicSC-Regular.ttf
python tools/make_bundled_fonts.py sans-letters SarasaMonoSC-Regular.ttf
```

元のフォントは Sarasa Gothic のリリースから入手できます。
ライセンスは SIL Open Font License 1.1 です（Sarasa Gothic 自体の
著作権表記は `src/mengshen/config/font_name_tables.py` の `SANS` に
転記しています）。

## 拼音の字

`latin-alphabet-of-SarasaMonoSC-Regular.ttf` は、同じリリース（1.0.44）の
Sarasa Mono SC Regular から、拼音に使う字（a〜z、声調つきの母音と
ń ň ǹ ḿ、ê ế ề、ɑ）だけを取り出したものです。

拼音は、どの字も同じ幅だという前提で並べます。Sarasa Gothic SC の欧文は
字ごとに幅が違い、そのまま使うと i や l のあとが空き、m が隣の字に
重なります。Sarasa Mono SC の欧文はすべて幅 500 です。

取り出すときに、次の 2 つを行っています。

- 部品でできた字（í は i の縦棒と声調記号、など）を、1 つの輪郭にまとめる。
  ビルドは字を輪郭ごと写すので、部品を参照する字は部品が欠けます。
- `post` テーブルを format 2.0 にして、グリフ名を持たせる。

fontTools の `subset`（`layout_features=[]`、`hinting=False`、
`glyph_names=True`）で絞り、部品の字は `DecomposingRecordingPen` と
`TTGlyphPen` で描き直しました。元のアーカイブは
`SarasaMonoSC-TTF-1.0.44.7z`
（SHA-256 `202e7dc6edf6edc8b289be28784e2b92e4fcff6e77d3df5ffe780073d9abd2d7`）です。

字を替えたら、`python tools/make_bundled_pinyin_glyphs.py --style sans` で
`res/fonts/custom_pinyin_glyphs/sans.json` を作り直します。
