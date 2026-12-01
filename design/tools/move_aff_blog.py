#!/usr/bin/env python3
"""블로그 제휴 배너 위치 조정(2026-12-01 CPA 화면 조정). 원고(design/blog-source/posts)와 공개본(blog/posts)에 똑같이 적용해 build_blog를 다시 돌려도 같다.
1) 글 끝 배너를 <div class="ds-aff">로 감싼다(광고 표시·새 디자인)
2) 같은 배너를 본문 30% 지점에 가장 가까운 소제목(h2) 바로 앞에 하나 더 넣는다. 바로 앞이 애드핏 칸이면 한 칸 앞 소제목, 그것도 안 되면 다음 소제목.
이미 적용된 글은 건너뛴다. 사용: python3 design/tools/move_aff_blog.py [글 파일명...]  (인자 없으면 배너 있는 글 전부)"""
import re, sys, os, glob
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLOCK = re.compile(r'[ \t]*<a class="affiliate-banner".*?</a>\s*(?:<p class="affiliate-disclosure">.*?</p>)?', re.S)
H2 = re.compile(r'<h2[\s>]')

def pick(s, end_at):
    """끝 배너보다 앞 소제목 중 30% 지점에 가장 가까운 것(첫 소제목 제외). 바로 앞 600자 안에 애드핏 칸이 있으면 한 칸 앞, 안 되면 다음 것."""
    b0 = s.find('<h2'); hs = [m.start() for m in H2.finditer(s) if b0 <= m.start() < end_at]
    if len(hs) < 3: return None
    span = end_at - b0; cand = hs[1:]
    i = min(range(len(cand)), key=lambda k: abs((cand[k] - b0) / span - 0.3))
    ad = lambda k: 'adfit-slot' in s[max(0, cand[k] - 600):cand[k]]
    if ad(i):   # 바로 앞이 애드핏이면 한 칸 앞 소제목을 먼저, 그것도 안 되면 뒤로(2026-12-01: 뒤로만 밀면 등기비용 글이 7화면째까지 밀림)
        alt = [k for k in [i - 1] + list(range(i + 1, len(cand))) if 0 <= k < len(cand) and not ad(k)]
        return cand[alt[0]] if alt else None
    return cand[i]

def apply(s):
    if 'class="ds-aff"' in s: return s, 'skip(이미 적용)'
    m = BLOCK.search(s)
    if not m: return s, 'skip(배너 없음)'
    blk = '\n'.join(ln.strip() for ln in m.group(0).strip().splitlines())
    wrap = '<div class="ds-aff">\n' + blk + '\n</div>'
    at = pick(s, m.start())
    s = s[:m.start()] + wrap + s[m.end():]
    if at is None: return s, 'ok(끝만, 중간 자리 없음)'
    s = s[:at] + wrap + '\n\n' + s[at:]
    return s, 'ok'

if __name__ == '__main__':
    names = sys.argv[1:] or sorted(os.path.basename(f) for f in glob.glob(os.path.join(SITE, 'blog/posts/*.html')) if 'affiliate-banner' in open(f, encoding='utf-8').read())
    for n in names:
        rs = []
        for d in ('design/blog-source/posts', 'blog/posts'):
            p = os.path.join(SITE, d, n); s = open(p, encoding='utf-8').read(); t, r = apply(s)
            if t != s: open(p, 'w', encoding='utf-8').write(t)
            rs.append(r)
        print(n, ' / '.join(rs))
