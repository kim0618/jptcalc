#!/usr/bin/env python3
"""2026-12-01 옛 제휴 배너 정리(사용자 "다 바꿔야지").
1) 올크레딧(allcredit) 배너 전부 제거: 무료 조회는 수익 0 구조(유료 결제만 수수료, 앱 결제 제외)
2) 숨고·쇼핑(맘큐·보리보리·아이허브·풀무원·신세계라이브·대상웰라이프) 배너를 새 형식으로: 짧은 제목 / '브랜드 · 짧은 설명' / 한 줄 고지 / 상품별 아이콘
   효능 암시 표현(혈당 관리엔, 근육 지키는 등) 제거. 링크(href)는 그대로.
대상: 계산기 공개본·원본(orig), 블로그 공개본·원고(blog-source). 다시 돌려도 같은 결과(이미 바뀐 건 건너뜀)."""
import os, re, sys, glob
T = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(os.path.dirname(T)); sys.path.insert(0, T)
from set_aff import banner_html
from convert_calc import I
LP_BUY = '※ 구매 시 제이퍼 계산기가 링크프라이스를 통해 수수료를 받습니다.'
LP_SOOMGO = '※ 견적 이용 시 제이퍼 계산기가 링크프라이스를 통해 수수료를 받습니다.'
SOOMGO = dict(title='이사·입주청소 견적 비교', desc='숨고 · 검증된 전문가 무료 견적', cta='견적 보러 가기', disc=LP_SOOMGO, icon='house')
NEW = {   # (머천트, 옛 제목) → 새 내용
    ('soomgo', '매도 후 이사·짐정리 견적 한 번에'): dict(SOOMGO, title='매도 후 이사 견적 비교'),
    ('soomgo', '이사 준비, 견적부터 무료로 받기'): SOOMGO,
    ('soomgo', '이사·입주청소 견적 무료로 받기'): SOOMGO,
    ('soomgo', '이사·입주청소·인테리어 견적 무료로 받기'): SOOMGO,
    ('soomgo', '이사·짐정리·입주청소 견적 한 번에'): SOOMGO,
    ('boribori', '개월수별 이유식, 보리보리에서 준비하세요'): dict(title='월령별 이유식 둘러보기', desc='보리보리 · 이유식·유아식', icon='baby'),
    ('boribori', '출산 준비물, 기저귀부터 미리 챙기기'): dict(title='신생아 기저귀 둘러보기', desc='보리보리 · 기저귀·신생아 용품', icon='baby'),
    ('boribori', '출산 준비물, 보리보리에서 미리 챙기세요'): dict(title='출산 준비물 둘러보기', desc='보리보리 · 임산부·신생아 용품', icon='baby'),
    ('momq', '육아용품 준비, 맘큐에서 한 번에'): dict(title='육아용품 둘러보기', desc='맘큐 · 유한킴벌리 육아용품', icon='baby'),
    ('momq', '임신 준비부터 출산까지'): dict(title='임신·출산 용품 둘러보기', desc='맘큐 · 임산부·육아용품', icon='baby'),
    ('momq', '임신 초기부터 챙길 것들'): dict(title='임신 초기 준비물 둘러보기', desc='맘큐 · 임산부 용품', icon='baby'),
    ('momq', '임신·출산 준비물 한 번에'): dict(title='임신·출산 준비물 둘러보기', desc='맘큐 · 육아용품', icon='baby'),
    ('momq', '출산·육아 준비물 한 번에'): dict(title='출산·육아 준비물 둘러보기', desc='맘큐 · 육아용품', icon='baby'),
    ('dswellife', '근육 지키는 단백질 보충, 뉴케어에서'): dict(title='단백질 영양식 둘러보기', desc='대상웰라이프 · 뉴케어', icon='gift'),
    ('iherb', '운동·다이어트엔 단백질·영양제, 아이허브에서'): dict(title='단백질·영양제 둘러보기', desc='아이허브 · 프로틴·비타민', icon='gift'),
    ('pulmuone', '기초대사량엔 근육, 근육엔 단백질'): dict(title='단백질 간편식 둘러보기', desc='풀무원 · 단백질 제품', icon='gift'),
    ('pulmuone', '내장지방 관리엔 식단부터'): dict(title='다이어트 간편식 둘러보기', desc='풀무원 · 간편식', icon='gift'),
    ('pulmuone', '다이어트 식단, 풀무원에서 간편하게'): dict(title='다이어트 간편식 둘러보기', desc='풀무원 · 간편식', icon='gift'),
    ('ssglive', '건강 관리엔 균형 잡힌 영양 챙기기'): dict(title='건강기능식품 둘러보기', desc='신세계라이브쇼핑 · 건강기능식품', icon='gift'),
    ('ssglive', '건강한 체중 관리엔 균형 잡힌 식단'): dict(title='건강식품 둘러보기', desc='신세계라이브쇼핑 · 건강식품', icon='gift'),
    ('ssglive', '평소 건강 관리엔 균형 잡힌 영양'): dict(title='건강기능식품 둘러보기', desc='신세계라이브쇼핑 · 건강기능식품', icon='gift'),
    ('ssglive', '혈당 관리엔 꾸준한 식습관 관리가 먼저'): dict(title='건강기능식품 둘러보기', desc='신세계라이브쇼핑 · 건강기능식품', icon='gift'),
}
# 배너 1개(+고지) / ds-aff로 감싼 배너 1개. 블록 끝은 </a> 다음 고지 </p>까지로만 잡는다(비탐욕 div 매칭 금지 교훈)
BAN = re.compile(r'<a class="affiliate-banner"[^>]*href="([^"]*)"[^>]*>(.*?)</a>(\s*<p class="affiliate-disclosure">.*?</p>)?', re.S)
WRAP = re.compile(r'[ \t]*<div class="ds-aff">\s*(<a class="affiliate-banner".*?</a>\s*<p class="affiliate-disclosure">.*?</p>)\s*</div>[ \t]*\n?', re.S)

