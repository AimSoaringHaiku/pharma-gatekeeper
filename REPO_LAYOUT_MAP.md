# リポジトリの配置カプセルマップ（REPO_LAYOUT_MAP）

「今ある成果物の配置は、このままでいいのか」を検討するための棚卸しです。
ファイル単位の中身ではなく、**どのファイル群がひとかたまり（カプセル）として動いているか**を先に可視化し、再配置（ディレクトリ分割）を検討する材料にします。
まだ実際のファイル移動は行っていません（移動は副作用が大きいため、後述）。

## カプセル一覧

### 1. 現行パイプライン本体（生きている・直接使用）
`vpc_v13_page1.py`〜`page5.py` ／ `print_style.py` ／ `package_verification.csv` ／ `build_combined_pdf.py` ／ `atomic_card_table_v13_page*.png/.pdf` ／ `atomic_card_table_v13_全5枚.pdf` ／ `ref_poster_kounyusha.png` ／ `ref_poster_oshirase.png` ／ `ref_flowchart.png` ／ `QR_667832.png` ／ `QR_form.png`

A4早見表そのもの。このリポジトリの主目的。

### 2. 配布・説明ページ（直近セッションで追加）
`downloads.html` ／ `overview.html` ／ `easy_summary.html` ／ `PROJECT_OVERVIEW.md` ／ `SOURCES.md` ／ `sources_detail/`

GitHub Pagesで公開する、1の成果物を見つけてもらう・説明するための層。

### 3. 運用ドキュメント
`README.md` ／ `CLAUDE.md` ／ `WISHLIST.md`

### 4. Web版参考データベース（index.html本体）
`index.html` ／ `build_final.py`（生成元） ／ `build.py`（旧版） ／ `data_updated.csv`（入力） ／ `template.html`（テンプレート）

CLAUDE.mdが言う「独立した成分・製品データベース」。1とは別系統。

### 5. 「辞書」サブシステム（4とは別物、index.htmlから1リンクのみ）→ `dictionary/`へ移動済み（2026-12-08）
`dictionary_builder_v2.py` ／ `json_to_html.py` ／ `json_to_tree_html.py` ／ `analyze.py` ／ `analyze2.py` ／ `tree_viewer.html` ／ `viewer.html` ／ `pharma_dictionary_compiled.html` ／ `pharma_dictionary_compiled.md` ／ `structured_knowledge_db.json` ／ `toc_tree.json` ／ `ai_content_router.py` ／ `ai_routed_dictionary.md`

index.htmlから`pharma_dictionary_compiled.html`へのリンクが1本あるだけで、4とは疎結合。独自に育った別プロジェクトだったため`dictionary/`へ移動。移動に伴い、`index.html`と`template.html`（再生成時のテンプレート）のリンク先を`dictionary/pharma_dictionary_compiled.html`に修正。また`ai_content_router.py`・`dictionary_builder_v2.py`が参照していた`raw_memo.txt`・`濫用防止.txt`（カプセル8でmemos/へ移動済み）へのパスを`../memos/...`に修正。

`test_2.html`・`test_7.html`は辞書サブシステムではなく、どこからも参照されない単独の判定チェッカー試作版（v5.0/v6.4）だったため、カプセル7（過去バージョン）とみなし`legacy/`へ移動。

### 6. オフライン生成・検証スクリプト群（CSVパイプラインの裏方）
`extract_package_data_v2.py` ／ `extract_package_data_with_confusing.py` ／ `confusing_medicines_reference.csv` ／ `normalize_package_product_names.py` ／ `validate_package_judgment.py` ／ `validate_package_judgment_v2.py` ／ `validation_pkg_chart.py` ／ `validation_pkg_chart_v4.py` ／ `validation_pkg_chart_v5.py` ／ `validation_tetris_pkg_chart.py` ／ `audit_package_capacity.py` ／ `audit_report.txt` ／ `sync_package_judgment_to_excel.py` ／ `package_judgment_validation_report.csv` ／ `package_judgment_validation_report_v2.csv` ／ `otc_master_updates_abuse_prevention*.csv/.xlsx` ／ `merge_url.py` ／ `clean_data.py` ／ `convert.py` ／ `pkg_chart.py` ／ `fetch_halflife.py` ／ `fetch_kegg_links.py` ／ `list_files.py` ／ `data.csv` ／ `Dify連携.csv` ／ `0724_14 - URL付きﾘｽﾄ.csv` ／ `grouped_package_chart_filtered.png`

