"""5枚目（新商品 判定ワークシート）の印刷用HTMLを out/page5.html に出力する。
内容は vpc_v13_page5.py と同じ。出力先 out/ は .gitignore 済み（GitHub Pagesに出ない）。
"""
import html, pathlib

OUT = pathlib.Path(__file__).parent / "out"
e = html.escape


def cb(label, cls="", bold=False):
    b = " b" if bold else ""
    return f'<span class="{cls}{b}"><span class="cb"></span>{e(label)}</span>'


def bl(w_mm, unit=""):
    u = e(unit)
    return f'<span class="bl" style="width:{w_mm}mm"></span>{u}'


def step(num, title, body, verdict=""):
    v = f'<span class="verdict">{e(verdict)}</span>' if verdict else ""
    return (f'<section class="step"><div class="step-hd"><span class="num">{num}</span>{e(title)}{v}</div>'
            f'<div class="step-bd">{body}</div></section>')


INGREDIENTS = [
    ("エフェドリン", "エフェドリン塩酸塩"),
    ("メチルエフェドリン", "dl-メチルエフェドリン塩酸塩／サッカリン塩"),
    ("プソイドエフェドリン", "プソイドエフェドリン塩酸塩／硫酸塩"),
    ("コデイン", "コデインリン酸塩水和物（＝リン酸コデイン）"),
    ("ジヒドロコデイン", "ジヒドロコデインリン酸塩"),
    ("デキストロメトルファン", "デキストロメトルファン臭化水素酸塩水和物 等"),
    ("ジフェンヒドラミン", "ジフェンヒドラミン塩酸塩／サリチル酸塩 等"),
    ("ブロモバレリル尿素", "（表記はそのまま）"),
]
ing_html = "".join(
    f'<div>{cb(n, "red", True)}<div class="note" style="padding-left:4mm">KEGG表記例：{e(a)}</div></div>'
    for n, a in INGREDIENTS)

RESULTS = [
    ("対象外", "①で医薬部外品・食品<br>または ②で成分なし", "green",
     ["通常どおり販売可", "（年齢確認・理由確認は不要）"]),
    ("対象・小容量 1個", "②で成分あり<br>⑤で小容量", "blue",
     ["18歳未満：氏名・年齢を確認", "18歳以上：他店での直近の<br>　購入状況を確認"]),
    ("対象・大容量／複数個", "⑤で大容量、または<br>小容量を2個以上", "orange",
     ["18歳未満：販売不可", "18歳以上：購入理由を確認<br>　（正当な理由なしは販売不可）"]),
]
res_html = "".join(
    f'<div class="result-col {c}" style="border-color:var(--{c})"><h3 class="{c}">{e(h)}</h3>'
    f'<div class="cond">{cond}</div>'
    + "".join(f'<div class="act{" b" if i == 0 else ""}">{a}</div>' for i, a in enumerate(acts))
    + '</div>'
    for h, cond, c, acts in RESULTS)

rows5 = "".join(
    f'<tr><td>{bl(26)}</td><td>{bl(16)}</td><td>÷ {bl(16)}</td><td>＝ {bl(11)}日</td><td>vs {bl(11)}日</td><td>小容量　・　大容量</td></tr>'
    for _ in range(3))

