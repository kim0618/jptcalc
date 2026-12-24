"""근무일수 계산기 페이지 생성기 (2026-12-23 신설).
원본 백업(orig)이 없는 완성형 페이지라 이 스크립트가 원본이다. 고친 뒤: python3 -I design/tools/gen_work_days.py → build_all(하단 목록·?v= 는 그쪽이 맞춘다)
근거: data-points.md §120 (2027 월력요항, 관공서의 공휴일에 관한 규정, 고용보험법 제40조·제41조, 근로자퇴직급여보장법 제4조, 고용노동부 상담 답변)
공휴일 표 HOL이 계산기 JS와 본문 표의 단일 원본이다(JSON으로 페이지에 넣는다). 해가 바뀌면 다음 해 월력요항(보통 6월 말 발표)을 원문 대조해 추가한다."""
import json, os, html, datetime as dt
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(SITE, 'calc', 'salary', 'work-days', 'index.html')
REVIEW = '2026.12.23'
SLUG = 'work-days'
URL = f'https://www.jptcalc.kr/calc/salary/{SLUG}/'
SRC_KASA = 'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156768474'
SRC_RULE = 'https://www.law.go.kr/법령/관공서의공휴일에관한규정'
SRC_EI = 'https://www.law.go.kr/법령/고용보험법'
SRC_RP = 'https://www.law.go.kr/법령/근로자퇴직급여보장법'
SRC_EASY = 'https://www.easylaw.go.kr/CSA/template/hwp/csm/999/3-1-2-3/parsed/content.view.html'
SRC_MOEL = 'https://www.moel.go.kr/minwon/fastcounsel/fastcounselView.do?inetDcssMngId=202408140928135660102'
HOL_FROM, HOL_TO = 2023, 2027

# ── 공휴일(일요일과 겹친 날 포함, 대체·임시공휴일 포함). 출처는 data-points §120·§16.2 ──
# 2023~2025의 5월 1일은 관공서 공휴일이 아니라 옛 「근로자의 날 제정에 관한 법률」(2025.11 「노동절 제정에 관한 법률」로 전부개정)의 유급휴일(근로자만), 2026년부터 노동절로 관공서 공휴일.
# 제헌절은 2026.5.11부터 다시 공휴일. 임시공휴일: 2023.10.2·2024.10.1·2025.1.27·2025.6.3(제21대 대통령선거) 국무회의 의결.
HOL = {
 2023: [('01-01', '신정'), ('01-21', '설날 연휴'), ('01-22', '설날'), ('01-23', '설날 연휴'), ('01-24', '대체공휴일(설날)'),
        ('03-01', '삼일절'), ('05-01', '근로자의 날'), ('05-05', '어린이날'), ('05-27', '부처님오신날'), ('05-29', '대체공휴일(부처님오신날)'),
        ('06-06', '현충일'), ('08-15', '광복절'), ('09-28', '추석 연휴'), ('09-29', '추석'), ('09-30', '추석 연휴'),
        ('10-02', '임시공휴일'), ('10-03', '개천절'), ('10-09', '한글날'), ('12-25', '기독탄신일')],
 2024: [('01-01', '신정'), ('02-09', '설날 연휴'), ('02-10', '설날'), ('02-11', '설날 연휴'), ('02-12', '대체공휴일(설날)'),
        ('03-01', '삼일절'), ('04-10', '국회의원선거일'), ('05-01', '근로자의 날'), ('05-05', '어린이날'), ('05-06', '대체공휴일(어린이날)'),
        ('05-15', '부처님오신날'), ('06-06', '현충일'), ('08-15', '광복절'), ('09-16', '추석 연휴'), ('09-17', '추석'), ('09-18', '추석 연휴'),
        ('10-01', '임시공휴일(국군의 날)'), ('10-03', '개천절'), ('10-09', '한글날'), ('12-25', '기독탄신일')],
 2025: [('01-01', '신정'), ('01-27', '임시공휴일'), ('01-28', '설날 연휴'), ('01-29', '설날'), ('01-30', '설날 연휴'),
        ('03-01', '삼일절'), ('03-03', '대체공휴일(삼일절)'), ('05-01', '근로자의 날'), ('05-05', '어린이날·부처님오신날'), ('05-06', '대체공휴일'),
        ('06-03', '대통령선거일'), ('06-06', '현충일'), ('08-15', '광복절'), ('10-03', '개천절'), ('10-05', '추석 연휴'), ('10-06', '추석'),
        ('10-07', '추석 연휴'), ('10-08', '대체공휴일(추석)'), ('10-09', '한글날'), ('12-25', '기독탄신일')],
 2026: [('01-01', '신정'), ('02-16', '설날 연휴'), ('02-17', '설날'), ('02-18', '설날 연휴'), ('03-01', '삼일절'), ('03-02', '대체공휴일(삼일절)'),
        ('05-01', '노동절'), ('05-05', '어린이날'), ('05-24', '부처님오신날'), ('05-25', '대체공휴일(부처님오신날)'), ('06-03', '지방선거일'),
        ('06-06', '현충일'), ('07-17', '제헌절'), ('08-15', '광복절'), ('08-17', '대체공휴일(광복절)'), ('09-24', '추석 연휴'), ('09-25', '추석'),
        ('09-26', '추석 연휴'), ('10-03', '개천절'), ('10-05', '대체공휴일(개천절)'), ('10-09', '한글날'), ('12-25', '기독탄신일')],
 2027: [('01-01', '신정'), ('02-06', '설날 연휴'), ('02-07', '설날'), ('02-08', '설날 연휴'), ('02-09', '대체공휴일(설날)'),
        ('03-01', '삼일절'), ('05-01', '노동절'), ('05-03', '대체공휴일(노동절)'), ('05-05', '어린이날'), ('05-13', '부처님오신날'),
        ('06-06', '현충일'), ('07-17', '제헌절'), ('07-19', '대체공휴일(제헌절)'), ('08-15', '광복절'), ('08-16', '대체공휴일(광복절)'),
        ('09-14', '추석 연휴'), ('09-15', '추석'), ('09-16', '추석 연휴'), ('10-03', '개천절'), ('10-04', '대체공휴일(개천절)'),
        ('10-09', '한글날'), ('10-11', '대체공휴일(한글날)'), ('12-25', '기독탄신일'), ('12-27', '대체공휴일(기독탄신일)')],
}
HOLD = {dt.date.fromisoformat(f'{y}-{md}'): n for y, l in HOL.items() for md, n in l}
assert len(HOLD) == sum(len(l) for l in HOL.values()), '중복 날짜'

def days(y):
    d = dt.date(y, 1, 1)
    while d.year == y:
        yield d; d += dt.timedelta(1)

def work5(d0, d1):   # 월~금, 공휴일 제외 근무일 수 (양 끝 포함)
    n, d = 0, d0
    while d <= d1:
        if d.weekday() < 5 and d not in HOLD: n += 1
        d += dt.timedelta(1)
    return n

