// 제이퍼 네이버 캡처: 계산기(실서버)에 값을 넣고 결과 영역(결과 카드~결과 복사 버튼)을 모바일 폭으로 찍는다.
// 사용: node capture_calc.mjs <글 폴더>     (폴더의 caps.json을 읽어 cap1.png~capN.png, cap1.txt~ 생성)
// caps.json: {"calc":"/calc/tax/four-insurance/",
//             "common":{"inputs":{"id":"값"},"clicks":["seg-group#1:주택"]},   ← 모든 캡처 공통
//             "caps":[{"inputs":{"inpSalary":"300"},"clicks":[]}, ...]}       ← 캡처마다 바꾸는 값
// capN.txt = 첫 줄 'HEADLINE: 대표값'(결과 칸에서 가장 큰 글씨 숫자) + 결과 영역 글자. check_post.py가 본문과 대조한다
import fs from 'fs';
import { openBrowser } from '/home/tjd618/.claude/tools/calc-runner/lib/browser.mjs';
import { runCase } from '/home/tjd618/.claude/tools/calc-runner/lib/run-case.mjs';
const dir = process.argv[2];
if (!dir) { console.error('사용: node capture_calc.mjs <글 폴더>'); process.exit(2); }
process.env.PW_EXEC ||= fs.readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => /^chromium-\d+$/.test(d)).sort().map(d => `${process.env.HOME}/.cache/ms-playwright/${d}/chrome-linux64/chrome`).pop();
const spec = JSON.parse(fs.readFileSync(dir + '/caps.json', 'utf8'));
const { browser } = await openBrowser();
const ctx = await browser.newContext({ viewport: { width: 430, height: 1400 }, deviceScaleFactor: 2 });
await ctx.route('**/*', r => /googlesyndication|googletagmanager|google-analytics|doubleclick|daumcdn|kakao|adfit|linkprice|coupang|analytics\.google/.test(r.request().url()) ? r.abort() : r.continue());
// .bridge-cta(폼다 차용증 등 홍보 상자)는 캡처에서 숨긴다(12/23).
// CAP_NOW=2027-01-15T09:00:00+09:00 처럼 주면 그 시각을 '오늘'로 찍는다(오늘 기준 D-day·N일 후 문구가 발행일과 맞게, 12/23 추가)
if (process.env.CAP_NOW) await ctx.clock.setFixedTime(new Date(process.env.CAP_NOW));
const p = await ctx.newPage();
let bad = 0;
for (const [i, c] of spec.caps.entries()) {
  const n = i + 1;
  const run = { inputs: { ...(spec.common?.inputs || {}), ...(c.inputs || {}) }, clicks: c.clicks || [] };
  const res = await runCase(p, { path: spec.calc, clicks: spec.common?.clicks || [] }, run, true);
  if (!res.length) { console.error(`cap${n}: 결과가 안 뜸 (입력 확인)`); bad++; continue; }
  // 입력값이 실제로 들어갔는지(없는 칸 id면 실패)
  const miss = await p.evaluate(ids => ids.filter(id => !(id.startsWith('css:') || document.getElementById(id) || document.querySelector(`[name="${id}"]`))), Object.keys(run.inputs));
  if (miss.length) { console.error(`cap${n}: 없는 입력칸 ${miss.join(', ')}`); bad++; continue; }
  const box = await p.evaluate(() => {
    for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e).position; if (s === 'fixed' || s === 'sticky') e.style.display = 'none'; }
    const col = document.querySelector('#ds-h-result')?.parentElement;
    if (!col) return null;
    for (const k of col.querySelectorAll('#ds-h-result, .ds-tools-toggle, .history-panel, .ds-result-empty, .adsbygoogle, ins, [class*=adfit], [class*=aff], .bridge-cta')) k.style.display = 'none';
    col.scrollIntoView();
    // 대표값 = 결과 칸에서 글씨가 가장 큰 숫자(화면 맨 위 큰 숫자. 글자 순서와 화면 순서가 다른 계산기가 있음)
    let head = '', best = 0;
    for (const e of col.querySelectorAll('*')) {
      if (!e.offsetParent || e.children.length > 3) continue;
      const t = e.innerText?.trim() || '';
      if (!/\d/.test(t) || t.length > 30) continue;
      const fs = parseFloat(getComputedStyle(e).fontSize);
      if (fs > best) { best = fs; head = t.replace(/\s+/g, ' '); }
    }
    return { text: col.innerText.trim(), head, h: col.getBoundingClientRect().height };
  });
  if (!box || box.h < 50) { console.error(`cap${n}: 결과 칸(#ds-h-result 부모)을 못 찾음`); bad++; continue; }
  if (/광고|쿠팡|파트너스|제휴/.test(box.text)) { console.error(`cap${n}: 결과 칸에 광고 문구`); bad++; continue; }
  await p.waitForTimeout(400);
  await p.locator('#ds-h-result').locator('xpath=..').screenshot({ path: `${dir}/cap${n}.png` });
  fs.writeFileSync(`${dir}/cap${n}.txt`, 'HEADLINE: ' + box.head + '\n' + box.text + '\n');
  console.log(`cap${n} ok | 대표값 ${box.head} | ` + box.text.split('\n').filter(Boolean).slice(0, 2).join(' / '));
}
await browser.close();
process.exit(bad ? 1 : 0);
