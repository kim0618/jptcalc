#!/usr/bin/env python3
"""2026-12-01 텐핑 2차(애드팟 심사 기다리는 동안): 숨고 14곳 → 서경석의 이사방, 자동차 5곳 → 넥센타이어렌탈.
링크는 cpa\\tenping_links2.md(크롬 발급) 값을 LINKS에 넣는다. 애드팟 통과 후 모두이사·넥센(애드팟)으로 바꿀 때 이 파일의 LINKS·문구만 바꿔 다시 돌린다."""
import os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(T)); sys.path.insert(0, T)
from set_aff import replace, banner_html
from move_aff import move
from convert_calc import I
LINKS = {}   # 이름 → URL (아래 main에서 tenping_links2.md를 읽어 채움)
CPA = '※ 신청 시 제이퍼 계산기가 텐핑을 통해 수수료를 받습니다.'
ISABANG = dict(title='포장이사 견적 비교', desc='서경석의 이사방 · 무료 방문견적', cta='견적 신청하기', disc=CPA, icon='house')
NEXEN = dict(title='타이어 교체 전 렌탈 상담', desc='넥센타이어렌탈 · 4본 렌탈 상담', cta='상담 신청하기', disc=CPA, icon='car')
# 페이지 → 링크 이름
ISA_CALC = {'acquisition': 'jptcalc-취득세', 'brokerage': 'jptcalc-중개수수료', 'conversion': 'jptcalc-전월세전환', 'joint': 'jptcalc-공동명의',
            'capital-gains': 'jptcalc-양도세', 'registry': 'jptcalc-등기비용', 'rental': 'jptcalc-임대수익'}
ISA_BLOG = {'acquisition-tax-2026': 'blog-취득세2026', 'capital-gains-tax': 'blog-양도세', 'jeonse-vs-wolse': 'blog-전세월세',
            'property-purchase-costs-guide': 'blog-집살때비용', 'realestate-agent-fee': 'blog-중개수수료', 'registry-cost-guide': 'blog-등기비용', 'self-registry-guide': 'blog-셀프등기'}
NEX_CALC = {'used-car-tax': 'jptcalc-중고차취득세', 'fuel-cost': 'jptcalc-유류비', 'auto-tax': 'jptcalc-자동차세'}
NEX_BLOG = {'car-depreciation-guide': ('blog-감가상각', '새 차는 사는 순간 손해가 없다'), 'fuel-cost-guide': ('blog-유류비', '출퇴근 거리별 한 달 유류비')}

def rw(p, fn):
    p = os.path.join(SITE, p); s = open(p, encoding='utf-8').read(); t = fn(s)
    if t != s: open(p, 'w', encoding='utf-8').write(t)
    return t != s

def isabang():
    for slug, name in ISA_CALC.items():   # 부동산 계산기는 생성기 없는 직접 수정 대상(공개본만)
        sp = dict(ISABANG, href=LINKS[name], icon_svg=I('house'))
        def f(s):
            assert 'm=soomgo' in s or 'iryan.kr' in s, slug
            t, n = replace(s, sp, count=1); assert n == 1, (slug, n); return t
        print('이사방 계산기', slug, rw(f'calc/realestate/{slug}/index.html', f))
    for slug, name in ISA_BLOG.items():   # 블로그는 중간·끝 배너 2개 모두
        sp = {k: v for k, v in ISABANG.items() if k != 'icon'}; sp['href'] = LINKS[name]
        for p in (f'design/blog-source/posts/{slug}.html', f'blog/posts/{slug}.html'):
            def f(s):
                t, n = replace(s, sp); assert n >= 1, (p, n); return t
            print('이사방 글', p, rw(p, f))

def nexen():
    for slug, name in NEX_CALC.items():
        sp = dict(NEXEN, href=LINKS[name])
        def orig(s):
            if '<a class="affiliate-banner"' in s: return replace(s, sp, count=1)[0]
            i = s.index('<div class="adfit-slot"'); return s[:i] + banner_html(sp) + '\n\n  ' + s[i:]
        print('넥센 원본', slug, rw(f'design/tools/orig/auto/{slug}.html', orig))
        def pub(s):
            if 'class="ds-aff"' in s: return replace(s, dict(sp, icon_svg=I('car')), count=1)[0]
            i = s.index('<div class="ds-calc-flow">') + len('<div class="ds-calc-flow">')
            s = s[:i] + '\n  ' + banner_html(sp, I('car')) + s[i:]
            t, r = move(s); assert r == 'ok', r; return t
        print('넥센 계산기', slug, rw(f'calc/auto/{slug}/index.html', pub))
    for slug, (name, h2) in NEX_BLOG.items():
        sp = {k: v for k, v in NEXEN.items() if k != 'icon'}; sp['href'] = LINKS[name]
        for p in (f'design/blog-source/posts/{slug}.html', f'blog/posts/{slug}.html'):
            def f(s):
                if '<a class="affiliate-banner"' in s: return replace(s, sp)[0]
                m = re.search(r'[ \t]*<h2[^>]*>' + re.escape(h2), s); assert m, (p, h2)
                assert 'adfit-slot' not in s[max(0, m.start() - 600):m.start()], p
                return s[:m.start()] + '    <div class="ds-aff">\n' + banner_html(sp) + '\n</div>\n\n' + s[m.start():]
            print('넥센 글', p, rw(p, f))

if __name__ == '__main__':
    md = open('/mnt/c/Users/jinsung/Downloads/claude-chrome/cpa/tenping_links2.md', encoding='utf-8').read()
    for name, url in re.findall(r'\|\s*((?:jptcalc|blog)-[^|\s]+)\s*\|\s*(https://iryan\.kr/[A-Za-z0-9]+)', md): LINKS.setdefault(name.strip(), url)
    print('읽은 링크', len(LINKS))
    isabang(); nexen()
