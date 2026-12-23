# 印刷用HTML（A4・全5枚をHTML化する試作）

- **配布物はCodespacesで出したPDF。このHTML/PDFは確認用。**
- 配布用の結合PDFは `python3 build_combined_pdf.py` で作り、ファイル名にコミット番号が入る（`..._全5枚_<コミット>.pdf`、未コミット変更があれば `-dirty`）。
- 現在は **5枚目のみ**。1〜4枚目は従来どおり `vpc_v13_page*.py`（matplotlib）。
- 出力先 `print_html/out/` は `.gitignore` 済み。Pagesは `main` のリポジトリ全体を公開するため、**コミットしたファイルはすべて公開される**。HTML/PDFをコミットしない運用で「Pagesに出ない」を担保している（ここにあるのは生成ソースのみ）。

## 使い方
```
python3 -I print_html/build_page5.py                 # → print_html/out/page5.html
node print_html/render_pdf.mjs print_html/out/page5.html   # → out/page5.pdf（検査に失敗すると PDF を出さず exit 1）
```
要 `playwright`（導入済み Chromium）。日本語フォントは IPAexGothic → IPAGothic の順に使う（PDFに埋め込み）。

## 印刷の仕組み（print.css / render_pdf.mjs）
1. **6pt下限**: 注記は `max(6pt, 7.5pt)`。さらに `render_pdf.mjs` が、テキストを持つ全要素の実測 font-size を pt 換算して 6pt 未満があれば失敗にする。
2. **PDF出力を固定**: headless Chromium・`@page A4 / margin 0`・倍率100%（CSSの1pt＝紙の1pt）・背景色印刷あり。
3. **溢れチェック必須**: `.page` は `overflow: visible`（黙って切らない）。内容が A4 の枠（高さ・幅・余白）を超えたら失敗にして PDF を出さない。
