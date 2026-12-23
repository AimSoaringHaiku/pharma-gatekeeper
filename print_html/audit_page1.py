"""1枚目：.py内の固定値 と package_verification.csv の食い違いを一覧にする（CSV側へ黙って寄せない。報告のみ）。"""
import ast, re, sys, pandas as pd
src = open("vpc_v13_page1.py", encoding="utf-8").read()
tree = ast.parse(src)
consts = {}
for n in tree.body:
    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
        try: consts[n.targets[0].id] = ast.literal_eval(n.value)
        except Exception: pass
df = pd.read_csv("package_verification.csv", encoding="utf-8-sig")
df["kubun"] = df["kubun"].fillna("").astype(str).str.strip()
prods = set(df["product"])
out = []
def add(kind, who, detail): out.append((kind, who, detail))

# A. .pyの商品名がCSVに存在するか／区分
for name in sorted(consts.get("CAPLET_PRODUCTS", set())):
    if name not in prods: add("A:名前不一致", f"CAPLET_PRODUCTS:{name}", "CSVに同名の商品なし")
for key in ["GROUP_ORDER_OVERRIDE", "DISPLAY_NAME_OVERRIDE", "INGREDIENT_DETAILS", "CUSTOM_NOTES"]:
    for name in consts.get(key, {}):
        if name not in prods: add("A:名前不一致", f"{key}:{name}", "CSVに同名の商品なし")
# B. 参考欄の区分（＊〇/＊対象外/△以外は表示されない）
for name in list(consts.get("INGREDIENT_DETAILS", {})) + list(consts.get("CUSTOM_NOTES", {})):
    k = sorted(set(df[df["product"] == name]["kubun"]))
    if name in prods and not set(k) & {"＊〇", "＊対象外", "△"}:
        add("B:区分", name, f"参考欄用の固定文があるがCSVのkubun={k}（参考欄に出ない）")
# C. CUSTOM_NOTES / INGREDIENT_DETAILS とCSVの note・ingredients の食い違い
for name, txt in consts.get("CUSTOM_NOTES", {}).items():
    notes = [str(x) for x in df[df["product"] == name]["note"].dropna() if str(x).strip() not in ("", "-")]
    if notes and all(n.strip() != txt.strip() for n in notes):
        add("C:注記", name, f"py固定文とCSV noteが別内容｜py:{txt[:40]}…｜csv:{notes[0][:40]}…")
for name, txt in consts.get("INGREDIENT_DETAILS", {}).items():
    ing = [str(x) for x in df[df["product"] == name]["ingredients"].dropna() if str(x).strip() not in ("", "-")]
    if ing: add("C:成分", name, f"CSV ingredients={ing[0][:40]} ／ py成分詳細={txt[:40]}")
# D. レスタミンの上書き
ru = df[df["product"].str.startswith("レスタミン")][["product", "ingredients"]].drop_duplicates()
for _, r in ru.iterrows(): add("D:上書き", r["product"], f"CSV ingredients={r['ingredients']} → py側で『ジフェンヒドラミン(Uはビタミン等配合)』に上書き")
# E. CSV内の整合：days×daily_dose=包装量、judgmentとdays/limitの関係
j = df[df["kubun"].isin(["〇", "＊〇"])].copy()
j["days"] = pd.to_numeric(j["days"], errors="coerce"); j["limit"] = pd.to_numeric(j["limit"], errors="coerce")
j["dd"] = pd.to_numeric(j["daily_dose"], errors="coerce")
j["amt"] = j["package"].astype(str).str.extract(r"([\d.]+)")[0].astype(float)
for _, r in j.iterrows():
    if pd.notna(r.days) and pd.notna(r.dd) and r.dd > 0 and abs(r.amt / r.dd - r.days) > 0.06:
        add("E:日数計算", f"{r['product']} {r.package}", f"csv days={r.days} ／ 包装量÷1日量={r.amt/r.dd:.2f}（{r.amt:g}÷{r.dd:g}）")
    if pd.notna(r.days) and pd.notna(r.limit):
        exp = "小容量" if r.days <= r.limit else "大容量"
        if str(r.judgment).strip() != exp: add("E:判定", f"{r['product']} {r.package}", f"csv judgment={r.judgment} ／ days={r.days}・limit={r.limit}から導くと{exp}")
# F. 同一商品でlimit/daily_doseが行ごとに違う（py は valid.iloc[0] の1行目だけ採用）
for p, g in j.groupby("product"):
    for c in ["limit", "daily_dose"]:
        vals = sorted(set(g[c].dropna().astype(str)))
        if len(vals) > 1: add("F:行間不一致", p, f"{c}が行ごとに異なる {vals}（1枚目は先頭行の値を採用）")
print(f"総件数 {len(out)}")
import collections
print(dict(collections.Counter(k for k, _, _ in out)))
with open(sys.argv[1] if len(sys.argv) > 1 else "/dev/stdout", "w", encoding="utf-8") as f:
    f.write("# 1枚目：.py固定値 と package_verification.csv の食い違い（報告のみ・未修正）\n\n")
    f.write(f"生成: `python3 -I print_html/audit_page1.py`。総件数 {len(out)}\n\n| 種別 | 対象 | 内容 |\n|---|---|---|\n")
    for k, w, d in sorted(out): f.write(f"| {k} | {w} | {d.replace('|','｜').replace('\n',' ')} |\n")
