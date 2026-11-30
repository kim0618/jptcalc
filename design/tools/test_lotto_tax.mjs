// 로또 세금 계산기 검증(2026-11-30). 로컬 서버(serve.py 4000)가 떠 있어야 한다.
// 사용: PW_EXEC=<chromium chrome> node design/tools/test_lotto_tax.mjs
// 기대값: 동행복권 FAQ 공식 예시 4건 + 조문 규칙을 BigInt로 따로 계산한 값(계산기 코드와 무관).
const { openBrowser } = await import('/home/tjd618/.claude/tools/calc-runner/lib/browser.mjs');
const { browser, ctx } = await openBrowser();
const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
await page.goto('http://127.0.0.1:4000/calc/finance/lotto-tax/', { waitUntil: 'load' });
const num = (s) => Number(String(s).replace(/[^0-9]/g, ''));
const expect = (prize, cost = 1000) => {
  if (prize <= 2000000) return { tax: 0, net: prize };
  const t = BigInt(prize - cost), S = 300000000n, base = t < S ? t : S, over = t > S ? t - S : 0n;
  const tax = Number(base * 22n / 100n + over * 33n / 100n); return { tax, net: prize - tax };
};
let fail = 0;
const lotto = async (prize, cost) => {
  await page.fill('#lt-prize', String(prize)); if (cost != null) await page.fill('#lt-cost', String(cost));
  await page.evaluate(() => calcLt());
  return page.evaluate(() => ({ main: document.getElementById('lt-main').textContent, sub: document.getElementById('lt-sub').textContent, rows: [...document.querySelectorAll('#lt-rows .result-row')].map(r => r.innerText.replace(/\s+/g, ' ')), shown: document.getElementById('lt-result').classList.contains('show'), read: document.getElementById('lt-read').textContent, warn: document.getElementById('lt-warn').style.display !== 'none' }));
};
// 공식 예시(동행복권 FAQ): 10억 → 세금 296,999,670 / 실수령 703,000,330
let r = await lotto(1000000000); console.log('공식 10억:', r.main, '|', r.sub); if (num(r.main) !== 703000330 || !r.sub.includes('296,999,670')) fail++;
for (const p of [1, 5000, 50000, 1500000, 2000000, 2000001, 2001000, 30000000, 300000000, 300001000, 300001001, 500000000, 2000000000, 3000000000, 123456789012]) {
  const e = expect(p); r = await lotto(p); const got = num(r.main);
  const rowTax = r.rows.find(x => x.startsWith('세금')); const gotTax = rowTax ? num(rowTax.replace(/\(.*\)/, '')) : null;
  const ok = got === e.net && gotTax === e.tax; if (!ok) fail++;
  console.log(ok ? 'ok ' : 'FAIL', p.toLocaleString(), '실수령 기대', e.net.toLocaleString(), '결과', got.toLocaleString(), '| 세금', gotTax);
}
// 소득세 + 지방소득세 = 세금 합계
r = await lotto(2000000000); const inc = num(r.rows.find(x => x.startsWith('소득세'))), loc = num(r.rows.find(x => x.startsWith('지방소득세'))), tot = num(r.rows.find(x => x.startsWith('세금 합계')));
console.log('소득세+지방소득세=합계:', inc, loc, tot, inc + loc === tot, '| 소득세 기대 569,999,700'); if (inc + loc !== tot || inc !== 569999700) fail++;
console.log('한글 금액 표시:', r.read); if (!r.read.includes('20억')) fail++;
// 구입비 변경(5,000원), 구입비 > 당첨금 경고, 빈 입력
r = await lotto(1000000000, 5000); console.log('구입비 5,000원:', r.main); if (num(r.main) !== 1000000000 - Number((300000000n * 22n + (999995000n - 300000000n) * 33n) / 100n)) fail++;
r = await lotto(3000000, 5000000); console.log('구입비>당첨금 경고:', r.warn, '결과 숨김:', !r.shown); if (!r.warn || r.shown) fail++;
await page.fill('#lt-cost', '1000'); await page.fill('#lt-prize', ''); await page.evaluate(() => calcLt());
console.log('빈 입력 결과 숨김:', !(await page.evaluate(() => document.getElementById('lt-result').classList.contains('show'))));
// 예시 칩
await page.click('.lt-chip:has-text("20억")'); r = await page.evaluate(() => document.getElementById('lt-main').textContent); console.log('칩 20억:', r); if (num(r) !== 1373000330) fail++;
// 연금복권: 공식 예시 3건
await page.click('#lt-mode [data-mode="pension"]');
const pen = async (k) => { await page.selectOption('#lt-pen', k); await page.evaluate(() => calcLt()); return page.evaluate(() => ({ main: document.getElementById('lt-main').textContent, rows: [...document.querySelectorAll('#lt-rows .result-row')].map(r => r.innerText.replace(/\s+/g, ' ')) })); };
for (const [k, tax, net, month, first] of [['p1', 369599780, 1310400220, 5460000, 5460220], ['p2', 26399780, 93600220, 780000, 780220], ['set', 475198900, 1684801100, 8580000, 8581100]]) {
  r = await pen(k); const gTax = num(r.rows.find(x => x.startsWith('세금 총액'))), gNet = num(r.rows.find(x => x.startsWith('실수령 총액'))), gFirst = num(r.rows[0].split(')').pop());
  const ok = gTax === tax && gNet === net && num(r.main) === month && gFirst === first; if (!ok) fail++;
  console.log(ok ? 'ok ' : 'FAIL', '연금', k, '세금', gTax, '실수령', gNet, '월', r.main, '첫 달', gFirst);
}
console.log('JS 오류', errs, '| 실패', fail);
await browser.close(); process.exit(fail || errs.length ? 1 : 0);