# 공식 수치와 대조, 틀리면 생성 중단
# 2027: 우주항공청 「2027년 월력요항」 관공서 공휴일 72일, 주5일제 휴일 119일 → 근무일 365-119 = 246
assert sum(1 for d in HOL[2027] if dt.date.fromisoformat(f'2027-{d[0]}').weekday() != 6) == 20      # 일요일 52 + 20 = 72
assert work5(dt.date(2027, 1, 1), dt.date(2027, 12, 31)) == 246
# 2026: 같은 보도자료 "노동절·제헌절이 추가됨에 따라 실질적인 2026년 휴일은 120일" → 245
assert work5(dt.date(2026, 1, 1), dt.date(2026, 12, 31)) == 245
# 2026 법정 공휴일 18일 + 대체 4일 (data-points §16.2)
assert len(HOL[2026]) == 22 and sum(1 for _, n in HOL[2026] if n.startswith('대체')) == 4

def month_rows(y):
    r = []
    for m in range(1, 13):
        a = dt.date(y, m, 1); b = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1))
        hol_wd = sum(1 for d, _ in HOLD.items() if a <= d <= b and d.weekday() < 5)
        r.append((m, (b - a).days + 1, work5(a, b), hol_wd))
    return r
M26, M27 = month_rows(2026), month_rows(2027)
assert sum(r[2] for r in M27) == 246 and sum(r[2] for r in M26) == 245

WD = '월화수목금토일'
def kd(d): return f'{d.month}월 {d.day}일({WD[d.weekday()]})'

# 예시: 2026.1.2 입사 ~ 2026.12.31 마지막 근무 (주5일)
EX_A, EX_B = dt.date(2026, 1, 2), dt.date(2026, 12, 31)
EX_WORK = work5(EX_A, EX_B)
EX_CAL = (EX_B - EX_A).days + 1
def paid5(d0, d1):    # 주5일·토요일 무급 가정 피보험 단위기간(토요일만 뺀다)
    n, d = 0, d0
    while d <= d1:
        if d.weekday() != 5: n += 1
        d += dt.timedelta(1)
    return n
def reach180(d0):
    n, d = 0, d0
    while True:
        if d.weekday() != 5: n += 1
        if n == 180: return d
        d += dt.timedelta(1)
R180 = reach180(dt.date(2026, 3, 3))   # 2026.3.3(화) 입사 예(3.2는 대체공휴일)
assert R180 == dt.date(2026, 9, 28), R180   # 1주 6일로 쌓아 180일째

def esc(t): return html.escape(t, quote=False)
def attr(t): return html.escape(t, quote=True)

def mtable(rows, y):
    body = ''.join(f'<tr><td>{m}월</td><td>{c}일</td><td>{w}일</td><td>{h}일</td></tr>' for m, c, w, h in rows)
    tot = sum(r[2] for r in rows)
    return (f'<div class="ds-table-card"><table><thead><tr><th>{y}년</th><th>달력 일수</th><th>근무일 (월~금)</th><th>평일 공휴일</th></tr></thead>'
            f'<tbody>{body}<tr><td><b>합계</b></td><td>{365 if y % 4 else 366}일</td><td><b>{tot}일</b></td><td>{sum(r[3] for r in rows)}일</td></tr></tbody></table></div>')

def hol_list(y):
    return ''.join(f'<li>{kd(dt.date.fromisoformat(f"{y}-{md}"))} {esc(n)}</li>' for md, n in HOL[y])

