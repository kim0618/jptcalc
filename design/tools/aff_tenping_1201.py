#!/usr/bin/env python3
"""2026-12-01 텐핑 1차 적용: 카바(자동차 할부·자동차 취득세·전기차 보조금, 올크레딧 교체) + 아쿠아 사주(음력 변환기·음력 글 신규).
링크는 사용자가 텐핑에서 발급한 주소로 LINKS를 채운다. 'TENPING-LINK-NEEDED'가 남아 있으면 배포 금지."""
import os, sys, re
T = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(T)); sys.path.insert(0, T)
from set_aff import replace, banner_html
from move_aff import move
from convert_calc import I
LINKS = {
    'kaba-auto-loan': 'https://iryan.kr/t8hg0ksvec',
    'kaba-acquisition-tax': 'https://iryan.kr/t8hg0ksved',
    'kaba-ev-subsidy': 'https://iryan.kr/t8hg0ksnol',
    'aqua-calc': 'https://iryan.kr/t8hg0ksnok',
    'aqua-blog': 'https://iryan.kr/t8hg0ksfy2',
}
CPA = '※ 신청 시 제이퍼 계산기가 텐핑을 통해 수수료를 받습니다.'
CPS = '※ 구매 시 제이퍼 계산기가 텐핑을 통해 수수료를 받습니다.'
KABA_DESC = '카바딜러 · 딜러별 무료 견적'
CARS = {
    'auto-loan': dict(href=LINKS['kaba-auto-loan'], title='할부 전에 딜러 견적 비교', desc=KABA_DESC, cta='딜러 견적 비교하기 ↗', disc=CPA, icon='car', icon_svg=I('car')),
    'acquisition-tax': dict(href=LINKS['kaba-acquisition-tax'], title='신차 딜러 견적 비교', desc=KABA_DESC, cta='딜러 견적 비교하기 ↗', disc=CPA, icon='car', icon_svg=I('car')),
    'ev-subsidy': dict(href=LINKS['kaba-ev-subsidy'], title='전기차 딜러 견적 비교', desc=KABA_DESC, cta='딜러 견적 비교하기 ↗', disc=CPA, icon='car', icon_svg=I('car')),
}
AQUA_CALC = dict(href=LINKS['aqua-calc'], title='음력 생일로 사주 풀이 보기', desc='아쿠아 사주 · 유료 풀이 포함', cta='사주 보러 가기 ↗', disc=CPS, icon='sparkles', icon_svg=I('sparkles'))
AQUA_BLOG = {k: v for k, v in dict(AQUA_CALC, href=LINKS['aqua-blog']).items() if k not in ('icon', 'icon_svg')}

def rw(p, fn):
    p = os.path.join(SITE, p); s = open(p, encoding='utf-8').read(); t = fn(s)
    if t != s: open(p, 'w', encoding='utf-8').write(t)
    return t != s

def car(slug):
    sp = CARS[slug]
    for p in (f'design/tools/orig/auto/{slug}.html', f'calc/auto/{slug}/index.html'):
        def f(s):
            t, n = replace(s, sp, count=1); assert n == 1, (p, n); return t
        print('카바', p, rw(p, f))

def lunar_calc():
    def orig(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_CALC, count=1)[0]
        i = s.index('<div class="adfit-slot"'); return s[:i] + banner_html(AQUA_CALC) + '\n\n  ' + s[i:]
    print('사주 원본', rw('design/tools/orig/tools/lunar-calendar.html', orig))
    def pub(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_CALC, count=1)[0]
        i = s.index('<div class="ds-calc-flow">') + len('<div class="ds-calc-flow">')
        s = s[:i] + '\n  ' + banner_html(AQUA_CALC, I('sparkles')) + s[i:]
        t, r = move(s); assert r == 'ok', r; return t
    print('사주 계산기', rw('calc/tools/lunar-calendar/index.html', pub))

def lunar_blog():
    def f(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_BLOG, count=1)[0]
        m = re.search(r'[ \t]*<h2[^>]*>간지와 띠', s); assert m
        return s[:m.start()] + '<div class="ds-aff">\n' + banner_html(AQUA_BLOG) + '\n</div>\n\n    ' + s[m.start():]
    for p in ('design/blog-source/posts/lunar-calendar-guide.html', 'blog/posts/lunar-calendar-guide.html'):
        print('사주 글', p, rw(p, f))

if __name__ == '__main__':
    for c in CARS: car(c)
    lunar_calc(); lunar_blog()

# ── 12/1 추가: 만 나이 계산기·한국 나이 글에 아쿠아 사주(기본 링크, 음력 쪽 실적과 분리) ──
AQUA_AGE = dict(AQUA_CALC, href='https://iryan.kr/t8hg0j8xs1', title='생년월일로 사주 풀이 보기')
AQUA_AGE_BLOG = {k: v for k, v in AQUA_AGE.items() if k not in ('icon', 'icon_svg')}

def age_calc():
    def orig(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_AGE, count=1)[0]
        i = s.index('<div class="adfit-slot"'); return s[:i] + banner_html(AQUA_AGE) + '\n\n  ' + s[i:]
    print('사주 만나이 원본', rw('design/tools/orig/date/age.html', orig))
    def pub(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_AGE, count=1)[0]
        i = s.index('<div class="ds-calc-flow">') + len('<div class="ds-calc-flow">')
        s = s[:i] + '\n  ' + banner_html(AQUA_AGE, I('sparkles')) + s[i:]
        t, r = move(s); assert r == 'ok', r; return t
    print('사주 만나이 계산기', rw('calc/date/age/index.html', pub))

def age_blog():
    def f(s):
        if '<a class="affiliate-banner"' in s: return replace(s, AQUA_AGE_BLOG, count=1)[0]
        m = re.search(r'[ \t]*<h2[^>]*>내 띠는 어떻게 계산하는가', s); assert m
        assert 'adfit-slot' not in s[max(0, m.start() - 600):m.start()]
        return s[:m.start()] + '    <div class="ds-aff">\n' + banner_html(AQUA_AGE_BLOG) + '\n</div>\n\n' + s[m.start():]
    for p in ('design/blog-source/posts/korean-age-system.html', 'blog/posts/korean-age-system.html'):
        print('사주 한국나이 글', p, rw(p, f))
