// 근무일수 계산기 검증(2026-12-23). 로컬 서버(serve.py 4000)가 떠 있어야 한다.
// 사용: PW_EXEC=<chromium chrome> node design/tools/test_work_days.mjs
// 기대값: ① 공식 수치(2027 월력요항 근무일 246·2026 245)와 손으로 정한 고정 사례 ② 계산기와 다른 방식(JS Date 지역 시간 하루씩)으로 따로 센 값.
//         공휴일 목록은 페이지의 WD_HOL을 읽어 쓴다(목록 자체는 gen_work_days.py가 공식 연간 수치와 assert로 대조).
const { openBrowser } = await import('/home/tjd618/.claude/tools/calc-runner/lib/browser.mjs');
const { browser, ctx } = await openBrowser();
const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
await page.goto('http://127.0.0.1:4000/calc/salary/work-days/', { waitUntil: 'load' });
const HOL = await page.evaluate(() => WD_HOL);
let fail = 0, n = 0;
const ok = (cond, label, got, exp) => { n++; if (!cond) { fail++; console.log('FAIL', label, '결과', JSON.stringify(got), '기대', JSON.stringify(exp)); } };

// ── 독립 계산(Date 객체, 지역 시간) ──
const D = (s) => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const iso = (t) => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`;
const next = (t) => new Date(t.getFullYear(), t.getMonth(), t.getDate() + 1);
function countWork(a, b, days, hol) { let w = 0; for (let t = D(a); iso(t) <= b; t = next(t)) if (days.includes(t.getDay()) && !(hol && HOL[iso(t)])) w++; return w; }
function restDay(days) { if (!days.includes(0)) return 0; for (let i = 6; i >= 1; i--) if (!days.includes(i)) return i; return -1; }
function paidCount(a, b, days) { const r = restDay(days); let c = 0; for (let t = D(a); iso(t) <= b; t = next(t)) if (days.includes(t.getDay()) || t.getDay() === r || r === -1) c++; return c; }
function nthWork(a, k, days, hol, incl) { let t = incl ? D(a) : next(D(a)), c = 0; for (; ; t = next(t)) if (days.includes(t.getDay()) && !(hol && HOL[iso(t)])) { c++; if (c === k) return iso(t); } }
function ws18(b) { const e = next(D(b)); const t = new Date(e.getFullYear(), e.getMonth() - 18, 1); const last = new Date(t.getFullYear(), t.getMonth() + 1, 0).getDate(); return e.getDate() > last ? iso(new Date(t.getFullYear(), t.getMonth() + 1, 1)) : iso(new Date(t.getFullYear(), t.getMonth(), e.getDate())); }

const num = (s) => Number(String(s).replace(/[^0-9]/g, ''));
const set = async (o) => page.evaluate((o) => {
  const mbtn = document.querySelector(`#wd-mode .seg-btn[data-mode="${o.mode || 'range'}"]`); setWdMode(o.mode || 'range', mbtn);
  wdSetDate('wd-start', wdParse(o.a)); if (o.b) wdSetDate('wd-end', wdParse(o.b));
  document.getElementById('wd-hol').checked = o.hol !== false; document.getElementById('wd-incl').checked = !!o.incl;
  if (o.k) document.getElementById('wd-n').value = String(o.k);
  setWdDays(o.days || [1, 2, 3, 4, 5]); calcWd();
  const rows = {}; document.querySelectorAll('#wd-rows .result-row, #wd-law .result-row').forEach(r => { const l = r.querySelector('.result-label,.result-total-label'), v = r.querySelector('.result-value,.result-total-value'); if (l && v) rows[l.textContent] = v.textContent; });
  return { shown: document.getElementById('wd-result').classList.contains('show'), main: document.getElementById('wd-main').textContent, sub: document.getElementById('wd-sub').textContent, rows,
    warn: document.getElementById('wd-warn').style.display !== 'none' ? document.getElementById('wd-warn').textContent : '' };
}, o);

