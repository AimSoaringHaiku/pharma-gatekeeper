import subprocess
from pypdf import PdfWriter

# 全5枚を1つのPDFにまとめる。各pageスクリプトの実行後にこれを実行すると、
# 1回の印刷操作でA4・5枚（両面設定はプリンタ側で）が印刷できる。
PAGE_PDFS = [
    "atomic_card_table_v13_page1.pdf",
    "atomic_card_table_v13_page2.pdf",
    "atomic_card_table_v13_page3.pdf",
    "atomic_card_table_v13_page4.pdf",
    "atomic_card_table_v13_page5.pdf",
]
# 配布用PDFは、どのコミットから作ったか分かるようファイル名にコミット番号を入れる（未コミットの変更があれば -dirty）
_sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "nogit"
_dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True).stdout.strip()
OUTPUT_PDF = f"atomic_card_table_v13_全5枚_{_sha}{'-dirty' if _dirty else ''}.pdf"

# 薬剤師の確認前（review_status=確認待ち）の行が残っている間は、配布用PDFを作らない
import csv, sys
with open("package_verification.csv", encoding="utf-8-sig", newline="") as _f:
    _pending = [r["product"] for r in csv.DictReader(_f) if r.get("review_status", "").strip() == "確認待ち"]
if _pending:
    sys.exit("配布用PDFの生成を中止: review_status=確認待ち の行が残っています → " + "、".join(dict.fromkeys(_pending))
             + "\n（薬剤師の確認後、package_verification.csv の review_status を「確認済み」にして再実行）")

writer = PdfWriter()
for path in PAGE_PDFS:
    writer.append(path)
with open(OUTPUT_PDF, "wb") as f:
    writer.write(f)

print(f"結合完了: {OUTPUT_PDF}（{len(PAGE_PDFS)}ページ）")
