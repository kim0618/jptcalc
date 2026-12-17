#!/usr/bin/env python3
"""[제이퍼, 폼다 preview_reserved.py 복제 12/10] 예약된 글을 편집기에서 꺼내 실제 화면처럼 그려 본다(Aside 스크린샷이 안 되므로).

사용: python3 preview_reserved.py <글 폴더>
출력: <글 폴더>/preview/pv0.png ~ (900px 폭, 1400px씩 잘라서)  → Read로 직접 본다.
"""
import json, pathlib, re, subprocess, sys, urllib.request

d = pathlib.Path(sys.argv[1]).resolve()
meta = json.loads((d / 'meta.json').read_text())
y, m, dd = meta['date'].split('-')
when = f"{y}.{m}.{dd} {meta.get('time', '09:00')}"
ASIDE = sorted(pathlib.Path('/mnt/c/Users/jinsung/AppData/Local/Aside/CLI/versions/win-x64').glob('*/aside.exe'))[-1]
js = """
const p = await openTab('https://blog.naver.com/jptcalc?Redirect=Write&');
await p.waitForTimeout(8000);
const fl = p.frameLocator('#mainFrame');
{ const wf = p.frames().find(f => /PostWriteForm/.test(f.url())); if (!wf || !/blogId=jptcalc/.test(wf.url()) || !(await fl.locator('.se-documentTitle').count())) throw new Error('제이퍼(jptcalc) 글쓰기 화면이 안 열림: Aside 네이버 로그인 계정 확인 필요'); }
const cancel = fl.locator('.se-popup-button-cancel');
if (await cancel.count()) await cancel.first().click();
await fl.locator('button[class*=reserve_btn]').first().click();
await p.waitForTimeout(1500);
console.log('LIST<<' + JSON.stringify(await fl.locator('li[class*=item__]').evaluateAll(es => es.map(e => e.innerText.replace(/\\s+/g, ' ').trim()).filter(t => /20\\d\\d\\./.test(t)))) + '>>LIST');
const it = fl.locator('li[class*=item__]').filter({ hasText: WHEN });
console.log('N<<' + await it.count() + '>>N');
await it.first().locator('button[class*=article_button]').evaluate(b => b.click());
await p.waitForTimeout(6000);
const imgs = fl.locator('.se-component.se-image img');
for (let i = 0; i < await imgs.count(); i++) { await imgs.nth(i).scrollIntoViewIfNeeded().catch(()=>{}); await p.waitForTimeout(1200); }
const r = await fl.locator('body').evaluate(() => {
  const root = document.querySelector('.se-content') || document.querySelector('.se-container');
  return { css: [...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.href),
           styles: [...document.querySelectorAll('style')].map(s => s.textContent).join('\\n'),
           title: (document.querySelector('.se-documentTitle') || {}).innerText || '',
           img: [...document.querySelectorAll('.se-component.se-image img')].map(i => i.getAttribute('data-lazy-src') || i.currentSrc || i.src),
           html: root.outerHTML };
});
console.log('DUMP<<' + JSON.stringify(r) + '>>DUMP');
""".replace('WHEN', json.dumps(when))
win = pathlib.Path('/mnt/c/Users/jinsung/aside_tmp'); win.mkdir(exist_ok=True)
(win / 'preview_dump.js').write_text(js)
out = subprocess.run([str(ASIDE), 'repl', '--profile', 'e137c914-2d24-4870-a66e-c414c5b223f5', '--agent', 'claude-code', '--title', '예약 글 미리보기', '--file', r'C:\Users\jinsung\aside_tmp\preview_dump.js'],
                     cwd='/mnt/c/Users/jinsung', capture_output=True, text=True, timeout=240).stdout
n = re.search(r'N<<(\d+)>>N', out)
if not n or n.group(1) != '1':
    sys.exit(f'예약 목록에서 {when} 글을 하나로 찾지 못함: {n and n.group(1)}')
r = json.loads(re.search(r'DUMP<<(.*)>>DUMP', out, re.S).group(1))