def merchant(href):
    m = re.search(r'm=([a-z0-9]+)', href); return m.group(1) if m else None

def drop_allcredit(s):
    s2 = WRAP.sub(lambda m: '' if merchant(re.search(r'href="([^"]*)"', m.group(1)).group(1)) == 'allcredit' else m.group(0), s)
    s2 = BAN.sub(lambda m: '' if merchant(m.group(1)) == 'allcredit' else m.group(0), s2)   # 원본(orig)·감싸지 않은 것
    return s2

def rewrite(s):
    def f(m):
        mer = merchant(m.group(1))
        t = re.search(r'affiliate-banner__title">(.*?)</div>', m.group(2), re.S)
        if not mer or not t: return m.group(0)
        sp = NEW.get((mer, t.group(1).strip()))
        if not sp: return m.group(0)
        sp = dict(sp); sp.setdefault('cta', '보러 가기'); sp.setdefault('disc', LP_BUY); sp['href'] = m.group(1).replace('&amp;', '&')
        has_icon = 'ds-icon-badge' in m.group(2)
        return banner_html(sp, I(sp['icon']) if has_icon else '')
    return BAN.sub(f, s)

if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(SITE, 'calc/*/*/index.html')) + glob.glob(os.path.join(SITE, 'design/tools/orig/*/*.html'))
                   + glob.glob(os.path.join(SITE, 'blog/posts/*.html')) + glob.glob(os.path.join(SITE, 'design/blog-source/posts/*.html')))
    n = 0
    for p in files:
        s = open(p, encoding='utf-8').read()
        if 'affiliate-banner' not in s: continue
        t = rewrite(drop_allcredit(s))
        if t != s:
            open(p, 'w', encoding='utf-8').write(t); n += 1
            print(os.path.relpath(p, SITE), 'allcredit 제거' if 'm=allcredit' in s else '문구 교체')
    print('바뀐 파일', n)
