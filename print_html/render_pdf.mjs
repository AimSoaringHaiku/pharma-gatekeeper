// 使い方: node render_pdf.mjs out/page5.html   → 同名の .pdf を出力。検査に1つでも失敗すれば exit 1（PDFは残さない）
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const MIN_PT = 6.0;
const src = process.argv[2];
if (!src) { console.error('usage: node render_pdf.mjs <html>'); process.exit(2); }
const pdfPath = src.replace(/\.html$/, '.pdf');
const browser = await chromium.launch();
const page = await browser.newPage();
await page.emulateMedia({ media: 'print' });
await page.goto('file://' + fs.realpathSync(src));
await page.evaluate(() => document.fonts.ready);
const res = await page.evaluate((MIN_PT) => {
  const out = { small: [], overflow: [], fonts: new Set() };
  // ① 文字サイズ下限：テキストを直接持つ全要素の実測 font-size(px→pt)
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (w.nextNode()) {
    const t = w.currentNode; if (!t.textContent.trim()) continue;
    const el = t.parentElement; if (seen.has(el)) continue; seen.add(el);
    const pt = parseFloat(getComputedStyle(el).fontSize) * 0.75;
    if (pt < MIN_PT - 0.01) out.small.push(pt.toFixed(2) + 'pt ' + t.textContent.trim().slice(0, 30));
  }
  // ② 溢れ：各 .page の内容が自身の高さ・幅を超えていないか、子孫がページ枠外に出ていないか
  document.querySelectorAll('.page').forEach((p, i) => {
    const pr = p.getBoundingClientRect();
    const padB = parseFloat(getComputedStyle(p).paddingBottom);
    if (p.scrollHeight > p.clientHeight + 0.5 || p.scrollWidth > p.clientWidth + 0.5) out.overflow.push((i + 1) + '枚目: scroll ' + p.scrollHeight + ' > client ' + p.clientHeight);
    for (const c of p.querySelectorAll('*')) {
      const r = c.getBoundingClientRect();
      if (r.width && (r.bottom > pr.bottom - padB + 0.5 || r.right > pr.right + 0.5)) { out.overflow.push((i + 1) + '枚目: 枠外要素 ' + c.className + ' ' + (c.textContent || '').trim().slice(0, 20)); break; }
    }
  });
  out.fonts = [...new Set([...seen].map(e => getComputedStyle(e).fontFamily))];
  out.pages = document.querySelectorAll('.page').length;
  return out;
}, MIN_PT);
let fail = false;
if (res.small.length) { fail = true; console.error(`✗ ${MIN_PT}pt未満の文字 ${res.small.length}箇所:\n  ` + res.small.slice(0, 20).join('\n  ')); } else console.log(`✓ 全テキスト ${MIN_PT}pt以上`);
if (res.overflow.length) { fail = true; console.error('✗ 溢れ:\n  ' + res.overflow.join('\n  ')); } else console.log('✓ 溢れなし（' + res.pages + 'ページ）');
if (fail) { await browser.close(); process.exit(1); }
await page.pdf({ path: pdfPath, preferCSSPageSize: true, printBackground: true, scale: 1 });
await browser.close();
console.log('wrote', pdfPath);
