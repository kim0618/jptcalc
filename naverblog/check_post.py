#!/usr/bin/env python3
"""제이퍼 네이버 원고 예약 전 자동 검사(v7 규칙 + 캡처 대조). 하나라도 걸리면 종료 코드 1.
폼다 ~/formda/blog/naver/check_post.py를 제이퍼 형식으로 다시 쓴 것(12/10).

사용: python3 check_post.py <글 폴더>
검사:
  1. 메타: 카테고리 6개 중 하나, 날짜, 제목 26~30자·하이픈 1회·숫자·앞 12자 검색어(meta.keyword), 태그 8개·특수문자 없음
  2. 문자 규칙: em/en dash, 마크다운 볼드(**), 표(|), 이전 글 언급, 계산기 화면 묘사 말
  3. 링크: 상단·하단 UTM(naver_blog, campaign=gNNN, content=top/bottom) 각 1개, 이어서 링크 1개(UTM 없음),
     전체 4개 이하, 프리필(?값=) 금지, DueGuard·부모혜택 금지, 폼다는 utm_content=formda
  4. 캡처: 표시 번호 1..4 순서, capN.png·capN.txt 있음, caps.json 있음, PNG가 caps.json보다 새것
  5. 캡처 대조: 각 캡처 대표값(결과 칸 가장 큰 글씨 금액)이 본문에 있음, 캡처 바로 아래 첫 문장에 그 금액 반복 없음
  6. 분량: 공백 포함 2,400~3,100자(v7 목표 2,700~2,900, 최근 실제 글 2,500~2,800)
"""
import json, re, sys, pathlib

d = pathlib.Path(sys.argv[1])
body = (d / 'body.txt').read_text()
meta = json.loads((d / 'meta.json').read_text())
errs = []
CAP_RE = r'^-{3,}\s*(?:여기에\s*)?\[?\s*캡처\s*(\d+)'
CATS = ['1. 부동산 계산', '2. 세금·프리랜서', '3. 연봉·이직', '4. 금융·이자', '5. 생활 정보', '6. 노후·복지']

# 1. 메타
if meta.get('category') not in CATS:
    errs.append(f'카테고리 {meta.get("category")} (가능: {", ".join(CATS)})')
if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', meta.get('date', '')):
    errs.append('날짜 형식')
if not re.fullmatch(r'g\d{3}', meta.get('gno', '')):
    errs.append(f'gno 형식 {meta.get("gno")}')
t = meta.get('title', '')
if not 26 <= len(t) <= 30:
    errs.append(f'제목 길이 {len(t)}자 (26~30)')
if t.count('-') != 1:
    errs.append(f'제목 하이픈 {t.count("-")}개 (1개)')
if not re.search(r'\d', t):
    errs.append('제목에 숫자 없음')
kw = meta.get('keyword', '')
if not kw or kw.replace(' ', '') not in t[:12].replace(' ', '') and kw not in t[:14]:
    errs.append(f'제목 앞 12자에 검색어 "{kw}" 없음')
tags = meta.get('tags', [])
if len(tags) != 8:
    errs.append(f'태그 {len(tags)}개 (8개)')
for g in tags:
    if re.search(r'[^0-9A-Za-z가-힣]', g):
        errs.append(f'태그 특수문자·공백 "{g}"')
if body.count('[인용]') != body.count('[/인용]'):
    errs.append('인용구 표시 짝이 안 맞음')

# 2. 문자 규칙
for name, s in [('본문', body), ('제목', t)]:
    if re.search('[—–]', s):
        errs.append(f'{name}: em/en dash 있음')
if '**' in body:
    errs.append('마크다운 볼드(**) 있음')
if re.search(r'^\s*\|', body, re.M):
    errs.append('표(|) 있음')
for w in ['지난 글', '이전 글', '지난번 글', '전에 쓴 글', '어제 글', '지난주 글']:
    if w in body:
        errs.append(f'이전 글 언급 "{w}"')
for w in ['사이드바', '아이콘', '버튼을 누르', '버튼 위치', '초록색', '파란색', '빨간색', '왼쪽 칸', '오른쪽 칸']:
    if w in body:
        errs.append(f'계산기 화면 묘사 의심 "{w}"')

# 3. 링크
urls = re.findall(r'https?://\S+', body)
g = meta.get('gno', '')
calc = meta.get('calc', '')
top = [u for u in urls if 'utm_content=top' in u]
bot = [u for u in urls if 'utm_content=bottom' in u]
for nm, lst in [('상단', top), ('하단', bot)]:
    if len(lst) != 1:
        errs.append(f'{nm} CTA 링크 {len(lst)}개 (1개)')
    for u in lst:
        if f'utm_campaign={g}' not in u or 'utm_source=naver_blog' not in u:
            errs.append(f'{nm} UTM 이상 {u}')
        if calc and calc not in u:
            errs.append(f'{nm} 링크가 meta.calc({calc})와 다름: {u}')
nxt = [u for u in urls if 'jptcalc.kr' in u and 'utm_' not in u]
if len(nxt) != 1:
    errs.append(f'이어서 링크(UTM 없음) {len(nxt)}개 (1개)')
if '이어서 보면 좋은' not in body:
    errs.append('"이어서 보면 좋은 계산기/글" 줄 없음')
if len(urls) > 4:
    errs.append(f'링크 {len(urls)}개 (최대 4개)')
