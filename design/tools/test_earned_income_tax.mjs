// 근로소득세 계산기 검증(2026-12-16). 로컬 서버(serve.py 4000)가 떠 있어야 한다.
// 사용: PW_EXEC=<chromium chrome> node design/tools/test_earned_income_tax.mjs
// 기대값: ① 홈택스 간이세액표 조회 실제 결과(고정값) ② 표 값 + 별표2 공식·비고 3·4를 BigInt로 따로 계산한 값(계산기·엔진 함수와 무관).
//         표 값(assets/salary-tax-table.js)은 2026-12-16 별표2 PDF 646행 전수 대조로 일치 확인(data-points §114).
import fs from 'fs';
const { openBrowser } = await import('/home/tjd618/.claude/tools/calc-runner/lib/browser.mjs');
const SITE = new URL('../../', import.meta.url).pathname;
const TABLE = JSON.parse(fs.readFileSync(SITE + 'assets/salary-tax-table.js', 'utf8').match(/const SIMPLIFIED_TAX_TABLE=(\[\[.*?\]\]);/s)[1]);
const B10 = [0, 1507400, 1431570, 1200840, 1170840, 1140840, 1110840, 1080840, 1050840, 1020840, 990840, 960840];
const fl10 = (x) => x / 10n * 10n;
function base(won, d) {   // 원 단위 정수
  if (won < 10000000) { if (won < 815000) return 0n; let row = null; for (const r of TABLE) if (r[0] * 1000 <= won) row = r; return BigInt(row[d]); }
  const w = BigInt(won), b = BigInt(B10[d]); let t;
  if (won === 10000000) t = b;
  else if (won <= 14000000) t = b + (w - 10000000n) * 98n * 35n / 10000n + 25000n;
  else if (won <= 28000000) t = b + 1397000n + (w - 14000000n) * 98n * 38n / 10000n;
  else if (won <= 30000000) t = b + 6610600n + (w - 28000000n) * 98n * 40n / 10000n;
  else if (won <= 45000000) t = b + 7394600n + (w - 30000000n) * 40n / 100n;
  else if (won <= 87000000) t = b + 13394600n + (w - 45000000n) * 42n / 100n;
  else t = b + 31034600n + (w - 87000000n) * 45n / 100n;
  return fl10(t);
}
function expected(won, fam, kids, pct) {
  let t = fam <= 11 ? base(won, fam) : (() => { const a = base(won, 11), b = base(won, 10); const v = a - (b - a) * BigInt(fam - 11); return v < 0n ? 0n : v; })();
  const cc = kids <= 0 ? 0n : kids === 1 ? 20830n : kids === 2 ? 45830n : 45830n + BigInt(kids - 2) * 33330n;
  t = t - cc; if (t < 0n) t = 0n;
  const inc = fl10(t * BigInt(pct) / 100n), loc = fl10(inc / 10n);
  return [Number(inc), Number(loc)];
}

const { browser, ctx } = await openBrowser();
const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
await page.goto('http://127.0.0.1:4000/calc/salary/earned-income-tax/', { waitUntil: 'load' });
const num = (s) => Number(String(s).replace(/[^0-9]/g, ''));
let fail = 0, n = 0;
const run = async (pay, fam, kids, free = 0) => page.evaluate(([pay, fam, kids, free]) => {
  document.getElementById('et-pay').value = String(pay); document.getElementById('et-free').value = String(free);
  document.getElementById('et-fam').value = String(fam); document.getElementById('et-kids').value = String(kids); calcEt();
  const cmp = [...document.querySelectorAll('#et-cmp tbody tr')].map(r => [...r.cells].map(c => c.textContent).slice(0, 3).concat([r.cells[3].firstChild.textContent, r.cells[3].querySelector('.et-yr').textContent]));   // 12개월 합계는 매달 합계 칸 아래 줄(.et-yr)
  return { shown: document.getElementById('et-result').classList.contains('show'), main: document.getElementById('et-main').textContent, cmp,
    warn: document.getElementById('et-warn').style.display !== 'none', tbl: document.getElementById('et-tbl').innerText, title: document.getElementById('et-tbl-title').textContent };
}, [pay, fam, kids, free]);
const check = (label, r, won, fam, kids) => {
  for (const [i, p] of [80, 100, 120].entries()) {
    const [inc, loc] = expected(won, fam, kids, p); n++;
    const got = r.cmp[i] ? [num(r.cmp[i][1]), num(r.cmp[i][2]), num(r.cmp[i][3]), num(r.cmp[i][4])] : [];
    const ok = got[0] === inc && got[1] === loc && got[2] === inc + loc && got[3] === (inc + loc) * 12;
    if (!ok) { fail++; console.log('FAIL', label, p + '%', '기대', inc, loc, '결과', got); }
  }
};