body = f"""
<h1 class="p-title">【5枚目】新商品 判定ワークシート（穴埋め式）</h1>
<div class="p-sub">早見表にない商品は、KEGG等で添付文書を開き ①→⑤ を上から埋めてください。最後の枠で判定と対応が決まります。</div>
<div class="row ink"><b>商品名</b>{bl(70)}<b>確認日</b>{bl(24)}<b>確認者</b>{bl(28)}</div>
<div class="row ink"><b>参照先</b>{cb("KEGG（一般用医薬品）")}{cb("添付文書・外箱")}{cb("その他")}{bl(60)}</div>

{step(1, "医薬品の区分を確認（外箱・添付文書の「第○類医薬品」表記）",
 '<div class="row">' + "".join(cb(x) for x in ["要指導医薬品", "第1類医薬品", "指定第2類医薬品", "第2類医薬品", "第3類医薬品"]) + '</div>'
 '<div class="row"><b class="ink">↑ いずれかに該当 → ②へ</b>' + cb("指定医薬部外品・医薬部外品・食品（のど飴等）→【対象外】", "green", True) + '</div>'
 '<div class="note">※第2類・第3類でも成分次第で対象になり得るため、医薬品なら区分に関係なく②へ進む。</div>',
 "医薬部外品・食品 → ここで【対象外】")}

{step(2, "KEGGの「成分」欄で指定濫用防止成分（8成分）を探す",
 f'<div class="grid2">{ing_html}</div>'
 '<div class="b ink">→ 1つでもチェックがあれば【対象品】として③へ。</div>'
 '<div class="note red">※トローチは外用剤のため対象外。医薬品のドロップは内服扱いなので、液剤・カプセルと同じく成分で判断して③へ。</div>'
 '<div class="note">※紛らわしい対象外：生薬のマオウ／無水カフェイン／プロメタジン等ほかの抗ヒスタミン薬／アリルイソプロピルアセチル尿素</div>'
 '<div class="note">※「サッカリン塩」は甘味料ではなく、苦味の強いエフェドリン系成分を塩の形にして服用時の苦味を抑えるための結合（苦味マスキング）。</div>',
 "1つもなければ → ここで【対象外】")}

{step(3, "薬効分類から「基準日数」を決める（KEGGの薬効分類・外箱の効能）",
 '<div class="row">' + cb("かぜ薬", "blue", True) + cb("解熱鎮痛薬", "blue", True) + cb("鼻炎用内服薬", "blue", True) + '<b class="blue">→ 基準 ×7（7日）</b></div>'
 '<div class="row">' + cb("上記以外（鎮咳去痰薬・睡眠改善薬・鎮静薬・乗物酔い薬 など）", "orange", True) + '<b class="orange">→ 基準 ×5（5日）</b>'
 f'<span style="margin-left:auto" class="note ink b">基準日数 {bl(14)}日</span></div>')}

{step(4, "「用法・用量」欄で成人（15歳以上）の1日最大量を出す",
 f'<div class="row ink"><b>1回</b>{bl(14)}（錠・包・mL・カプセル）<b>×　1日最大</b>{bl(10)}回<b>＝　1日量</b>{bl(22)}</div>'
 '<div class="note">※小児量・「適宜増減」は使わず、15歳以上の最大量で計算する（18歳未満が買う場合も同じ）。</div>'
 '<div class="note">※成分欄の「成分（N錠中）」は1日量とみなしてよい。</div>'
 '<div class="note red">※「就寝前にも服用可」「頓服可」など追加で飲める回数がある場合は、それも足した最大量を1日量とする。</div>')}

{step(5, "包装ごとに消費日数を計算して小容量／大容量を判定",
 '<table class="mini-tbl"><tr><th>包装規格（例：24錠）</th><th>包装数量</th><th>1日量（④）</th><th>消費日数</th><th>基準日数（③）</th><th>判定（どちらかに○）</th></tr>'
 + rows5 + '</table>'
 '<div class="row ink"><b>消費日数 ≦ 基準日数 → 小容量　／　消費日数 ＞ 基準日数 → 大容量</b><span class="note">（小数点以下は切り捨てない）</span></div>')}

<section class="result"><div class="result-hd">判定と販売時の対応（当てはまる枠に○）</div><div class="result-bd">{res_html}</div></section>

<div class="ink b" style="font-size:var(--fs-body)">記入例（改源 26包）</div>
<div class="example">① 医薬品の区分表記あり → ② メチルエフェドリンあり → ③ かぜ薬なので基準7日 → ④ 1回1包 × 1日3回 ＝ 3包</div>
<div class="example">→ ⑤ 26包 ÷ 3包 ＝ 8.7日 ＞ 7日 → 大容量（同じ改源でも 9包 は 3.0日 → 小容量）</div>
<div class="note">判定後は package_verification.csv に1包装＝1行で追記（product／kubun=〇／package／days／judgment／limit／ingredients／daily_dose）。</div>
<div class="note">※新発売品・成分変更・終売の有無は、このワークシートを使う前にPMDA医薬品情報検索（添付文書等）で製品名を検索して確認する。</div>

<div class="p-footer">準拠：厚生労働省 局長通知「指定濫用防止医薬品の指定について」／JSMI「指定濫用防止医薬品の販売制度について」</div>
"""

OUT.mkdir(exist_ok=True)
css = (pathlib.Path(__file__).parent / "print.css").read_text(encoding="utf-8")
doc = f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>5枚目 新商品 判定ワークシート</title><style>{css}</style></head><body><div class="page">{body}</div></body></html>'
(OUT / "page5.html").write_text(doc, encoding="utf-8")
print("wrote", OUT / "page5.html")