// ① 공식 수치·고정 사례
let r = await set({ a: '2027-01-01', b: '2027-12-31' }); ok(num(r.main) === 246, '2027 주5일 246(월력요항 휴일 119)', r.main, 246);
r = await set({ a: '2026-01-01', b: '2026-12-31' }); ok(num(r.main) === 245, '2026 주5일 245(휴일 120)', r.main, 245);
r = await set({ a: '2026-01-02', b: '2026-12-31' });
ok(num(r.main) === 245 && r.rows['달력 일수 (양 끝 포함)'] === '364일' && r.rows['재직기간'] === '11개월 30일', '2026.1.2~12.31', [r.main, r.rows['달력 일수 (양 끝 포함)'], r.rows['재직기간']], [245, '364일', '11개월 30일']);
ok(/1일 부족/.test(r.rows['퇴직금 계속근로 1년']) && /2027\.1\.1/.test(r.rows['1년이 되려면 마지막 근무일']), '퇴직금 1일 부족', r.rows, '1일 부족·2027.1.1');
ok(r.rows['기준기간 (이직 전 18개월)'].startsWith('2026.1.2'), '입사가 18개월 안이면 기준기간은 입사일부터', r.rows['기준기간 (이직 전 18개월)'], '2026.1.2');
r = await set({ a: '2024-01-02', b: '2026-12-31' }); ok(r.rows['기준기간 (이직 전 18개월)'].startsWith('2025.7.1'), '18개월 기준기간 시작 2025.7.1', r.rows['기준기간 (이직 전 18개월)'], '2025.7.1');
r = await set({ a: '2026-01-02', b: '2027-01-01' }); ok(/충족/.test(r.rows['퇴직금 계속근로 1년']) && r.rows['재직기간'] === '1년', '퇴직금 1년 충족(휴무일 1/1까지, 질의회시 68면)', r.rows, '충족·1년');
r = await set({ a: '2024-02-29', b: '2025-02-28' }); ok(/충족/.test(r.rows['퇴직금 계속근로 1년']), '윤일 입사 2/28까지 1년(민법 제160조③)', r.rows['퇴직금 계속근로 1년'], '충족');
r = await set({ a: '2024-02-29', b: '2025-02-27' }); ok(/1일 부족/.test(r.rows['퇴직금 계속근로 1년']), '윤일 입사 2/27은 1일 부족', r.rows['퇴직금 계속근로 1년'], '1일 부족');
r = await set({ a: '2026-03-02', b: '2026-12-31' }); ok(/2026\.9\.27\(일\)/.test(r.rows['입사 후 180일이 되는 날 (추정)']), '3/2 입사 180일 = 9/27(1주 6일)', r.rows['입사 후 180일이 되는 날 (추정)'], '2026.9.27(일)');
// 재직기간 경계(민법 제160조③: 해당일이 없으면 그달 말일 만료) - 12/24 재검증 지적
for (const [a, b, e] of [['2024-02-29', '2025-02-28', '1년'], ['2024-02-29', '2025-02-27', '11개월 30일'], ['2027-01-31', '2027-02-27', '28일'], ['2027-01-31', '2027-02-28', '1개월'], ['2027-03-31', '2027-04-29', '30일'], ['2027-03-31', '2027-04-30', '1개월'], ['2026-01-02', '2027-01-01', '1년']]) {
  r = await set({ a, b }); ok(r.rows['재직기간'] === e, `재직기간 ${a}~${b}`, r.rows['재직기간'], e);
}
r = await set({ a: '2026-03-03', b: '2026-12-31' }); ok(/2026\.9\.28\(월\)/.test(r.rows['입사 후 180일이 되는 날 (추정)']), '3/3 입사 180일 = 9/28', r.rows['입사 후 180일이 되는 날 (추정)'], '2026.9.28(월)');
r = await set({ a: '2024-01-02', b: '2026-08-30' }); ok(r.rows['기준기간 (이직 전 18개월)'].startsWith('2025.3.1'), '기준기간 월말 경계', r.rows['기준기간 (이직 전 18개월)'], '2025.3.1');
r = await set({ mode: 'after', a: '2027-02-05', k: 1 }); ok(/2027\.2\.10\(수\)/.test(r.main), '2027.2.5 다음 근무일 = 2/10(설 연휴·대체)', r.main, '2027.2.10(수)');
r = await set({ mode: 'after', a: '2027-02-05', k: 1, incl: true }); ok(/2027\.2\.5\(금\)/.test(r.main), '시작일 포함 1일째 = 2/5', r.main, '2027.2.5(금)');
r = await set({ a: '2027-05-01', b: '2027-05-31', hol: false }); ok(num(r.main) === 21, '공휴일 끄면 2027.5 평일 21', r.main, 21);
r = await set({ a: '2020-01-01', b: '2020-12-31' }); ok(/2023~2027년만/.test(r.warn) && r.shown, '범위 밖 안내', r.warn, '안내');
r = await set({ a: '2027-03-01', b: '2027-02-01' }); ok(!r.shown && /앞입니다/.test(r.warn), '종료일이 앞이면 막기', r, '막기');

// ② 무작위 기간·요일·공휴일 설정 비교
const DAYSETS = [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 5, 6], [1, 3, 5], [0, 6], [2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 5]];
let seed = 12345; const rnd = (k) => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed % k; };
const base = D('2022-06-01');
for (let i = 0; i < 160; i++) {
  const a = iso(new Date(base.getFullYear(), base.getMonth(), base.getDate() + rnd(2100)));
  const b = iso(new Date(D(a).getFullYear(), D(a).getMonth(), D(a).getDate() + rnd(900)));
  const days = DAYSETS[rnd(DAYSETS.length)], hol = rnd(4) !== 0;
  r = await set({ a, b, days, hol });
  const w = countWork(a, b, days, hol), p = paidCount(ws18(b) > a ? ws18(b) : a, b, days);
  ok(num(r.main) === w, `근무일 ${a}~${b} [${days}] 공휴일${hol}`, r.main, w);
  ok(Number((r.rows['피보험 단위기간 추정'] || '').replace(/,/g, '').match(/\d+/)?.[0]) === p, `피보험 ${a}~${b} [${days}]`, r.rows['피보험 단위기간 추정'], p);
  const cal = Math.round((D(b) - D(a)) / 864e5) + 1;
  ok(r.rows['달력 일수 (양 끝 포함)'] === cal.toLocaleString('ko-KR') + '일', `달력 ${a}~${b}`, r.rows['달력 일수 (양 끝 포함)'], cal);
  if (i % 4 === 0) {
    const k = 1 + rnd(260), incl = rnd(2) === 0;
    r = await set({ mode: 'after', a, k, days, hol, incl });
    const e = nthWork(a, k, days, hol, incl).split('-').map(Number);
    ok(r.main.startsWith(`${e[0]}.${e[1]}.${e[2]}(`), `N근무일 ${a} +${k} 포함${incl}`, r.main, e.join('.'));
  }
}
console.log('비교', n, '건, 실패', fail, '| 페이지 오류', errs.length ? errs : '없음');
await browser.close();
process.exit(fail || errs.length ? 1 : 0);
