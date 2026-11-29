// 나이스 생기부 글자수 계산기 검증(2026-11-27). 로컬 서버(serve.py 4000)가 떠 있어야 한다.
// 사용: PW_EXEC=<chromium chrome> node design/tools/test_neis_byte.mjs
// 기대값은 계산기 코드와 무관하게 여기서 따로 센다(Node Buffer의 UTF-8 길이, 줄바꿈은 \n 1개로 정규화).
import { createRequire } from 'module';
const require = createRequire('/home/tjd618/.claude/tools/calc-runner/');
const { openBrowser } = await import('/home/tjd618/.claude/tools/calc-runner/lib/browser.mjs');
const { browser, ctx } = await openBrowser();
const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
await page.goto('http://127.0.0.1:4000/calc/tools/neis-byte/', { waitUntil: 'load' });
const exp = (t) => Buffer.byteLength(t.replace(/\r\n?/g, '\n'), 'utf8');
const han = (n) => '가'.repeat(n);
const cases = [
  ['한글 1자', '가', 3], ['영문 1자', 'a', 1], ['숫자 1자', '7', 1], ['띄어쓰기 1개', ' ', 1], ['줄바꿈 1개', '가\n나', 7],
  ['윈도우 줄바꿈(CRLF)', '가\r\n나', 7], ['마침표·쉼표', '가,나.', 8], ['한글 500자 = 1,500Byte', han(500), 1500],
  ['한글 499자 + 영문 2자', han(499) + 'ab', 1499], ['한글 500자 + 영문 1자', han(500) + 'a', 1501],
  ['한글 300자 = 900Byte', han(300), 900], ['가운뎃점(규정 없음, UTF-8 2Byte)', '가·나', 8], ['한자(규정 없음, 3Byte)', '學', 3],
  ['곡선 따옴표(규정 없음, 3Byte)', '“가”', 9], ['혼합 문장', 'AI 윤리 토론(3회)에 참여하여 데이터 편향 사례 2건을 조사함.', null],
  ['두 문단', '수업 태도가 성실하고 질문이 구체적임.\n모둠 활동에서 자료 조사를 맡아 근거를 제시함.', null],
];
let fail = 0;
const run = async (text) => {
  await page.fill('#nb-text', text); await page.evaluate(() => calcNb());
  return page.evaluate(() => ({ main: document.getElementById('nb-main').textContent, sub: document.getElementById('nb-sub').textContent, label: document.getElementById('nb-label').textContent, over: document.getElementById('nb-over').style.display !== 'none' ? document.getElementById('nb-over').textContent : '', other: document.getElementById('nb-other').style.display !== 'none', shown: document.getElementById('nb-result').classList.contains('show'), live: document.getElementById('nb-live').textContent }));
};
for (const [name, text, want] of cases) {
  const w = want ?? exp(text); if (want != null && want !== exp(text)) { console.log('기대값 불일치(테스트 자체 오류)', name, want, exp(text)); fail++; }
  const r = await run(text); const got = parseInt(r.main.replace(/[^0-9]/g, ''), 10);
  const ok = got === w; if (!ok) fail++;
  console.log(ok ? 'ok ' : 'FAIL', name, '기대', w, '결과', got);
}
// 항목 한도·초과 판정(고등학교 기본 항목 = 자율·자치활동 500자)
let r = await run(han(500)); console.log('500자 정확히:', r.label, '|', r.sub, '| 초과표시', !!r.over); if (r.over || !/남은 분량 0Byte/.test(r.sub)) fail++;
r = await run(han(500) + 'a'); console.log('1Byte 초과:', r.sub, '|', r.over.slice(0, 60)); if (!r.over || !/초과 1Byte/.test(r.sub) || !/501번째 글자부터/.test(r.over)) fail++;
// 행동특성 300자
await page.selectOption('#nb-item', 'behav'); r = await run(han(301)); console.log('행동특성 301자:', r.label, '|', r.sub); if (!/한도 900Byte/.test(r.label) || !/초과 3Byte/.test(r.sub)) fail++;
// 봉사 50자
await page.selectOption('#nb-item', 'vol'); r = await run(han(50)); console.log('봉사 50자:', r.label, '|', r.sub); if (!/한도 150Byte/.test(r.label)) fail++;
// 중학교 자유학기 1,000자
await page.click('#nb-school [data-school="mid"]'); await page.selectOption('#nb-item', 'free'); r = await run(han(10)); console.log('중 자유학기:', r.label); if (!/한도 3,000Byte/.test(r.label)) fail++;
// 초등 제한 없음
await page.click('#nb-school [data-school="elem"]'); await page.selectOption('#nb-item', 'behav'); r = await run(han(700)); console.log('초 행동특성:', r.label, '|', r.sub, '| 초과표시', !!r.over); if (r.over || !/제한이 없습니다/.test(r.sub)) fail++;
// 직접 입력
await page.selectOption('#nb-item', 'custom'); await page.fill('#nb-custom', '10'); r = await run(han(11)); console.log('직접 10자:', r.label, '|', r.sub); if (!/한도 30Byte/.test(r.label) || !/초과 3Byte/.test(r.sub)) fail++;
// 빈 입력이면 결과 숨김, 기타 문자 안내
r = await run(''); console.log('빈 입력 결과 숨김:', !r.shown); if (r.shown) fail++;
r = await run('가·나'); console.log('기타 문자 안내 표시:', r.other); if (!r.other) fail++;
// HTML 주입 방지
r = await run('<img src=x onerror=alert(1)>'.repeat(40) + han(400)); const inj = await page.evaluate(() => document.querySelectorAll('#nb-result img').length); console.log('태그 주입 0:', inj === 0); if (inj) fail++;
// 긴 글 속도
const t0 = Date.now(); await run(han(20000)); console.log('2만 자 계산', Date.now() - t0, 'ms');
console.log('JS 오류', errs, '| 실패', fail);
await browser.close(); process.exit(fail || errs.length ? 1 : 0);