# 12/10 추가: 원고·예약본 자동 대조(제목, 본문 줄, 캡처 수, 링크, 예약 목록 날짜 중복)
import html as _h
probs = []
lst = json.loads(re.search(r'LIST<<(.*?)>>LIST', out, re.S).group(1))
dates = [m.group(0) for t in lst if (m := re.search(r'20\d\d\.\d\d\.\d\d \d\d:\d\d', t))]
dup = sorted({x for x in dates if dates.count(x) > 1})
if dup: probs.append(f'예약 목록 날짜 중복 {dup}')
if r['title'].strip() != meta['title']: probs.append(f'제목 다름: 예약본 "{r["title"].strip()}"')
CAP = r'^-{3,}\s*(?:여기에\s*)?\[?\s*캡처\s*(\d+)'
body = (d / 'body.txt').read_text().split('\n')
want = [l.strip() for l in body if l.strip() and not re.match(CAP, l.strip())]
paras = re.findall(r'<p[^>]*class="[^"]*se-text-paragraph[^"]*"[^>]*>(.*?)</p>', r['html'], re.S)
# 자리표시(se-placeholder: "사진 설명을 입력하세요." 등)는 발행 화면에 안 나오므로 뺀다
got = [_h.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span[^>]*se-placeholder[^>]*>.*?</span>', '', x, flags=re.S))).replace('\u200b', '').strip() for x in paras]
got = [g for g in got if g]
if got and got[0] == r['title'].strip(): got = got[1:]  # 문서 제목 칸도 se-text-paragraph라 뺀다
miss = [w for w in want if w not in got]; extra = [g for g in got if g not in want]
if miss: probs.append(f'원고에만 있는 줄 {len(miss)}개: {miss[:3]}')
if extra: probs.append(f'예약본에만 있는 줄 {len(extra)}개: {extra[:3]}')
ncap = sum(1 for l in body if re.match(CAP, l.strip()))
if len(r['img']) != ncap: probs.append(f'이미지 {len(r["img"])}개 ≠ 원고 캡처 {ncap}개')
for u in re.findall(r'https?://\S+', '\n'.join(body)):
    if u.replace('&', '&amp;') not in r['html'] and u not in r['html']: probs.append(f'링크 없음 {u}')
print('예약 목록', len(lst), '건 |', '대조 OK' if not probs else '대조 실패', f'| 원고 {len(want)}줄 · 예약본 {len(got)}줄')
for x in probs: print(' -', x)
pv = d / 'preview'; pv.mkdir(exist_ok=True)
for f in pv.glob('*'): f.unlink()
html = r['html']
for i, u in enumerate(r['img']):
    data = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://blog.naver.com/'}), timeout=30).read()
    (pv / f'img{i}.png').write_bytes(data)
    html = html.replace(u.replace('&', '&amp;'), f'img{i}.png').replace(u, f'img{i}.png')
html = re.sub(r'(<img[^>]*?)\sdata-lazy-src="[^"]*"', r'\1', html)
# 편집기는 글자 크기를 se-fs15, 발행 뷰어 CSS는 se-fs-fs15로 쓴다(12/10 제이퍼에서 11px로 그려져 발견)
html = re.sub(r'\bse-fs(\d+)\b', r'se-fs-fs\1', html)
# 독자 화면과 같게: 최근 발행 글(PostView)의 뷰어 CSS로 그린다
rss = urllib.request.urlopen('https://rss.blog.naver.com/jptcalc.xml', timeout=30).read().decode()
log_no = re.search(r'jptcalc/(\d{9,})', rss).group(1)
pvh = urllib.request.urlopen(urllib.request.Request(f'https://blog.naver.com/PostView.naver?blogId=jptcalc&logNo={log_no}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
css = [c for c in re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', pvh) + re.findall(r'<link[^>]+href="([^"]+)"[^>]+rel="stylesheet"', pvh) if 'se.viewer' in c or 'PostView' in c]
if not any('se.viewer' in c for c in css):
    sys.exit('뷰어 CSS를 찾지 못함')
hide = '''.se-component-edge-button,.se-drop-indicator>[class*=toolbar],.__se-toolbar-slot,[class*=placeholder],
 .se-image-represent, .se-module-image-ai, .se-section-oglink button, button, .se-set-ai-mark-button-wrapper, .se-module-text:has(> .se-text-paragraph > span > .se-placeholder) {display:none!important}
 .se-placeholder,.se-component.se-documentTitle{display:none!important} .se-text-paragraph{min-height:1.8em}
 body{background:#fff;margin:0;padding:24px 0} .se-main-container{width:693px;margin:0 auto}'''
page = ('<!doctype html><html><head><meta charset="utf-8">' + ''.join(f'<link rel="stylesheet" href="{c}">' for c in dict.fromkeys(css))
        + f'<style>{hide}</style></head><body><div class="se-viewer se-theme-default" lang="ko-KR"><div class="se-main-container">'
        + f'<h2 style="font:700 26px sans-serif;margin:0 0 24px">{r["title"]}</h2>' + html + '</div></div></body></html>')
(pv / 'preview.html').write_text(page)
node = f"""
const {{ chromium }} = await import('/home/tjd618/.claude/tools/calc-runner/node_modules/playwright/index.mjs');
const b = await chromium.launch({{ executablePath: process.env.HOME + '/.cache/ms-playwright/chromium-1223/chrome-linux64/chrome', args: ['--no-sandbox', '--allow-file-access-from-files'] }});
const p = await b.newPage({{ viewport: {{ width: 900, height: 1400 }} }});
await p.goto('file://{pv}/preview.html', {{ waitUntil: 'networkidle' }});
await p.waitForTimeout(1500);
const H = await p.evaluate(() => document.body.scrollHeight);
for (let y = 0, i = 0; y < H; y += 1400, i++) await p.screenshot({{ path: '{pv}/pv' + i + '.png', fullPage: true, clip: {{ x: 0, y, width: 900, height: Math.min(1400, H - y) }} }});
console.log(H);
await b.close();
"""
(pv / 'render.mjs').write_text(node)
h = subprocess.run(['node', str(pv / 'render.mjs')], capture_output=True, text=True, timeout=120,
                   env={**__import__('os').environ, 'LD_LIBRARY_PATH': str(pathlib.Path.home() / '.local/emulib')})
if h.returncode: sys.exit(h.stderr[-500:])
if probs: print('※ 위 대조 실패를 먼저 고칠 것')
print('제목', r['title'], '| 이미지', len(r['img']), '| 높이', h.stdout.strip(), '|', ' '.join(sorted(p.name for p in pv.glob('pv*.png'))))