FAQ = [
    ('근무일수는 어떻게 계산하나요?',
     '입사일(또는 첫 근무일)부터 마지막 근무일까지 날짜를 하루씩 세면서, 근무하지 않는 요일(주5일이면 토·일요일)과 공휴일·대체공휴일을 뺍니다. 시작일과 마지막 날을 모두 포함해 셉니다. '
     f'예를 들어 2026년 1월 2일부터 12월 31일까지 주5일 근무했다면 달력으로는 {EX_CAL}일이고, 근무일은 {EX_WORK}일입니다.'),
    ('2027년 근무일수는 며칠인가요?',
     '월~금 주5일 근무, 공휴일 쉬는 사업장 기준으로 2027년 근무일은 246일입니다. 우주항공청 2027년 월력요항에 따르면 대체공휴일 7일을 포함해 주5일제 휴일이 119일이고, 365일에서 119일을 빼면 246일입니다. 2026년은 245일입니다.'),
    ('실업급여 180일은 근무일수로 세나요?',
     '아닙니다. 실업급여의 180일은 피보험 단위기간으로, 이직 전 18개월 동안 "보수 지급의 기초가 된 날"을 더합니다(고용보험법 제40조·제41조). 일한 날뿐 아니라 유급 주휴일·유급 공휴일도 들어가고, 무급 토요일은 빠집니다. '
     '그래서 주5일 근무자는 1주에 6일씩 쌓이고, 근무일수보다 많고 달력 일수보다 적게 나옵니다. 정확한 일수는 퇴사 후 회사가 제출하는 이직확인서로 확인합니다.'),
    ('퇴직금 1년은 마지막 근무일 기준인가요?',
     '퇴직금은 계속근로기간 1년 이상(4주 평균 주 15시간 이상)이어야 받습니다(근로자퇴직급여보장법 제4조). 퇴직일은 마지막 근무일의 다음 날로 봅니다. '
     '2026년 1월 2일에 입사했다면 2027년 1월 1일까지 근로관계가 이어져 퇴직일이 2027년 1월 2일이 되어야 1년을 채웁니다. 2027년 1월 1일처럼 마지막 날이 휴무일이어도 근로관계가 그날까지 이어지면 인정됩니다.'),
    ('공휴일에 쉬지 않는 회사는 어떻게 계산하나요?',
     '상시 5명 이상 사업장은 관공서 공휴일과 대체공휴일이 유급휴일이지만(근로기준법 제55조제2항), 5명 미만 사업장은 의무가 아닙니다. 공휴일에도 일한다면 계산기에서 "공휴일·대체공휴일은 쉼"을 끄면 공휴일을 근무일로 셉니다. 근무 요일도 주6일·주3일 등 실제 요일로 바꿀 수 있습니다.'),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
faq_html = '\n'.join(
    f'<details class="faq-item"><summary><h3>{esc(q)}</h3><svg class="ds-i ds-faq-chev" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-down"></use></svg></summary>\n              <p>{esc(a)}</p>\n            </details>'
    for q, a in FAQ)

NAME = '근무일수 계산기'
TITLE = '근무일수 계산기 2027 - 주말·공휴일 뺀 근무일, 실업급여 180일·퇴직금 1년 | 제이퍼 계산기'
DESC = '입사일과 마지막 근무일로 주말·공휴일·대체공휴일을 뺀 근무일수, 재직기간, 실업급여 180일 추정, 퇴직금 1년 여부를 한 번에 계산합니다. 2027년 공휴일(노동절·제헌절) 반영, 2027년 근무일은 246일입니다.'
OG_DESC = '입사일·마지막 근무일로 근무일수(주말·공휴일 제외), 재직기간, 실업급여 피보험 단위기간 180일 추정, 퇴직금 1년 여부를 계산합니다. 2023~2027년 공휴일 반영.'
BASIS = '관공서의 공휴일에 관한 규정(대통령령 제36290호, 노동절·제헌절 포함)과 우주항공청 월력요항(2027년은 2026.6.29 발표)의 공휴일·대체공휴일, 임시공휴일(2023.10.2·2024.10.1·2025.1.27·2025.6.3) 반영. 2023~2025년 5월 1일은 근로자의 날(근로자 유급휴일). 실업급여는 고용보험법 제40조·제41조(이직 전 18개월 중 보수 지급의 기초가 된 날 180일), 퇴직금은 근로자퇴직급여보장법 제4조(계속근로 1년).'

PAGE_HEAD = f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{attr(DESC)}" />
  <link rel="icon" href="/assets/logo.svg" type="image/svg+xml" />
  <link rel="canonical" href="{URL}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{NAME}" />
  <meta property="og:description" content="{attr(OG_DESC)}" />
  <meta property="og:url" content="{URL}" />
  <meta property="og:site_name" content="제이퍼 계산기" />
  <meta property="og:locale" content="ko_KR" />
  <meta property="og:image" content="https://www.jptcalc.kr/android-chrome-512x512.png" />
  <meta name="twitter:card" content="summary" />
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-BRSX3F10MZ"></script>
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6112766558731601" crossorigin="anonymous"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-BRSX3F10MZ');</script>
  <link rel="stylesheet" href="/assets/vendor/pretendard/1.3.9/pretendard.css" />
  <link rel="stylesheet" href="/assets/vendor/flatpickr/4.6.13/flatpickr.min.css" />
  <link rel="stylesheet" href="/assets/ds/tokens.css" />
  <link rel="stylesheet" href="/assets/ds/base.css" />
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": URL, "description": OG_DESC, "applicationCategory": "BusinessApplication", "operatingSystem": "All", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "홈", "item": "https://www.jptcalc.kr/"}, {"@type": "ListItem", "position": 2, "name": "이직/연봉 계산기", "item": "https://www.jptcalc.kr/calc/salary/"}, {"@type": "ListItem", "position": 3, "name": NAME, "item": URL}]}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
/* 근무일수 계산기 고유 부품(토큰만 사용, 근로소득세 계산기 et-* 와 같은 모양) */
.wd-modes {{ display: flex; gap: var(--space-2); }}
.wd-modes .seg-btn {{ flex: 1 1 0; border: 1px solid var(--line); border-radius: var(--radius-md); min-height: var(--h-seg); }}
.wd-modes .seg-btn:first-child, .wd-modes .seg-btn + .seg-btn {{ border-left: 1px solid var(--line); }}
.wd-modes .seg-btn.active {{ border-color: var(--blue); background: var(--primary-tint); color: var(--text); }}
.wd-days {{ display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: var(--space-1); }}
.wd-days .seg-btn, .wd-days .seg-btn + .seg-btn {{ min-width: 0; border: 1px solid var(--line); border-radius: var(--radius-md); min-height: var(--h-seg); padding: 0; }}
.wd-days .seg-btn.active {{ border-color: var(--blue); background: var(--primary-tint); color: var(--text); }}
.wd-chips {{ display: flex; flex-wrap: wrap; gap: var(--space-2); margin-top: var(--space-2); }}
.wd-chip {{ min-height: var(--h-chip); padding: 0 var(--space-3); border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--text); font: inherit; font-size: var(--fs-meta); cursor: pointer; }}
.wd-hint {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--text-sub); }}
.wd-warn {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--warn-text); }}
.wd-check {{ display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-3); font-size: var(--fs-meta); color: var(--text); }}
.wd-check input {{ width: 18px; height: 18px; accent-color: var(--blue); }}
.wd-sub-title {{ margin: var(--space-4) 0 var(--space-2); font-size: var(--fs-meta); font-weight: var(--fw-label); color: var(--text); }}
.wd-table {{ width: 100%; border-collapse: collapse; font-size: var(--fs-meta); }}
.wd-table th, .wd-table td {{ padding: 6px 4px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }}
.wd-table th:first-child, .wd-table td:first-child {{ text-align: left; }}
.wd-row-wrap {{ overflow-x: auto; }}
.wd-ok {{ color: var(--blue); font-weight: var(--fw-label); }}
.wd-no {{ color: var(--warn-text); font-weight: var(--fw-label); }}
.wd-hols {{ margin: 0; padding-left: 1.2em; font-size: var(--fs-meta); color: var(--text-sub); }}
.wd-hols li {{ margin: 2px 0; }}
.wd-more summary {{ cursor: pointer; font-size: var(--fs-meta); color: var(--blue); margin-top: var(--space-2); }}
  </style>
</head>
<body data-cat="salary" style="--cat: var(--c-salary)">
<header id="ds-site-header" class="ds-header">
  <div class="ds-container"><div class="ds-header-inner">
    <a class="ds-logo" href="/"><span class="ds-logo-text">제이퍼계산기</span></a>
    <nav class="ds-header-nav" aria-label="주 메뉴"><a href="/#situations">상황별</a><a href="/#categories" aria-current="page">카테고리</a><a href="/blog/">블로그</a></nav>
  </div></div>
</header>

<div class="ds-hero ds-hero--calc">
  <div class="ds-container ds-hero-inner">
    <div class="page-header">
      <div class="breadcrumb ds-crumbs"><a href="/">홈</a> &rsaquo; <a href="/calc/salary/">이직/연봉 계산기</a> &rsaquo; {NAME}</div>
      <div class="page-badge">2027 공휴일 반영</div>
      <div class="ds-title-row">
        <span class="ds-cat-ico ds-title-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-calendar-days"></use></svg></span>
        <h1 class="page-title">{NAME}</h1>
        <div class="ds-trust-chips" aria-label="기준 정보">
          <span class="ds-trust-chip">2027 월력요항</span>
          <span class="ds-trust-chip">{REVIEW} 검토</span>
        </div>
      </div>
      <p class="page-subtitle">주말과 공휴일을 뺀 근무일수, 실업급여 180일과 퇴직금 1년을 함께 확인합니다</p>
    </div>
  </div>
</div>

<main class="page-wrap ds-main ds-container">
  <div class="ds-calc">
    <section class="ds-calc-input" aria-labelledby="ds-h-input">
      <h2 class="ds-col-title" id="ds-h-input">계산 입력</h2>
      <div class="ds-input-card">
