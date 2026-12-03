#!/usr/bin/env python3
"""2026-12-03 애드팟 적용(사전심사 통과·휴대폰 인증 후). 링크는 cpa\\adpot_links_jptcalc.md(크롬 발급, 페이지마다 이름 붙인 홍보 URL).
1) 텐핑 이사방 14곳 → 애드팟 모두이사(f7S5, 18,600원·승인 95%)
2) 텐핑 넥센 5곳 → 애드팟 넥센타이어(o5g4, 18,000원·승인 97%, 30~65세)
3) 새 자리: 내신 등급 계산기+내신 글 2편 → 아이비에듀 무료수업체험(SsG5, 중1~고2 학생, 지역 한정)
4) 새 자리: 상속세 계산기+상속세 글 → 유품정리(Bn5i, 서울·경기·인천만)
5) 새 자리: 실업급여·이직 계산기+실업급여 글 → 자격증 50여종 무료수강(KnD4, 24세 이상)
광고주 규칙(캠페인 상세 원문, cpa\\adpot_approved.md): 모두이사 가격 명시·경쟁사 비교 금지, 원룸/용달 불가 / 넥센 '넥센타이어' 명시 필수,
'0원·무료·선착순·출장' 금지 / 자격증 제목에 광고주 브랜드 금지 / 모든 캠페인 광고 소재 사전검수(카톡 adpot633) 받은 뒤 배포.
사용: python3 -I design/tools/aff_adpot_1203.py  (다시 돌려도 같은 결과)"""
import os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(T)); sys.path.insert(0, T)
from set_aff import replace, banner_html
from move_aff import move
from move_aff_blog import apply as blog_apply
from convert_calc import I

LINKS = {}   # 이름 → 애드팟 홍보 URL (main에서 adpot_links_jptcalc.md를 읽어 채움)
CPA = '※ 신청 시 제이퍼 계산기가 애드팟을 통해 수수료를 받습니다.'
JOIN = '※ 가입 시 제이퍼 계산기가 애드팟을 통해 수수료를 받습니다.'
MOVE = dict(title='포장이사 무료 방문견적', desc='모두이사 · 원룸·용달 제외', cta='견적 신청하기', disc=CPA, icon='house')
NEXEN = dict(title='타이어 교체 전 렌탈 상담', desc='넥센타이어 렌탈 · 상담 신청', cta='상담 신청하기', disc=CPA, icon='car')
IBEDU = dict(title='중1~고2 무료 수업 체험', desc='아이비에듀 · 수도권·부산·울산·양산·김해', cta='체험 신청하기', disc=CPA, icon='book-open')
YUPUM = dict(title='유품정리 무료 상담', desc='유품정리 전문 업체 · 서울·경기·인천만 가능', cta='상담 신청하기', disc=CPA, icon='heart-handshake')
CERT = dict(title='재취업 준비, 자격증 무료 수강', desc='자격증 50여 종 · 24세 이상', cta='무료 수강 신청', disc=JOIN, icon='briefcase')

# 기존 배너 교체: (경로들, 링크 이름)
MOVE_CALC = {'acquisition': 'jc-acquisition', 'brokerage': 'jc-brokerage', 'conversion': 'jc-conversion', 'joint': 'jc-joint',
             'capital-gains': 'jc-capital-gains', 'registry': 'jc-registry', 'rental': 'jc-rental'}
MOVE_BLOG = {'acquisition-tax-2026': 'jb-acquisition-tax-2026', 'capital-gains-tax': 'jb-capital-gains-tax', 'jeonse-vs-wolse': 'jb-jeonse-vs-wolse',
             'property-purchase-costs-guide': 'jb-property-purchase', 'realestate-agent-fee': 'jb-agent-fee',
             'registry-cost-guide': 'jb-registry-cost', 'self-registry-guide': 'jb-self-registry'}
NEX_CALC = {'used-car-tax': 'jc-used-car-tax', 'fuel-cost': 'jc-fuel-cost', 'auto-tax': 'jc-auto-tax'}
NEX_BLOG = {'car-depreciation-guide': 'jb-car-depreciation', 'fuel-cost-guide': 'jb-fuel-cost'}
# 새 자리: 계산기 (원본 경로 또는 None, 공개본 경로, 스펙, 링크 이름)
NEW_CALC = [
    ('design/tools/orig/tools/naesin-grade.html', 'calc/tools/naesin-grade/index.html', IBEDU, 'jc-naesin-grade'),
    (None, 'calc/realestate/inheritance/index.html', YUPUM, 'jc-inheritance'),   # 부동산 계산기는 생성기 없는 직접 수정 대상
    ('design/tools/orig/salary/unemployment.html', 'calc/salary/unemployment/index.html', CERT, 'jc-unemployment'),
    ('design/tools/orig/salary/job-change.html', 'calc/salary/job-change/index.html', CERT, 'jc-job-change'),
]
# 새 자리: 글 (slug, 스펙, 링크 이름, 끝 배너를 넣을 소제목 앞부분)
NEW_BLOG = [
    ('naesin-grade-guide', IBEDU, 'jb-naesin-grade', '자주 묻는 질문'),
    ('naesin-achievement-grade-guide', IBEDU, 'jb-naesin-achievement', '자주 나오는 질문'),
    ('inheritance-tax-guide', YUPUM, 'jb-inheritance-tax', '이것만 헷갈리지 마세요'),
    ('unemployment-benefit-guide', CERT, 'jb-unemployment-benefit', '자주 묻는 질문'),
]

