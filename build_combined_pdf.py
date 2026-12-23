import argparse, csv, subprocess, sys
from pypdf import PdfReader, PdfWriter

# 全5枚を1つのPDFにまとめる。各pageスクリプトの実行後にこれを実行すると、
# 1回の印刷操作でA4・5枚（両面設定はプリンタ側で）が印刷できる。
#   python3 build_combined_pdf.py            … 配布用。review_status=確認待ち の行が残っていると中止する
#   python3 build_combined_pdf.py --preview  … 確認用。全ページに「確認用」の透かしを入れて出す（配布しない）
PAGE_PDFS = [
    "atomic_card_table_v13_page1.pdf",
    "atomic_card_table_v13_page2.pdf",
    "atomic_card_table_v13_page3.pdf",
    "atomic_card_table_v13_page4.pdf",
    "atomic_card_table_v13_page5.pdf",
]

ap = argparse.ArgumentParser()
ap.add_argument("--preview", action="store_true", help="確認用（透かし入り）PDFを出す。確認待ちの行があっても止めない")
args = ap.parse_args()

# 配布用PDFは、どのコミットから作ったか分かるようファイル名にコミット番号を入れる（未コミットの変更があれば -dirty）
_sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "nogit"
_dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True).stdout.strip()
_tag = f"{_sha}{'-dirty' if _dirty else ''}"
OUTPUT_PDF = f"atomic_card_table_v13_全5枚_{'確認用_' if args.preview else ''}{_tag}.pdf"

# 薬剤師の確認前（review_status=確認待ち）の行が残っている間は、配布用PDFを作らない
with open("package_verification.csv", encoding="utf-8-sig", newline="") as _f:
    _pending = list(dict.fromkeys(r["product"] for r in csv.DictReader(_f) if r.get("review_status", "").strip() == "確認待ち"))
if _pending and not args.preview:
    sys.exit("配布用PDFの生成を中止: review_status=確認待ち の行が残っています → " + "、".join(_pending)
             + "\n（薬剤師の確認後、package_verification.csv の review_status を「確認済み」にして再実行。"
               "目で確かめるだけなら --preview で透かし入りの確認用PDFを出せます）")


def make_watermark_pdf(path):
    """A4全面に斜めの薄い「確認用」を描いた1ページPDFを作る（matplotlib）。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import japanize_matplotlib  # noqa: F401
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    fig.patch.set_alpha(0)
    fig.text(0.5, 0.5, "確認用", fontsize=150, color="#d32f2f", alpha=0.18, ha="center", va="center",
             rotation=45, fontweight="bold")
    fig.text(0.5, 0.97, "確認用（配布しない）" + (f"／確認待ち: {'、'.join(_pending)}" if _pending else ""),
             fontsize=7, color="#d32f2f", ha="center", va="top")
    fig.savefig(path, transparent=True)
    plt.close(fig)


writer = PdfWriter()
if args.preview:
    import tempfile, os
    wm_path = os.path.join(tempfile.mkdtemp(), "watermark.pdf")
    make_watermark_pdf(wm_path)
    for path in PAGE_PDFS:
        page = PdfReader(path).pages[0]
        page.merge_page(PdfReader(wm_path).pages[0])
        writer.add_page(page)
else:
    for path in PAGE_PDFS:
        writer.append(path)
with open(OUTPUT_PDF, "wb") as f:
    writer.write(f)

print(f"結合完了: {OUTPUT_PDF}（{len(PAGE_PDFS)}ページ）{'  ※確認用・配布不可' if args.preview else ''}")
