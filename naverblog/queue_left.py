#!/usr/bin/env python3
"""제이퍼 네이버 큐 남은 칸 세기 + 다음 칸·g번호 (폼다 queue_left.py 복제, 12/10).

사용: python3 queue_left.py
- ~/jptcalc/naverblog-queue.md의 마지막 배정 표("| # | 날짜 |" 머리줄)에서 날짜 행을 읽는다.
- 마지막으로 쓴 글 = ~/jptcalc/naverblog/<MMDD>_<gNNN>/ 폴더 중 가장 늦은 것.
  폴더가 없으면 웹 클로드로 쓴 마지막 예약(MANUAL_LAST)을 기준으로 한다.
- 3개 이하로 남으면 "알림 필요"를 찍고 종료 코드 2.
"""
import pathlib, re, sys

# 12/10 기준 웹 클로드로 쓴 예약이 12/21 g272(성과급 세금)까지 있다(Aside 예약 목록 확인)
MANUAL_LAST = ('1221', 272)
Q = pathlib.Path.home() / 'jptcalc/naverblog-queue.md'
N = pathlib.Path.home() / 'jptcalc/naverblog'
lines = Q.read_text().split('\n')
head = max(i for i, l in enumerate(lines) if re.match(r'^\| # \| 날짜 \|', l))
rows = []
for l in lines[head + 2:]:
    m = re.match(r'^\| \[[ x]\] (\w+)[^|]*\| (\d{1,2})/(\d{1,2}) ?\S* \| ([^|]+)\| ([^|]+)\| ([^|]+)\|', l)
    if not m:
        if rows and not l.startswith('|'):
            break
        continue
    rows.append((m.group(1), int(m.group(2)), int(m.group(3)), m.group(4).strip(), m.group(5).strip(), m.group(6).strip()))
done = sorted((p.name[:4], int(p.name[6:])) for p in N.iterdir() if p.is_dir() and re.match(r'^\d{4}_g\d+$', p.name))
last, last_g = max(done + [MANUAL_LAST], key=lambda x: x[1])
key = lambda mo, dd: f'{mo:02d}{dd:02d}'
# 12월 → 1월로 넘어가는 큐도 표 순서대로 센다
idx = next((i for i, r in enumerate(rows) if key(r[1], r[2]) == last), None)
left = rows[idx + 1:] if idx is not None else [r for r in rows if key(r[1], r[2]) > last]
print(f'마지막으로 쓴 글: {last[:2]}/{last[2:]} g{last_g} · 큐 남은 칸 {len(left)}개')
for i, (no, mo, dd, cat, title, calc) in enumerate(left):
    print(f'  {"→" if i == 0 else " "} {no} {mo}/{dd} g{last_g + 1 + i} | {cat} | {title} | {calc}')
if len(left) <= 3:
    print('알림 필요: 큐가 3개 이하로 남음, 작성 전에 사용자에게 먼저 알린다')
    sys.exit(2)