def rw(p, fn):
    p = os.path.join(SITE, p); s = open(p, encoding='utf-8').read(); t = fn(s)
    if t != s: open(p, 'w', encoding='utf-8').write(t)
    return t != s

def spec(base, name, calc):
    sp = dict(base, href=LINKS[name])
    if calc: sp['icon_svg'] = I(base['icon'])
    else: sp = {k: v for k, v in sp.items() if k != 'icon'}   # 글 배너는 아이콘 없음(기존 글과 같게)
    return sp

def swap_calc(paths, sp):
    for p in paths:
        if not os.path.exists(os.path.join(SITE, p)): continue
        def f(s):
            t, n = replace(s, sp, count=1); assert n >= 1, (p, n); return t
        print('교체', p, rw(p, f))

def swap_blog(slug, sp):
    for p in (f'design/blog-source/posts/{slug}.html', f'blog/posts/{slug}.html'):
        def f(s):
            t, n = replace(s, sp); assert n >= 1, (p, n); return t   # 중간·끝 2개 모두
        print('교체 글', p, rw(p, f))

def new_calc(orig, pub, sp):
    if orig:
        def o(s):
            if '<a class="affiliate-banner"' in s: return replace(s, {k: v for k, v in sp.items() if k != 'icon_svg'}, count=1)[0]
            i = s.index('<div class="adfit-slot"'); return s[:i] + banner_html(sp) + '\n\n  ' + s[i:]
        print('새 자리 원본', orig, rw(orig, o))
    def u(s):
        if '<a class="affiliate-banner"' in s: return replace(s, sp, count=1)[0]
        i = s.index('<div class="ds-calc-flow">') + len('<div class="ds-calc-flow">')
        s = s[:i] + '\n  ' + banner_html(sp, sp['icon_svg']) + s[i:]
        t, r = move(s); assert r == 'ok', r; return t
    print('새 자리 계산기', pub, rw(pub, u))

def new_blog(slug, sp, h2):
    for p in (f'design/blog-source/posts/{slug}.html', f'blog/posts/{slug}.html'):
        def f(s):
            if '<a class="affiliate-banner"' in s: return replace(s, sp)[0]
            m = re.search(r'[ \t]*<h2[^>]*>' + re.escape(h2), s); assert m, (p, h2)
            s = s[:m.start()] + '    ' + banner_html(sp) + '\n\n' + s[m.start():]   # 끝 배너(FAQ 앞)
            t, r = blog_apply(s); assert r.startswith('ok'), (p, r); return t      # ds-aff로 감싸고 30% 지점 소제목 앞에 하나 더
        print('새 자리 글', p, rw(p, f))

if __name__ == '__main__':
    md = open('/mnt/c/Users/jinsung/Downloads/claude-chrome/cpa/adpot_links_jptcalc.md', encoding='utf-8').read()
    for name, url in re.findall(r'\|\s*(j[cb]-[a-z0-9-]+)\s*\|\s*(https?://[^\s|]+)', md): LINKS.setdefault(name, url)
    print('읽은 링크', len(LINKS))
    need = set(MOVE_CALC.values()) | set(MOVE_BLOG.values()) | set(NEX_CALC.values()) | set(NEX_BLOG.values()) \
        | {n for *_, n in NEW_CALC} | {n for _, _, n, _ in NEW_BLOG}
    miss = sorted(need - set(LINKS)); assert not miss, ('링크 없음', miss)
    for slug, name in MOVE_CALC.items(): swap_calc([f'calc/realestate/{slug}/index.html'], spec(MOVE, name, True))
    for slug, name in MOVE_BLOG.items(): swap_blog(slug, spec(MOVE, name, False))
    for slug, name in NEX_CALC.items(): swap_calc([f'design/tools/orig/auto/{slug}.html', f'calc/auto/{slug}/index.html'], spec(NEXEN, name, True))
    for slug, name in NEX_BLOG.items(): swap_blog(slug, spec(NEXEN, name, False))
    for orig, pub, base, name in NEW_CALC: new_calc(orig, pub, spec(base, name, True))
    for slug, base, name, h2 in NEW_BLOG: new_blog(slug, spec(base, name, False), h2)