<div class="card">
      <div class="field-label ds-group-label">계산 방식</div>
      <div class="wd-modes" id="wd-mode" role="group" aria-label="계산 방식"><button type="button" class="seg-btn active" data-mode="range" onclick="setWdMode('range',this)">기간의 근무일수</button><button type="button" class="seg-btn" data-mode="after" onclick="setWdMode('after',this)">N 근무일 뒤 날짜</button></div>
    </div>
    <div class="card">
      <div class="field"><div class="field-label" id="wd-start-label">입사일 <span class="label-hint">첫 근무일</span></div><input type="date" id="wd-start" /></div>
      <div class="field" id="wd-end-field"><div class="field-label">마지막 근무일 <span class="label-hint">퇴사 전 마지막 날, 재직 중이면 오늘</span></div><input type="date" id="wd-end" />
        <div class="wd-chips" role="group" aria-label="마지막 근무일 빠른 선택"><button type="button" class="wd-chip" onclick="setWdEnd('today')">오늘</button><button type="button" class="wd-chip" onclick="setWdEnd('month')">이번 달 말일</button><button type="button" class="wd-chip" onclick="setWdEnd('year')">올해 12월 31일</button><button type="button" class="wd-chip" onclick="setWdEnd('1y')">입사 1년 되는 날</button></div>
      </div>
      <div class="field" id="wd-n-field" hidden><div class="field-label">근무일 수 <span class="label-hint">며칠째 근무일인지</span></div><div class="input-wrap"><input type="text" inputmode="numeric" autocomplete="off" data-ds-num id="wd-n" placeholder="예) 20" oninput="calcWd()" aria-label="근무일 수" /><span class="unit">일</span></div>
        <div class="wd-chips" role="group" aria-label="근무일 수 예시"><button type="button" class="wd-chip" onclick="setWdN(5)">5일</button><button type="button" class="wd-chip" onclick="setWdN(10)">10일</button><button type="button" class="wd-chip" onclick="setWdN(20)">20일</button><button type="button" class="wd-chip" onclick="setWdN(180)">180일</button></div>
        <label class="wd-check"><input type="checkbox" id="wd-incl" onchange="calcWd()" /> 시작일도 1일째로 셈</label>
      </div>
    </div>
    <div class="card">
      <div class="field-label ds-group-label">근무 요일</div>
      <div class="wd-days" id="wd-days" role="group" aria-label="근무 요일">DAY_BUTTONS</div>
      <div class="wd-chips" role="group" aria-label="근무 요일 빠른 선택"><button type="button" class="wd-chip" onclick="setWdDays([1,2,3,4,5])">주5일 (월~금)</button><button type="button" class="wd-chip" onclick="setWdDays([1,2,3,4,5,6])">주6일 (월~토)</button></div>
      <label class="wd-check"><input type="checkbox" id="wd-hol" checked onchange="calcWd()" /> 공휴일·대체공휴일은 쉼</label>
      <p class="wd-hint">상시 5명 이상 사업장은 공휴일이 유급휴일입니다. 공휴일에도 일하면 체크를 끄세요.</p>
      <div id="wd-warn" class="wd-warn" style="display:none"></div>
    </div>

        <button type="button" class="ds-btn-calc" data-calc-submit="submitWd" data-result="wd-result" data-required="wd-start">계산하기</button>
      </div>
    </section>

    <section class="ds-calc-result" aria-labelledby="ds-h-result">
      <h2 class="ds-col-title" id="ds-h-result">계산 결과</h2>
      <div class="result-card ds-wrap" id="wd-result"><div class="result-highlight"><div class="rh-label" id="wd-label">근무일수</div><div class="rh-value" id="wd-main">-</div><div class="rh-sub" id="wd-sub">-</div></div>
        <div id="wd-rows"></div>
        <div id="wd-law"></div>
        <div class="wd-sub-title" id="wd-tbl-title">기간별 근무일수</div>
        <div class="wd-row-wrap" id="wd-tbl"></div>
        <div id="wd-hol-box"></div>
        <p class="result-note" id="wd-note">※ 시작일과 마지막 날을 모두 포함해 셉니다. 공휴일은 2023~2027년 관공서 공휴일·대체공휴일·임시공휴일과 2023~2025년 근로자의 날(5월 1일)을 반영했습니다. 실업급여·퇴직금 판정은 추정이며, 확정은 이직확인서·회사 기록으로 합니다.</p>
        <div class="ds-result-actions">
          <button type="button" class="ds-btn-outline" onclick="DSCalc.copy('wd-result')"><svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-copy"></use></svg>결과 복사</button>
          <a class="ds-btn-primary" id="ds-primary-next" href="/calc/salary/severance/">퇴직금 계산 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-right"></use></svg></a>
        </div>
      </div>

      <div class="ds-result-empty">
        <div class="ds-rbox is-ghost"><span class="ds-result-label">근무일수</span><span class="ds-result-number">--일</span><span class="ds-ghost-msg">입사일을 입력하면 계산됩니다</span></div>
      </div>
    </section>

    <section class="ds-calc-next" aria-labelledby="ds-h-next">
      <h2 class="ds-col-title" id="ds-h-next">이어서 계산</h2>
      <div class="ds-next" id="{SLUG}-next">
        <a class="ds-next-card" href="/calc/salary/severance/" data-next="severance"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-briefcase"></use></svg></span><span class="ds-next-body"><b>퇴직금 계산기</b><span>1년 넘었다면 받을 퇴직금</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
        <a class="ds-next-card" href="/calc/salary/unemployment/" data-next="unemployment"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-briefcase"></use></svg></span><span class="ds-next-body"><b>실업급여 계산기</b><span>180일 넘었다면 받을 금액과 기간</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
      </div>

    </section>
  </div>
  <div class="adfit-slot ds-ad">
    <ins class="kakao_ad_area" style="display:none" data-ad-unit="DAN-hNe8uZYR1mwCNEke" data-ad-width="300" data-ad-height="250"></ins>
    <script async type="text/javascript" src="//t1.kakaocdn.net/kas/static/ba.min.js"></script>
  </div>

  <section class="ds-basis" aria-labelledby="ds-h-basis">
    <h2 class="ds-block-title" id="ds-h-basis">계산 근거</h2>
    <div class="ds-basis-card">{esc(BASIS)} <a href="{SRC_KASA}" target="_blank" rel="noopener">2027년 월력요항 확인 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-up-right"></use></svg></a></div>
  </section>

  <div class="ds-calc-flow">

      <nav class="ds-toc" aria-label="이 페이지 내용">
        <a href="#{SLUG}-s1">세는 법 3가지</a><a href="#{SLUG}-s2">월별 근무일수</a><a href="#{SLUG}-s3">2027 공휴일</a><a href="#{SLUG}-s4">실업급여 180일</a><a href="#{SLUG}-s5">퇴직금 1년</a><a href="#{SLUG}-faq">FAQ</a>
      </nav>

  <div class="guide-section">
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s1">
          <div class="ds-section-head"><h2 id="{SLUG}-s1">같은 기간도 목적에 따라 세는 날이 다릅니다</h2></div>
<p>근무일수를 묻는 이유는 대개 실업급여, 퇴직금, 급여 일할 계산 가운데 하나입니다. 같은 입사일과 마지막 근무일이라도 제도마다 세는 날이 달라서 숫자가 셋으로 갈립니다.</p>
      <ul>
        <li><b>달력 일수</b>: 입사일부터 마지막 근무일까지 모든 날. 재직기간(몇 년 몇 개월)과 퇴직금 1년 판정이 이 기준입니다.</li>
        <li><b>근무일수</b>: 근무 요일 가운데 공휴일·대체공휴일을 뺀 날. 영업일, 출근해야 하는 날 수가 이 기준입니다.</li>
        <li><b>피보험 단위기간</b>: 일한 날에 유급 주휴일·유급 공휴일 등 보수를 받은 날을 더한 날. 실업급여 180일이 이 기준입니다(고용보험법 제41조).</li>
      </ul>