for u in urls:
    q = u.split('?', 1)[1] if '?' in u else ''
    if any(not k.startswith('utm_') for k in re.findall(r'([^&=]+)=', q)):
        errs.append(f'프리필 링크 금지: {u}')
    if re.search(r'dueguard|bumohyetaek', u, re.I):
        errs.append(f'폐기된 링크: {u}')
    if 'formda.kr' in u and 'utm_content=formda' not in u:
        errs.append(f'폼다 링크 UTM 이상: {u}')
    if 'jptcalc.kr' in u and not u.startswith('https://www.jptcalc.kr/'):
        errs.append(f'제이퍼 링크는 https://www.jptcalc.kr/ 로: {u}')

# 4. 캡처 파일
lines = body.split('\n')
marks = [(i, int(m.group(1))) for i, l in enumerate(lines) if (m := re.match(CAP_RE, l.strip()))]
nums = [n for _, n in marks]
if nums != [1, 2, 3, 4]:
    errs.append(f'캡처 표시 {nums} (1~4 순서대로 4개)')
spec = d / 'caps.json'
if not spec.exists():
    errs.append('caps.json 없음 (capture_calc.mjs 입력)')
else:
    sp = json.loads(spec.read_text())
    if calc and sp.get('calc') != calc:
        errs.append(f'caps.json calc {sp.get("calc")} ≠ meta.calc {calc}')
    if len(sp.get('caps', [])) != len(nums):
        errs.append(f'caps.json 캡처 {len(sp.get("caps", []))}개 ≠ 본문 표시 {len(nums)}개')
for n in nums:
    png, txt = d / f'cap{n}.png', d / f'cap{n}.txt'
    if not png.exists() or not txt.exists():
        errs.append(f'cap{n}.png/txt 없음: capture_calc.mjs 실행 필요')
        continue
    if spec.exists() and spec.stat().st_mtime > png.stat().st_mtime + 1:
        errs.append(f'caps.json이 cap{n}.png보다 새것: 다시 캡처 필요')
extra = {int(p.stem[3:]) for p in d.glob('cap*.png') if p.stem[3:].isdigit()} - set(nums)
if extra:
    errs.append(f'본문에 표시 없는 그림 {sorted(extra)}')


# 5. 캡처 결과와 본문 대조
def money_forms(s):
    """'29만 1,521원' / '291,521원' / '180,000원' 을 본문에서 찾을 여러 표기로."""
    s = s.strip()
    out = {s, s.replace(' ', '')}
    m = re.fullmatch(r'(?:(\d+)억\s*)?(?:([\d,]+)만\s*)?([\d,]+)?\s*원', s)
    if m:
        v = int(m.group(1) or 0) * 10**8 + int((m.group(2) or '0').replace(',', '')) * 10**4 + int((m.group(3) or '0').replace(',', ''))
        out.add(f'{v:,}원')
        if v % 10**4 == 0:
            man = v // 10**4
            out |= {f'{man:,}만원', f'{man}만원', f'{man:,}만 원'}
            if man >= 10**4:
                ok, rest = divmod(man, 10**4)
                out.add(f'{ok}억 {rest:,}만원' if rest else f'{ok}억원')
        elif v >= 10**4:
            man, won = divmod(v, 10**4)
            out |= {f'{man:,}만 {won:,}원', f'{man}만 {won:,}원'}
    return out


norm_body = body.replace(' ', '')
for idx, n in marks:
    txt = d / f'cap{n}.txt'
    if not txt.exists():
        continue
    raw = txt.read_text()
    hm = re.match(r'HEADLINE: (.*)', raw)
    src = hm.group(1) if hm else raw  # 대표값(가장 큰 글씨) 우선
    first = next((x for x in re.findall(r'(?:\d+억\s*)?(?:[\d,]+만\s*)?[\d,]+\s*원|\d+억\s*원|[\d,]+만\s*원', src)), None)
    if not first:
        continue  # 금액 아닌 결과(날짜·학점 등)는 재검증 에이전트가 본다
    forms = money_forms(first)
    if not any(f.replace(' ', '') in norm_body for f in forms):
        errs.append(f'cap{n} 결과 금액 {first} 가 본문에 없음 (표기 {sorted(forms)[:3]})')
    below = next((l for l in lines[idx + 1:] if l.strip()), '')
    # 캡처 화면의 모든 금액(감면·세부 줄 포함, 0원 제외)을 첫 문장과 대조(12/10 g273: 대표값만 보다가 '200만원' 반복을 놓침)
    allm = {x.strip() for x in re.findall(r'(?:\d+억\s*)?(?:[\d,]+만\s*)?[\d,]+\s*원|[\d,]+만\s*원', raw) if not re.fullmatch(r'0\s*원', x.strip())}
    hit = [m for m in sorted(allm) if any(f.replace(' ', '') in below.replace(' ', '') for f in money_forms(m))]
    if hit:
        errs.append(f'cap{n} 바로 아래 첫 문장이 화면 숫자 {", ".join(hit)} 반복: {below[:40]}')

# 6. 분량
plain = '\n'.join(l for l in lines if not re.match(CAP_RE, l.strip()) and l.strip() not in ('[인용]', '[/인용]'))
nchar = len(plain.replace('\n', ''))
if not 2400 <= nchar <= 3100:
    errs.append(f'분량 공백 포함 {nchar}자 (2,400~3,100)')
heads = [l for l in lines if l.startswith('■ ')]
if not 6 <= len(heads) <= 9:
    errs.append(f'■ 소제목 {len(heads)}개 (개념1+케이스4+비교1+알아둘 것1 = 7 전후)')

print('검사', 'OK' if not errs else '실패', f'| 공백 포함 {nchar}자, 소제목 {len(heads)}, 링크 {len(urls)}, 캡처 {nums}')
for e in errs:
    print(' -', e)
sys.exit(1 if errs else 0)
