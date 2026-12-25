#!/usr/bin/env python3
"""逆引き生成（試作・案-20261224-Duet濫用）。
元: マイドライブ gen_kaisetsu_index_1225.py（SHA8 453abef6）。このリポジトリ用の変更は次の3点だけ。
  1) 列名を package_verification.csv に合わせた（品名＝product）。
  2) REGISTRY_CSV は省略可（省略時はSHA8の食い違い検査と「最終確認日」を行わない。ポータルのregistryは未受領）。
  3) 「kaisetsu_id が空の該当行」は、解説メモの「成分:X」タグの成分Xを ingredients に含む 〇/＊〇 の行だけを対象にする
     （元の「〇の全行」だと、メモが1成分だけの間は他成分の全行で止まるため）。
入力: 判定CSV, 解説メモ置き場, （任意）ポータル registry CSV
出力: index.md（表3つ）。止める条件に当たれば exit 1。
使い方: python3 -I tools/gen_kaisetsu_index.py CSV KAISETSU_DIR OUT_MD [REGISTRY_CSV]
"""
import csv, sys, pathlib, re

def front_matter(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not m: return {}
    fm = {}
    for line in m.group(1).splitlines():
        if ':' not in line: continue
        k, v = line.split(':', 1); v = v.strip()
        if v.startswith('[') and v.endswith(']'):
            v = [x.strip() for x in v[1:-1].split(',') if x.strip()]
        fm[k.strip()] = v
    return fm

def main(csv_path, kdir, out_path, reg_path=None):
    rows = list(csv.DictReader(open(csv_path, encoding='utf-8-sig')))
    memos = {}
    for p in sorted(pathlib.Path(kdir).glob('*.md')):
        if p.name == 'index.md': continue
        fm = front_matter(p.read_text(encoding='utf-8'))
        if fm.get('id'): memos[fm['id']] = (p.name, fm)
    reg = {r['S番号']: r for r in csv.DictReader(open(reg_path, encoding='utf-8-sig'))} if reg_path else {}

    stops = []
    by_s, by_tag = {}, {}
    for kid, (fn, fm) in memos.items():
        for s in fm.get('basis', []) or []:
            by_s.setdefault(s, {'memo': set(), 'rows': set()})['memo'].add(kid)
        for t in fm.get('tags', []) or []:
            by_tag.setdefault(t, {'memo': set(), 'rows': set()})['memo'].add(kid)
    for r in rows:
        name = r.get('product') or r.get('name') or r.get('品名') or '?'
        kid = (r.get('kaisetsu_id') or '').strip()
        hantei = (r.get('kubun') or r.get('判定') or '')
        ings = r.get('ingredients') or ''
        in_scope = any(t.startswith('成分:') and t.split(':', 1)[1] in ings
                       for _, fm in memos.values() for t in (fm.get('tags') or []))
        if '〇' in hantei and in_scope and not kid:
            stops.append(f'kaisetsu_id が空の該当行: {name}')
        if kid and kid not in memos:
            stops.append(f'解説メモがない kaisetsu_id: {name} → {kid}')
        memo_basis = set(memos.get(kid, ('', {}))[1].get('basis', []) or [])
        for s in [x for x in (r.get('basis_id') or '').split(';') if x.strip()]:
            by_s.setdefault(s, {'memo': set(), 'rows': set()})['rows'].add(name)
            if kid in memos and s not in memo_basis:
                stops.append(f'解説メモにない basis_id: {name} → {s}（{kid}）')
            sha = (r.get('basis_sha8') or '').strip()
            cur = (reg.get(s, {}).get('SHA8') or '').strip()
            if sha and cur and sha != cur:
                stops.append(f'SHA8 食い違い: {name} {s} 行={sha} ポータル={cur}')
        if kid in memos:
            for t in memos[kid][1].get('tags', []) or []:
                by_tag[t]['rows'].add(name)

    def j(x): return '、'.join(sorted(x)) or '—'
    out = ['# 解説メモの逆引き（生成物・手で直さない）', '']
    out += ['## 1. S番号から', '', '| S番号 | 解説メモ | 判定の行 | 最終確認日 |', '|---|---|---|---|']
    for s in sorted(by_s):
        out.append(f"| {s} | {j(by_s[s]['memo'])} | {j(by_s[s]['rows'])} | {reg.get(s, {}).get('最終確認日') or '—'} |")
    out += ['', '## 2. タグから', '', '| タグ | 解説メモ | 判定の行 |', '|---|---|---|']
    for t in sorted(by_tag):
        out.append(f"| {t} | {j(by_tag[t]['memo'])} | {j(by_tag[t]['rows'])} |")
    out += ['', '## 3. 要再照合のS番号に拠る行', '']
    hit = [s for s in by_s if '要再照合' in (reg.get(s, {}).get('最終確認日') or '') + (reg.get(s, {}).get('状態') or '')]
    out += [f"- {s}: {j(by_s[s]['memo'] | by_s[s]['rows'])}" for s in sorted(hit)] or ['- なし']
    out += ['', '## 止める条件に当たったもの', '']
    out += [f'- {x}' for x in stops] or ['- なし']
    pathlib.Path(out_path).write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'行{len(rows)} 解説メモ{len(memos)} 止め{len(stops)}')
    sys.exit(1 if stops else 0)

if __name__ == '__main__':
    main(*sys.argv[1:5])