<p>{EX_A.year}년 {kd(EX_A)}부터 {kd(EX_B)}까지 주5일 근무했다면 달력 일수는 {EX_CAL}일, 근무일수는 {EX_WORK}일, 토요일만 뺀 피보험 단위기간 추정은 {paid5(EX_A, EX_B)}일입니다.</p>
<p>공휴일은 관공서의 공휴일에 관한 규정이 정합니다. 2026년부터 노동절(5월 1일)과 제헌절(7월 17일)이 공휴일이 되었고, 상시 5명 이상 사업장에서는 공휴일과 대체공휴일이 유급휴일입니다(근로기준법 제55조제2항). 2025년까지 5월 1일은 공휴일이 아니라 근로자에게만 주는 유급휴일(근로자의 날)이었지만 근로자는 쉬었으므로 이 계산기는 쉬는 날로 셉니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s2">
          <div class="ds-section-head"><h2 id="{SLUG}-s2">2026년·2027년 월별 근무일수 (주5일)</h2></div>
<p class="ds-table-lead">월~금 근무, 공휴일·대체공휴일 쉬는 사업장 기준으로 2027년 근무일은 246일, 2026년은 245일입니다.</p>
{mtable(M27, 2027)}
{mtable(M26, 2026)}
<p>2026년과 2027년은 월~금 평일이 똑같이 261일입니다. 2026년에는 6월 3일 지방선거일이 평일 공휴일로 하루 더 있어 2027년 근무일이 하루 많습니다. 2027년은 공휴일 9일이 토·일요일과 겹치지만 그 가운데 7일은 대체공휴일로 돌아옵니다. 우주항공청 2027년 월력요항은 주5일제 기관의 2027년 휴일을 119일로 발표했습니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s3">
          <div class="ds-section-head"><h2 id="{SLUG}-s3">2027년 공휴일과 대체공휴일</h2></div>
<p>2027년 관공서 공휴일은 일요일을 포함해 72일입니다. 설날(2월 7일), 현충일, 광복절, 개천절이 일요일과 겹칩니다. 현충일과 신정은 대체공휴일 대상이 아니어서 6월 6일 현충일은 대체공휴일이 없습니다.</p>
      <ul class="wd-hols">{hol_list(2027)}</ul>
<p>토요일과 겹치는 공휴일은 설 연휴 첫날(2월 6일), 노동절, 제헌절, 한글날, 기독탄신일 5일이며, 이 가운데 설 연휴를 뺀 4일은 다음 월요일이 대체공휴일입니다. 설날·추석 연휴는 토요일과 겹쳐도 대체공휴일이 없고, 일요일이나 다른 공휴일과 겹칠 때 생깁니다(관공서의 공휴일에 관한 규정 제3조).</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s4">
          <div class="ds-section-head"><h2 id="{SLUG}-s4">실업급여 180일은 근무일이 아니라 "보수를 받은 날"로 셉니다</h2></div>
<p>실업급여(구직급여)를 받으려면 이직일 전 18개월(기준기간) 동안 피보험 단위기간이 합해서 180일 이상이어야 합니다(고용보험법 제40조제1항제1호). 피보험 단위기간은 "피보험기간 중 보수 지급의 기초가 된 날"을 더해 계산합니다(제41조제1항).</p>
      <ul>
        <li>고용노동부 상담 답변에 따르면 월~금 근무에 토요일 무급휴일, 일요일·공휴일 유급휴일인 사업장은 <b>1주에 6일</b>이 쌓입니다. 무급 토요일만 빠집니다.</li>
        <li>토요일이 무급휴일이어도 출근해 일했다면 근로시간과 관계없이 들어갑니다. 결근으로 월급이 깎였다면 깎인 날은 빠집니다.</li>
        <li>예전에 실업급여를 받았다면 그 수급자격과 관련된 이직일 이전 기간은 다시 셀 수 없습니다(제41조제2항).</li>
      </ul>
<p>1주에 6일이면 180일은 약 30주입니다. 2026년 3월 3일(화)에 입사한 주5일 근무자는 이 방식으로 {kd(R180)}에 180일이 됩니다. 고용노동부 상담 답변은 주5일 근무자가 "8개월 가량 근무하였을 경우" 180일 이상이 된다고 안내하면서 소정근로일수와 유급휴일에 따라 달라질 수 있다고 덧붙이지만, 1주 6일로 세면 약 7개월입니다. 계산기의 180일 추정은 근무 요일이 아닌 날 가운데 일요일(일요일에 일하면 쉬는 요일 가운데 하나, 토요일 우선)을 유급 주휴일로, 나머지 쉬는 요일을 무급으로 본 값입니다. 같은 18개월 안에 다른 회사에서 일한 기간이 있으면 합산할 수 있습니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s5">
          <div class="ds-section-head"><h2 id="{SLUG}-s5">퇴직금 1년은 "마지막 근무일 다음 날"이 기준입니다</h2></div>
<p>퇴직금은 계속근로기간이 1년 이상이고 4주 평균 1주 소정근로시간이 15시간 이상인 근로자가 받습니다(근로자퇴직급여보장법 제4조제1항). 퇴직일은 마지막 근무일의 다음 날로 봅니다.</p>
      <ul>
        <li>2026년 1월 2일 입사라면 2027년 1월 1일까지 근로관계가 이어져 퇴직일이 2027년 1월 2일이 되어야 1년입니다. 고용노동부 질의회시는 계약 마지막 날인 1월 1일이 휴무일이어도 근로관계가 이어지는 기간으로 보아 퇴직금 지급 대상이라고 해석했습니다.</li>
        <li>수습·인턴 기간도 같은 회사에서 이어서 일했다면 계속근로기간에 들어갑니다.</li>
        <li>계약을 공백 없이 갱신했다면 갱신 전후 기간을 합칩니다.</li>
      </ul>
<p>계산기에 마지막 근무일을 넣으면 1년을 채웠는지, 모자라면 며칠이 더 필요한지 보여 줍니다. 1년을 넘었다면 퇴직금 계산기로 금액을 확인하세요.</p>
        </section>
        <section class="ds-section faq-card" aria-labelledby="{SLUG}-faq">
          <div class="ds-section-head"><h2 id="{SLUG}-faq">자주 묻는 질문</h2></div>
          <div class="ds-faq">
{faq_html}
      <div class="update-note">최종 검토: {REVIEW} · 계산 결과는 참고용입니다.</div>
          </div>
        </section>
  </div>

    </div>

  <div class="ds-aside-row">
    <div class="ds-aside-col" id="ds-trust-col"></div>
  </div>

  <script>
  window.TRUST_BLOCK_CONFIG = {{
    standard: {json.dumps(BASIS, ensure_ascii=False)},
    appliedFrom: '공휴일 2023~2027년 (2027년은 2026.6.29 발표 월력요항)',
    exceptions: [
      '상시 5명 미만 사업장은 공휴일 유급휴일 의무가 없어 실제 근무일이 다를 수 있습니다',
      '실업급여 피보험 단위기간은 일요일을 유급 주휴일, 나머지 쉬는 요일을 무급으로 본 추정입니다',
      '2023~2025년 5월 1일은 관공서 공휴일이 아니라 근로자의 날(근로자 유급휴일)입니다',
    ],
    references: [
      {{ name: '우주항공청 「2027년 월력요항」 발표(정책브리핑)', url: '{SRC_KASA}' }},
      {{ name: '관공서의 공휴일에 관한 규정(국가법령정보센터)', url: '{SRC_RULE}' }},
      {{ name: '고용보험법 제40조·제41조(국가법령정보센터)', url: '{SRC_EI}' }},
      {{ name: '근로자퇴직급여보장법 제4조(국가법령정보센터)', url: '{SRC_RP}' }},
      {{ name: '고용노동부 빠른인터넷상담: 피보험 단위기간', url: '{SRC_MOEL}' }},
      {{ name: '찾기 쉬운 생활법령: 계속근로기간의 산정(퇴직급여법 질의회시집)', url: '{SRC_EASY}' }},
    ],
    lastReviewed: '{REVIEW}',
  }};
  </script>
  <script src="/assets/trust-block.js"></script>
  <div class="sibling-section ds-section">
    <h2 class="sibling-title">다른 이직/연봉 계산기</h2>
    <div class="sibling-list">
      <a href="/calc/salary/severance/" class="sibling-link">퇴직금</a>
    </div>
  </div>