### 7. 過去バージョンの成果物（v4〜v12、完全に置き換え済み）→ `legacy/`へ移動済み（2026-12-08）
`atomic_card_table_v4〜v12*.png/.pdf` ／ `atomic_pipeline.py` ／ `atomic_pipeline_v2.py` ／ `vpc_v6.py`〜`vpc_v12_front.py`／`vpc_v12_back.py` ／ `cheat_sheet_page2.py`／`_v2.py`／`_v3.py` ／ `scratch_poster*_test*.py/.png` ／ `tetris_card_table.png` ／ `validation_pkg_chart.py`／`_v4.py`／`_v5.py` ／ `validation_tetris_pkg_chart.py`

今の1は参照していない。`grep`で他のどのファイルからも参照されていないことを確認した上で`legacy/`ディレクトリへ移動（git mvで履歴は保持）。validation系3本も、現行の`package_verification.csv`ではなく旧バージョンのPNGを検証する内容だったため同時に移動。

### 8. 個人メモ・ワーキングノート → `memos/`へ移動済み（2026-12-08）
`raw_memo.txt` ／ `flow.txt` ／ `手順ﾒﾓ.txt` ／ `濫用防止.txt`（ルート直下と`my_memos/`に同一内容の重複があったため統合）

### 9. 補助ツール
`gas_scripts/generateMatrixJSON.js` ／ `tools/get_form_entries.js` ／ `docs/_index.html` ／ `docs/test.html`

### 10. 環境ファイル（誤コミット・是正済み）
`node_modules/` ／ `package-lock.json` ／ `package.json`

## 今回見つけた具体的な問題（対応済み）

1. **`node_modules/`（Playwright一式・176ファイル・約19MB）が丸ごとgit管理下にあり、GitHub Pagesのワークフロー（`path: '.'`＝リポジトリ全体をアップロード）により公開サイトとして配信されていた。** → `git rm --cached`で追跡解除し、`.gitignore`に`node_modules/`・`package-lock.json`を追加。
2. **`package.json`の`description`に、現在は存在しない`master_list.md`への言及が残っていた。** これが以前のWISHLIST項目「README.mdが古い」の実体だった可能性が高い（README.md自体は既に別件で修正済みで、該当箇所はpackage.json側だった）。→ 内容を現状に合わせて書き換え。

## 再配置（ディレクトリ分割）の進捗

カプセルごとに「他から参照されているか」を`grep`で確認し、**参照ゼロと確認できたものだけ**を先に移動する方針で進めている。

- ✅ **カプセル7（過去バージョンv4〜v12）→ `legacy/`**：実施済み（2026-12-08）。移動前に全ファイルを`grep`し、お互い以外から参照されていないことを確認。
- ✅ **カプセル8（個人メモ）→ `memos/`**：実施済み（2026-12-08）。テキストファイルでコードから参照されないため無リスク。
- ✅ **カプセル5（辞書サブシステム）→ `dictionary/`**：実施済み（2026-12-08）。`index.html`・`template.html`のリンク先と、`ai_content_router.py`・`dictionary_builder_v2.py`が参照する`memos/`配下へのパスを修正。`test_2.html`・`test_7.html`は無関係の単独試作版と判明したため`legacy/`へ。
- ⏸ **カプセル1・2・4・6（残り）**：まだ未実施。理由は以下。

```
pages/        … カプセル1（vpc_v13_page*.py等）：package_verification.csv等への
                bare相対パス参照が多数あり、移動には各スクリプトの書き換えが必要
web/          … カプセル2・4（downloads.html, overview.html, index.html等）：
                GitHub Pagesの公開URL（.../downloads.html等）が変わってしまう
data/         … カプセル6（CSV生成・検証スクリプト群）：package_verification.csvを
                bareパスで読み書きしており、移動には書き換えが必要
```

カプセル1・2・4・6は実行すると、GitHub Pagesの公開URLが変わる・各スクリプトの相対パス参照が壊れる、という実害があるため、スクリプト側の書き換え＋動作確認とセットでない限り見送る。
