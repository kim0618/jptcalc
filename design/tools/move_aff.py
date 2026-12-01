#!/usr/bin/env python3
"""계산기 제휴 배너를 결과 옆 '이어서 계산' 영역(.ds-calc-next) 안 <div class="ds-aff">로 옮긴다(2026-12-01 CPA 화면 조정).
모바일은 CSS order로 결과 바로 아래, PC는 오른쪽 칸 이어서 계산 카드 아래에 보인다. 이미 옮긴 페이지는 건너뛴다.
사용: python3 design/tools/move_aff.py [파일...]  (인자 없으면 calc/*/*/index.html 전부)"""
import re, sys, glob
BLOCK = re.compile(r'[ \t]*<a class="affiliate-banner".*?</a>\s*(?:<p class="affiliate-disclosure">.*?</p>)?\n?', re.S)

def move(s):
    if 'class="ds-aff"' in s: return s, 'skip(이미 옮김)'
    m = BLOCK.search(s)
    if not m: return s, 'skip(배너 없음)'
    n0 = s.find('<section class="ds-calc-next"')
    if n0 < 0: return s, 'FAIL(.ds-calc-next 없음)'
    if m.start() < n0: return s, 'FAIL(배너가 이어서 계산보다 앞)'
    blk = m.group(0).strip()
    blk = '\n'.join('      ' + ln.strip() for ln in blk.splitlines() if ln.strip())
    s = s[:m.start()] + s[m.end():]
    n1 = s.index('</section>', s.find('<section class="ds-calc-next"'))
    s = s[:n1].rstrip() + '\n      <div class="ds-aff">\n' + blk.replace('\n      ', '\n        ').replace('      <a', '        <a', 1) + '\n      </div>\n    ' + s[n1:]
    return s, 'ok'

if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob('calc/*/*/index.html'))
    for f in files:
        s = open(f, encoding='utf-8').read()
        t, r = move(s)
        if t != s: open(f, 'w', encoding='utf-8').write(t)
        if r != 'skip(배너 없음)': print(r, f)