</main>
<footer id="ds-site-footer" class="site-footer ds-footer">
  <div class="ds-container">
    <div class="ds-footer-top">
      <ul class="ds-footer-cats" aria-label="계산기 카테고리"><li><a href="/calc/realestate/">부동산</a></li><li><a href="/calc/salary/">이직/연봉</a></li><li><a href="/calc/tools/">생활·도구</a></li><li><a href="/calc/tax/">프리랜서 세금</a></li><li><a href="/calc/pension-welfare/">연금·복지</a></li><li><a href="/calc/finance/">금융·이자</a></li><li><a href="/calc/date/">날짜·D-day</a></li><li><a href="/calc/health/">건강</a></li><li><a href="/calc/ai/">AI/테크</a></li><li><a href="/calc/pet/">반려동물</a></li><li><a href="/calc/auto/">자동차</a></li><li><a href="/calc/baby/">출산·육아</a></li></ul>
      <div class="ds-footer-links footer-links">
        <a href="/">홈</a><a href="/about.html">소개</a><a href="/privacy.html">개인정보처리방침</a>
        <a href="/terms.html">이용약관</a><a href="/contact.html">문의하기</a><a href="/disclaimer.html">면책조항</a>
      </div>
    </div>
    <p class="ds-footer-copy footer-copy">&copy; 2026 제이퍼 계산기 - 본 결과는 참고용이며 정확한 일수는 회사·고용센터에 확인하세요.</p>
  </div>
</footer>

<script src="/assets/ds/calc-kit.js"></script>
<script src="/assets/vendor/flatpickr/4.6.13/flatpickr.min.js"></script>
<script src="/assets/vendor/flatpickr/4.6.13/l10n/ko.js"></script>
'''

DAY_BUTTONS = ''.join(f'<button type="button" class="seg-btn{" active" if i in (1, 2, 3, 4, 5) else ""}" data-day="{i}" onclick="toggleWdDay({i},this)" aria-pressed="{"true" if i in (1, 2, 3, 4, 5) else "false"}">{"일월화수목금토"[i]}</button>' for i in (1, 2, 3, 4, 5, 6, 0))
PAGE_HEAD = PAGE_HEAD.replace('DAY_BUTTONS', DAY_BUTTONS)

HOL_JSON = json.dumps({f'{y}-{md}': n for y, l in HOL.items() for md, n in l}, ensure_ascii=False, separators=(',', ':'))

# 계산 스크립트(중괄호가 많아 f-string 밖에 둔다). 날짜는 1970-01-01부터의 일 번호(정수)로만 계산한다(시간대 영향 없음).
PAGE_JS = r'''<script>
/* 근무일수 계산기 (data-points §120)
   근무일 = 근무 요일 중 공휴일(WD_HOL, 2023~2027) 아닌 날, 양 끝 포함
   퇴직금 1년: 퇴직일(마지막 근무일 다음 날) ≥ 입사일의 1년 뒤 같은 날(없으면 다음 달 1일 = 민법 제160조③ 말일 만료의 다음 날)
   실업급여: 이직일(마지막 근무일) 전 18개월 중 [근무 요일 + 유급 주휴일 1일] 수 = 피보험 단위기간 추정(고용보험법 제41조, 무급 휴무일 제외) */