// ① 홈택스 실제 조회(2026-12-16): 월 350만원·가족 4명·자녀 2명 → 80% 2,800/280 · 100% 3,510/350 · 120% 4,210/420
let r = await run(3500000, 4, 2);
const ht = r.cmp.map(c => [num(c[1]), num(c[2])]);
console.log('홈택스 사례:', JSON.stringify(ht), r.main);
if (JSON.stringify(ht) !== JSON.stringify([[2800, 280], [3510, 350], [4210, 420]]) || num(r.main) !== 3860) fail++;

// ② 구간 경계·공식 구간·가족 수·자녀 수 표본
const pays = [0, 814999, 1059999, 1060000, 1060001, 2500000, 3499999, 3500000, 3519999, 3520000, 5000000, 9979999, 9980000, 9999999, 10000000, 10000001,
  12345678, 14000000, 14000001, 27999999, 28000000, 29000000, 30000000, 30000001, 45000000, 45000001, 87000000, 87000001, 150000000];
const fams = [[1, 0], [2, 0], [3, 1], [4, 2], [5, 3], [7, 4], [11, 0], [11, 6], [12, 0], [13, 2], [15, 0]];
for (const p of pays) for (const [f, k] of fams) { if (p <= 0) continue; r = await run(p, f, k); if (!r.shown) { fail++; console.log('FAIL 미표시', p, f, k); continue; } check(`${p}/${f}/${k}`, r, p, f, k); }
console.log('표본 비교', n, '건');

// ③ 비과세 차감: 월 400만원 − 20만원 = 380만원 과세
r = await run(4000000, 1, 0, 200000); check('비과세', r, 3800000, 1, 0);
// ④ 행 표시: 3,500,000원 → 3,500~3,520 구간, 4명 강조 / 1,000만원 이상은 공식 안내 / 106만원 미만 안내
r = await run(3500000, 4, 0);
const on = await page.evaluate(() => document.querySelector('#et-tbl tr.is-on')?.innerText.replace(/\s+/g, ' '));
console.log('행:', r.tbl.split('\n')[0], '| 강조', on); if (!r.tbl.includes('3,500천원 이상 3,520천원 미만') || !on?.startsWith('4명') || !on.includes('49,340')) fail++;
r = await run(12000000, 1, 0); console.log('공식 안내:', r.title); if (!r.title.includes('공식')) fail++;
r = await run(1000000, 1, 0); console.log('106만원 미만:', r.tbl); if (!r.tbl.includes('106만원 미만')) fail++;
// ⑤ 경고: 자녀 수 ≥ 가족 수, 비과세 > 월급
r = await run(3000000, 2, 2); console.log('자녀≥가족 경고:', r.warn, '숨김', !r.shown); if (!r.warn || r.shown) fail++;
r = await run(3000000, 1, 0, 4000000); console.log('비과세>월급 경고:', r.warn, '숨김', !r.shown); if (!r.warn || r.shown) fail++;
// ⑥ 연봉 전환: 월 350만원 입력 후 연봉 → 42,000,000 / 다시 월급 → 3,500,000, 연봉 5,000만원·비과세 20만원 → 과세 3,966,666원
await run(3500000, 1, 0);
await page.click('#et-basis [data-basis="year"]'); let v = await page.inputValue('#et-pay'); console.log('연봉 전환:', v); if (num(v) !== 42000000) fail++;
await page.click('#et-basis [data-basis="month"]'); v = await page.inputValue('#et-pay'); console.log('월급 전환:', v); if (num(v) !== 3500000) fail++;
await page.click('#et-basis [data-basis="year"]');
r = await run(50000000, 1, 0, 200000); check('연봉 5천', r, 3966666, 1, 0);
await page.click('#et-basis [data-basis="month"]');
// ⑦ 비율 버튼: 120% 누르면 큰 숫자가 120% 합계
await run(4000000, 1, 0); await page.click('#et-pct [data-pct="120"]');
const [i120, l120] = expected(4000000, 1, 0, 120); v = await page.textContent('#et-main'); console.log('120% 선택:', v); if (num(v) !== i120 + l120) fail++;
await page.click('#et-pct [data-pct="100"]');
// ⑧ 칩
await page.click('.et-chip:has-text("300만")'); v = await page.textContent('#et-main'); console.log('칩 300만:', v); { const [a, b] = expected(3000000, 1, 0, 100); if (num(v) !== a + b) fail++; }

console.log('JS 오류', errs, '| 실패', fail);
await browser.close(); process.exit(fail || errs.length ? 1 : 0);