var WD_HOL=HOL_JSON_HERE,WD_FROM=HOL_FROM_HERE,WD_TO=HOL_TO_HERE;
var wdMode='range',wdDays={1:1,2:1,3:1,4:1,5:1};
var WD_K='일월화수목금토';
function wdDn(y,m,d){return Math.round(Date.UTC(y,m-1,d)/864e5)}
function wdYmd(n){var t=new Date(n*864e5);return [t.getUTCFullYear(),t.getUTCMonth()+1,t.getUTCDate()]}
function wdDow(n){return ((n%7)+7+4)%7}
function wdIso(n){var a=wdYmd(n);return a[0]+'-'+(a[1]<10?'0':'')+a[1]+'-'+(a[2]<10?'0':'')+a[2]}
function wdK(n){var a=wdYmd(n);return a[0]+'.'+a[1]+'.'+a[2]+'('+WD_K[wdDow(n)]+')'}
function wdParse(v){var m=String(v||'').match(/(\d{4})\D+(\d{1,2})\D+(\d{1,2})/);if(!m)return NaN;var y=+m[1],mo=+m[2],d=+m[3];var n=wdDn(y,mo,d),b=wdYmd(n);return (b[0]===y&&b[1]===mo&&b[2]===d)?n:NaN}
function wdAddM(n,k){var a=wdYmd(n),t=a[0]*12+(a[1]-1)+k,y=Math.floor(t/12),m=t%12+1,last=wdYmd(wdDn(y,m+1,1)-1)[2];return wdDn(y,m,Math.min(a[2],last))}
function wdN0(n){return Math.round(n).toLocaleString('ko-KR')}
function wdHolName(n){return WD_HOL[wdIso(n)]}
function wdHolOn(){return document.getElementById('wd-hol').checked}
function wdIsWork(n){if(!wdDays[wdDow(n)])return false;if(wdHolOn()&&wdHolName(n))return false;return true}
function wdRest(){if(!wdDays[0])return 0;for(var i=6;i>=1;i--){if(!wdDays[i])return i}return -1}
function wdPaid(n){var w=wdDow(n),r=wdRest();return !!wdDays[w]||w===r||r===-1}
/* 기간 끝(다음 날): 해당 월에 같은 날이 없으면 그달 말일에 만료되므로 다음 날은 다음 달 1일(민법 제160조③) */
function wdAddMx(n,k){var r=wdAddM(n,k);return wdYmd(r)[2]!==wdYmd(n)[2]?r+1:r}
function wdYmdDiff(a,bExcl){
  var lo=0,hi=(wdYmd(bExcl)[0]-wdYmd(a)[0]+1)*12;
  while(lo<hi){var mid=Math.ceil((lo+hi)/2);if(wdAddMx(a,mid)<=bExcl)lo=mid;else hi=mid-1}
  var d=bExcl-wdAddMx(a,lo);return [Math.floor(lo/12),lo%12,d];
}
function wdYmdText(v){var s=[];if(v[0])s.push(v[0]+'년');if(v[1])s.push(v[1]+'개월');if(v[2]||!s.length)s.push(v[2]+'일');return s.join(' ')}
function wdOneYear(a){var y=wdYmd(a),n=wdDn(y[0]+1,y[1],y[2]),b=wdYmd(n);return (b[1]!==y[1])?wdDn(y[0]+1,y[1]+1,1):n}
function wdRow(l,v){return '<div class="result-row"><span class="result-label">'+l+'</span><span class="result-value">'+v+'</span></div>'}
function wdSetDate(id,n){var el=document.getElementById(id);if(el._flatpickr)el._flatpickr.setDate(wdIso(n),false);else el.value=wdIso(n)}
function wdToday(){var t=new Date();return wdDn(t.getFullYear(),t.getMonth()+1,t.getDate())}
function setWdMode(m,btn){
  wdMode=m;document.querySelectorAll('#wd-mode .seg-btn').forEach(function(x){x.classList.toggle('active',x===btn)});
  document.getElementById('wd-end-field').hidden=m!=='range';document.getElementById('wd-n-field').hidden=m!=='after';
  document.getElementById('wd-start-label').innerHTML=m==='range'?'입사일 <span class="label-hint">첫 근무일</span>':'시작일 <span class="label-hint">이 날부터 셉니다</span>';
  calcWd();
}
function toggleWdDay(i,btn){if(wdDays[i])delete wdDays[i];else wdDays[i]=1;btn.classList.toggle('active',!!wdDays[i]);btn.setAttribute('aria-pressed',wdDays[i]?'true':'false');calcWd()}
function setWdDays(a){wdDays={};a.forEach(function(i){wdDays[i]=1});document.querySelectorAll('#wd-days .seg-btn').forEach(function(b){var on=!!wdDays[+b.dataset.day];b.classList.toggle('active',on);b.setAttribute('aria-pressed',on?'true':'false')});calcWd()}
function setWdN(n){document.getElementById('wd-n').value=String(n);calcWd()}
function setWdEnd(k){
  var t=wdToday(),a=wdYmd(t),n;
  if(k==='today')n=t;else if(k==='month')n=wdDn(a[0],a[1]+1,1)-1;else if(k==='year')n=wdDn(a[0],12,31);
  else{var s=wdParse(document.getElementById('wd-start').value);if(!isFinite(s)){if(window.DSCalc&&DSCalc.need)DSCalc.need(document.getElementById('wd-start'),'입사일을 먼저 입력해 주세요.');return}n=wdOneYear(s)-1}
  wdSetDate('wd-end',n);calcWd();
}
function wdWarn(t){var w=document.getElementById('wd-warn');w.textContent=t;w.style.display='block';document.getElementById('wd-result').classList.remove('show')}
function wdOutside(a,b){return wdYmd(a)[0]<WD_FROM||wdYmd(b)[0]>WD_TO}
function wdHolBox(a,b){
  var list=[],i;
  for(i=a;i<=b;i++){var h=wdHolName(i);if(h&&wdDays[wdDow(i)])list.push('<li>'+wdK(i)+' '+h+'</li>')}
  if(!wdHolOn()||!list.length){document.getElementById('wd-hol-box').innerHTML='';return}
  var head=list.slice(0,12).join(''),rest=list.slice(12).join('');
  document.getElementById('wd-hol-box').innerHTML='<div class="wd-sub-title">근무 요일에 걸린 공휴일 '+list.length+'일</div><ul class="wd-hols">'+head+'</ul>'+(rest?'<details class="wd-more"><summary>나머지 '+(list.length-12)+'일 보기</summary><ul class="wd-hols">'+rest+'</ul></details>':'');
}
function wdTable(a,b){
  var ya=wdYmd(a),yb=wdYmd(b),months=(yb[0]-ya[0])*12+(yb[1]-ya[1])+1,byYear=months>24,rows='',p=a;
  document.getElementById('wd-tbl-title').textContent=byYear?'연도별 근무일수':'월별 근무일수';
  while(p<=b){
    var y=wdYmd(p),q=byYear?wdDn(y[0]+1,1,1)-1:wdDn(y[0],y[1]+1,1)-1;if(q>b)q=b;
    var w=0,h=0,i;for(i=p;i<=q;i++){if(wdIsWork(i))w++;else if(wdDays[wdDow(i)])h++}
    rows+='<tr><td>'+(byYear?y[0]+'년':y[0]+'.'+y[1])+'</td><td>'+(q-p+1)+'</td><td>'+w+'</td><td>'+h+'</td></tr>';
    p=q+1;
  }
  document.getElementById('wd-tbl').innerHTML='<table class="wd-table"><thead><tr><th>기간</th><th>달력 일수</th><th>근무일</th><th>평일 공휴일</th></tr></thead><tbody>'+rows+'</tbody></table>';
}
function calcRange(a,b,res){
  if(b<a){wdWarn('마지막 근무일이 입사일보다 앞입니다.');return}
  if(b-a>36600){wdWarn('100년이 넘는 기간은 계산하지 않습니다.');return}
  var i,work=0,off=0,hol=0;
  for(i=a;i<=b;i++){if(wdIsWork(i))work++;else if(wdDays[wdDow(i)])hol++;else off++}
  var cal=b-a+1,ymd=wdYmdDiff(a,b+1);
  document.getElementById('wd-label').textContent='근무일수';
  document.getElementById('wd-main').textContent=wdN0(work)+'일';
  document.getElementById('wd-sub').textContent=wdK(a)+' ~ '+wdK(b)+' · 달력 '+wdN0(cal)+'일 · '+wdYmdText(ymd);
  var rows=[];
  rows.push(wdRow('달력 일수 (양 끝 포함)',wdN0(cal)+'일'));
  rows.push(wdRow('재직기간',wdYmdText(ymd)));
  rows.push(wdRow('쉬는 요일',' − '+wdN0(off)+'일'));
  if(wdHolOn())rows.push(wdRow('근무 요일에 걸린 공휴일',' − '+wdN0(hol)+'일'));
  rows.push('<div class="result-row result-total-row"><span class="result-total-label">근무일수</span><span class="result-total-value">'+wdN0(work)+'일</span></div>');
  document.getElementById('wd-rows').innerHTML=rows.join('');
  // 퇴직금 1년
  var one=wdOneYear(a),retire=b+1,law='<div class="wd-sub-title">퇴직금 · 실업급여 판정 (추정)</div>';
  law+=wdRow('퇴직일 (마지막 근무일 다음 날)',wdK(retire));
  if(retire>=one)law+=wdRow('퇴직금 계속근로 1년','<span class="wd-ok">충족</span> ('+wdYmdText(ymd)+')');
  else law+=wdRow('퇴직금 계속근로 1년','<span class="wd-no">'+wdN0(one-retire)+'일 부족</span>')+wdRow('1년이 되려면 마지막 근무일',wdK(one-1)+' 이후');
  // 실업급여 피보험 단위기간 추정: 기준기간 = 이직일 전 18개월
  var ws=Math.max(a,wdAddMx(b+1,-18)),paid=0;for(i=ws;i<=b;i++)if(wdPaid(i))paid++;
  var r180=NaN,cnt=0;for(i=a;i<=a+3660;i++){if(wdPaid(i)){cnt++;if(cnt===180){r180=i;break}}}
  law+=wdRow('기준기간 (이직 전 18개월)',wdK(ws)+' ~ '+wdK(b));
  law+=wdRow('피보험 단위기간 추정',wdN0(paid)+'일 '+(paid>=180?'<span class="wd-ok">180일 충족</span>':'<span class="wd-no">'+(180-paid)+'일 부족</span>'));
  if(isFinite(r180))law+=wdRow('입사 후 180일이 되는 날 (추정)',wdK(r180));
  var rd=wdRest();
  law+='<p class="wd-hint">'+(rd===-1?'매일 근무로 보고 모든 날을 셉니다.':'근무 요일과 '+WD_K[rd]+'요일(유급 주휴일)을 세고 나머지 쉬는 요일은 무급으로 뺐습니다.')+' 주 15시간 미만이면 주휴일이 없어 더 적게 쌓입니다.</p>';
  document.getElementById('wd-law').innerHTML=law;
  wdTable(a,b);wdHolBox(a,b);
  if(wdHolOn()&&wdOutside(a,b)){var w=document.getElementById('wd-warn');w.textContent='공휴일은 '+WD_FROM+'~'+WD_TO+'년만 반영합니다. 그 밖의 기간은 쉬는 요일만 뺐습니다.';w.style.display='block'}
  res.classList.add('show');
}
function calcAfter(a,res){
  var n=parseInt(String(document.getElementById('wd-n').value).replace(/[^0-9]/g,''),10);
  if(!(n>0)){res.classList.remove('show');return}
  if(n>3000){wdWarn('3,000일까지 계산합니다.');return}
  var incl=document.getElementById('wd-incl').checked,i=incl?a:a+1,c=0,hol=0,limit=a+36600;
  for(;i<=limit;i++){if(wdIsWork(i)){c++;if(c===n)break}else if(wdHolOn()&&wdHolName(i)&&wdDays[wdDow(i)])hol++}
  var from=incl?a:a+1,cal=i-from+1;
  document.getElementById('wd-label').textContent=n+'번째 근무일';
  document.getElementById('wd-main').textContent=wdK(i);
  document.getElementById('wd-sub').textContent=wdK(a)+(incl?'부터':' 다음 날부터')+' 근무일 '+n+'일 · 달력 '+wdN0(cal)+'일';
  var rows=[];
  rows.push(wdRow('세기 시작한 날',wdK(from)));
  rows.push(wdRow('달력 일수',wdN0(cal)+'일'));
  if(wdHolOn())rows.push(wdRow('건너뛴 공휴일',wdN0(hol)+'일'));
  rows.push('<div class="result-row result-total-row"><span class="result-total-label">'+n+'번째 근무일</span><span class="result-total-value">'+wdK(i)+'</span></div>');
  document.getElementById('wd-rows').innerHTML=rows.join('');
  document.getElementById('wd-law').innerHTML='';
  wdTable(from,i);wdHolBox(from,i);
  if(wdHolOn()&&wdOutside(from,i)){var w=document.getElementById('wd-warn');w.textContent='공휴일은 '+WD_FROM+'~'+WD_TO+'년만 반영합니다. 그 밖의 기간은 쉬는 요일만 뺐습니다.';w.style.display='block'}
  res.classList.add('show');
}
function calcWd(){
  var res=document.getElementById('wd-result');document.getElementById('wd-warn').style.display='none';
  if(!Object.keys(wdDays).length){wdWarn('근무 요일을 하루 이상 골라 주세요.');return}
  var a=wdParse(document.getElementById('wd-start').value);
  if(!isFinite(a)){res.classList.remove('show');return}
  if(wdMode==='range'){
    var b=wdParse(document.getElementById('wd-end').value);
    if(!isFinite(b)){res.classList.remove('show');return}
    calcRange(a,b,res);
  }else calcAfter(a,res);
}
function submitWd(){
  var el=document.getElementById('wd-start');if(!isFinite(wdParse(el.value))&&window.DSCalc&&DSCalc.need){DSCalc.need(el,'입사일을 입력해 주세요.');return}
  if(wdMode==='range'&&!isFinite(wdParse(document.getElementById('wd-end').value)))setWdEnd('today');
  calcWd();
}
document.querySelectorAll('input[type=date]').forEach(function(el){
  el.addEventListener('change',calcWd);
  if(window.flatpickr)flatpickr(el,{locale:'ko',dateFormat:'Y-m-d',altInput:true,altFormat:'Y.m.d',onReady:function(d,s,fp){if(fp.altInput){fp.altInput.setAttribute('inputmode','decimal');fp.altInput.placeholder='예) 2026.01.02'}},onChange:function(){calcWd()},parseDate:function(s){var m=String(s).match(/(\d{4})\D+(\d{1,2})\D+(\d{1,2})/);return m?new Date(+m[1],m[2]-1,+m[3]):undefined},disableMobile:true,monthSelectorType:'dropdown',allowInput:true});
});
wdSetDate('wd-end',wdToday());
calcWd();
</script>
'''.replace('HOL_JSON_HERE', HOL_JSON).replace('HOL_FROM_HERE', str(HOL_FROM)).replace('HOL_TO_HERE', str(HOL_TO))

PAGE_TAIL = f'''<script src="/assets/calc-validate.js"></script>
<script src="/assets/calc-result-tools.js"></script>
<script src="/assets/calc-registry.js"></script>
<script src="/assets/ds/site-shell.js"></script>
<script>
window.ARTICLE_INFO_CONFIG = {{
  author: '제이퍼 계산기 편집팀',
  reviewBasis: "관공서의 공휴일에 관한 규정(대통령령 제36290호), 우주항공청 2027년 월력요항, 고용보험법 제40조·제41조, 근로자퇴직급여보장법 제4조, 고용노동부 상담 답변",
  basisDate: '2023~2027년 공휴일 기준',
  referenceOrg: "우주항공청·국가법령정보센터·고용노동부",
  lastReviewed: '{REVIEW}',
  category: 'salary'
}};
</script>
<script src="/assets/blog-article-info.js"></script>
<script src="/assets/blog-review-footer.js"></script>
<script>
  // 새 틀 연결: 결과 바 · 결과 복사 · 신뢰 블록 배치
  DSCalc.auto({{"card": "wd-result", "required": ["wd-start"], "waitText": "입사일을 입력하면 계산됩니다", "nextBox": "#{SLUG}-next", "next": []}});
  DSCalc.placeTrust('ds-trust-col');
</script>
<script src="/assets/ds/prefill.js" defer></script>
</body>
</html>
'''

PAGE = PAGE_HEAD + PAGE_JS + PAGE_TAIL
for bad in ('—', '–'):
    assert bad not in PAGE, f'금지 문자 {bad!r}'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(PAGE)
print('작성', OUT, len(PAGE), '자 | 제목', len(TITLE), '설명', len(DESC))
print('  2027 월별', [r[2] for r in M27], '합', sum(r[2] for r in M27))
print('  2026 월별', [r[2] for r in M26], '합', sum(r[2] for r in M26))
print('  예시', EX_A, EX_B, '달력', EX_CAL, '근무', EX_WORK, '피보험 추정', paid5(EX_A, EX_B), '| 2026.3.3 입사 180일', R180)
