"""근로소득세 계산기(월 원천징수, 간이세액표) 페이지 생성기 (2026-12-16 신설).
원본 백업(orig)이 없는 완성형 페이지라 이 스크립트가 원본이다. 고친 뒤: python3 -I design/tools/gen_earned_income_tax.py → build_all(하단 목록·?v= 는 그쪽이 맞춘다)
근거: data-points.md §114 (소득세법 시행령 제194조·별표2 2026.2.27 개정, 지방세법 제103조의13, 국고금 관리법 제47조, 소득세법 제59조의2·법률 제21548호 부칙 제2조)
계산: 과세 월급여(비과세 제외) → 별표2 해당 행·가족 수 세액(공용 엔진 assets/salary-tax-table.js) − 8~20세 자녀 공제 → × 80·100·120% → 10원 미만 절사,
      지방소득세 = 소득세의 10%, 10원 미만 절사. 홈택스 실제 조회(월 350만원·4명·자녀 2명) 2,800/3,510/4,210 · 280/350/420원과 같아야 한다(아래 assert)."""
import json, os, re, html
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(SITE, 'calc', 'salary', 'earned-income-tax', 'index.html')
ENGINE = os.path.join(SITE, 'assets', 'salary-tax-table.js')
REVIEW = '2026.12.16'
SLUG = 'earned-income-tax'
URL = f'https://www.jptcalc.kr/calc/salary/{SLUG}/'
SRC_TABLE = 'https://teht.hometax.go.kr/doc/sf/a/a/근로소득%20간이세액표_2026.03.01.pdf'
SRC_DECREE = 'https://www.law.go.kr/법령/소득세법시행령'
SRC_LAW = 'https://www.law.go.kr/법령/소득세법'

# ── 공용 엔진의 표를 그대로 읽어 같은 규칙으로 계산(예시 표·FAQ 숫자용) ──
_js = open(ENGINE, encoding='utf-8').read()
TABLE = json.loads(re.search(r'const SIMPLIFIED_TAX_TABLE=(\[\[.*?\]\]);', _js, re.S).group(1))
BASE_10000 = [0, 1507400, 1431570, 1200840, 1170840, 1140840, 1110840, 1080840, 1050840, 1020840, 990840, 960840]

def base_tax(won, d):
    if 815_000 <= won < 10_000_000:
        row = [r for r in TABLE if r[0] * 1000 <= won][-1]
        return row[d]
    if won < 10_000_000: return 0
    b = BASE_10000[d]
    if won == 10_000_000: t = b
    elif won <= 14_000_000: t = b + (won - 10_000_000) * 98 * 35 / 10000 + 25000
    elif won <= 28_000_000: t = b + 1397000 + (won - 14_000_000) * 98 * 38 / 10000
    elif won <= 30_000_000: t = b + 6610600 + (won - 28_000_000) * 98 * 40 / 10000
    elif won <= 45_000_000: t = b + 7394600 + (won - 30_000_000) * 40 / 100
    elif won <= 87_000_000: t = b + 13394600 + (won - 45_000_000) * 42 / 100
    else: t = b + 31034600 + (won - 87_000_000) * 45 / 100
    return int(t // 10 * 10)

def child_credit(c):
    return 0 if c <= 0 else 20830 if c == 1 else 45830 if c == 2 else 45830 + (c - 2) * 33330

def simple_tax(won, fam, kids):
    if fam <= 11: t = base_tax(won, fam)
    else:
        t11, t10 = base_tax(won, 11), base_tax(won, 10); t = max(t11 - (t10 - t11) * (fam - 11), 0)
    return max(t - child_credit(kids), 0)

def f10(x): return int(x // 10 * 10)
def withhold(won, fam, kids, pct):
    inc = f10(simple_tax(won, fam, kids) * pct / 100)
    return inc, f10(inc / 10)

# 홈택스 근로소득 간이세액표 조회 실제 결과(2026-12-16, data-points §114)와 대조, 틀리면 생성 중단
assert simple_tax(3_500_000, 4, 2) == 3510
assert [withhold(3_500_000, 4, 2, p) for p in (80, 100, 120)] == [(2800, 280), (3510, 350), (4210, 420)]
assert simple_tax(3_500_000, 4, 0) == 49340                 # 별표2 3,500~3,520천원 4명
assert simple_tax(12_345_678, 1, 0) == 2_336_960            # 1,000만원 초과 공식 + 10원 미만 절사
assert simple_tax(3_500_000, 13, 0) == 10640 - (14010 - 10640) * 2   # 비고 4 (11명 초과)
assert simple_tax(1_059_999, 1, 0) == 0 and simple_tax(1_060_000, 1, 0) == 1040

def esc(t): return html.escape(t, quote=False)
def attr(t): return html.escape(t, quote=True)
def won(n): return f'{n:,}원'
def man(n): return f'{n // 10000:,}만원'

EX_PAY = [2_500_000, 3_000_000, 3_500_000, 4_000_000, 5_000_000, 6_000_000, 8_000_000, 10_000_000]
EX_COLS = [(1, 0, '1명 (본인)'), (2, 0, '2명 (본인+배우자)'), (4, 2, '4명 (8~20세 자녀 2명)')]
def ex_rows():
    r = []
    for p in EX_PAY:
        cells = ''.join(f'<td>{won(sum(withhold(p, f, k, 100)))}</td>' for f, k, _ in EX_COLS)
        r.append(f'<tr><td>{man(p)}</td>{cells}</tr>')
    return ''.join(r)
EX_HEAD = ''.join(f'<th>{esc(n)}</th>' for _, _, n in EX_COLS)

W300_1 = withhold(3_000_000, 1, 0, 100); W500_1 = withhold(5_000_000, 1, 0, 100)
W350_4 = [withhold(3_500_000, 4, 2, p) for p in (80, 100, 120)]
W400 = [withhold(4_000_000, 1, 0, p) for p in (80, 100, 120)]
D400 = (sum(W400[1]) - sum(W400[0])) * 12   # 80% 선택 시 1년 동안 덜 떼는 돈(소득세+지방)

FAQ = [
    ('월급 300만원이면 근로소득세는 얼마인가요?',
     f'비과세를 뺀 월급여가 300만원이고 공제대상 가족이 본인 1명이면 간이세액표상 소득세 {won(W300_1[0])}, 지방소득세 {won(W300_1[1])}으로 매달 {won(sum(W300_1))}을 뗍니다. 같은 조건에서 월급여가 500만원이면 소득세 {won(W500_1[0])}, 지방소득세 {won(W500_1[1])}입니다. 가족 수가 많을수록, 8세 이상 20세 이하 자녀가 있을수록 세액이 줄어듭니다.'),
    ('80%와 120% 중 무엇을 고르는 게 유리한가요?',
     f'1년 동안 내야 할 세금 총액은 연말정산에서 정해지므로 비율을 바꿔도 총액은 같습니다. 80%를 고르면 매달 덜 떼는 대신 연말정산 때 환급이 줄거나 더 내게 되고, 120%를 고르면 매달 더 떼는 대신 환급이 늘어납니다. 월급여 400만원·본인 1명이면 80%를 고를 때 소득세와 지방소득세를 합해 매달 {won(D400 // 12)}, 12개월이면 {won(D400)}을 덜 뗍니다.'),
    ('원천징수 비율은 어떻게 바꾸나요?',
     '회사(원천징수의무자)에 소득세 원천징수세액 조정신청서를 내거나, 근로소득자 소득·세액 공제신고서에 비율을 적어 냅니다(소득세법 시행령 제194조제3항). 따로 신청하지 않으면 100%입니다. 바꾼 비율을 다시 바꾸는 절차는 시행령에 있지만 홈택스는 바꾼 해에는 다시 바꿀 수 없다고 안내하므로, 미리 회사 급여 담당자에게 확인하는 편이 안전합니다.'),
    ('계산기 결과가 급여명세서의 소득세와 다른 이유는 무엇인가요?',
     '대부분 다음 중 하나입니다. 식대(월 20만원까지) 같은 비과세 금액을 빼지 않고 넣었거나, 회사에 신고한 공제대상 가족 수와 자녀 수가 다르거나, 80%·120% 비율을 신청해 둔 경우입니다. 같은 간이세액표 구간 안에서는 월급이 조금 올라도 세금이 그대로입니다. 상여금을 받은 달은 상여 계산 방식이 따로 있어 금액이 달라집니다.'),
    ('8세 자녀는 간이세액표 자녀 공제를 받는데 연말정산 자녀세액공제도 받나요?',
     '아닐 수 있습니다. 매달 떼는 세금을 정하는 간이세액표(소득세법 시행령 별표2)는 8세 이상 20세 이하 자녀를 기준으로 공제하지만, 연말정산 자녀세액공제의 나이 기준은 2026년 귀속 9세 이상, 2027년 귀속 10세 이상으로 올라갔습니다(소득세법 부칙 법률 제21548호 제2조). 그래서 8세 자녀 몫으로 매달 덜 뗀 세금은 연말정산 때 다시 낼 수 있습니다.'),
    ('공제대상 가족이 12명 이상이면 어떻게 계산하나요?',
     '간이세액표는 11명까지 세액이 나와 있고, 11명을 넘으면 11명일 때 세액에서 (10명일 때 세액 − 11명일 때 세액)에 11명을 넘는 인원 수를 곱한 금액을 뺍니다(별표2 비고 4). 이 계산기는 가족 수를 15명까지 고를 수 있고 이 방식으로 계산합니다.'),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
faq_html = '\n'.join(
    f'<details class="faq-item"><summary><h3>{esc(q)}</h3><svg class="ds-i ds-faq-chev" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-down"></use></svg></summary>\n              <p>{esc(a)}</p>\n            </details>'
    for q, a in FAQ)

NAME = '근로소득세 계산기'
TITLE = '근로소득세 계산기 2026 - 월급 소득세·지방소득세, 80·100·120% 비교 | 제이퍼 계산기'
DESC = f'월급이나 연봉으로 매달 떼는 근로소득세·지방소득세를 2026년 간이세액표로 계산합니다. 가족 수·자녀 공제, 80·100·120% 비교까지. 월 300만원·1인이면 {won(sum(W300_1))}입니다.'
OG_DESC = '2026년 근로소득 간이세액표(소득세법 시행령 별표2, 2026.3.1 시행)로 매달 원천징수되는 근로소득세·지방소득세를 계산하고 80·100·120%를 비교합니다.'
BASIS = '소득세법 시행령 별표2 근로소득 간이세액표(2026.2.27 개정, 2026.3.1 이후 원천징수분부터)·제194조(80·100·120% 선택), 지방세법 제103조의13(소득세의 10%), 10원 미만 절사(국고금 관리법 제47조, 지방회계법 제55조). 홈택스 간이세액표 조회 결과와 같은 방식입니다.'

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
  <link rel="stylesheet" href="/assets/ds/tokens.css" />
  <link rel="stylesheet" href="/assets/ds/base.css" />
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": URL, "description": OG_DESC, "applicationCategory": "FinanceApplication", "operatingSystem": "All", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "홈", "item": "https://www.jptcalc.kr/"}, {"@type": "ListItem", "position": 2, "name": "이직/연봉 계산기", "item": "https://www.jptcalc.kr/calc/salary/"}, {"@type": "ListItem", "position": 3, "name": NAME, "item": URL}]}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
/* 근로소득세 계산기 고유 부품(토큰만 사용, 로또 세금 계산기 lt-* 와 같은 모양) */
.et-modes {{ display: flex; gap: var(--space-2); }}
.et-modes .seg-btn {{ flex: 1 1 0; border: 1px solid var(--line); border-radius: var(--radius-md); min-height: var(--h-seg); }}
.et-modes .seg-btn:first-child {{ border-left: 1px solid var(--line); }}
.et-modes .seg-btn.active {{ border-color: var(--blue); background: var(--primary-tint); color: var(--text); }}
.et-chips {{ display: flex; flex-wrap: wrap; gap: var(--space-2); margin-top: var(--space-2); }}
.et-chip {{ min-height: var(--h-chip); padding: 0 var(--space-3); border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--text); font: inherit; font-size: var(--fs-meta); cursor: pointer; }}
.et-hint {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--text-sub); }}
.et-read {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--blue); font-weight: var(--fw-label); min-height: 1.4em; }}
.et-warn {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--warn-text); }}
.et-sub-title {{ margin: var(--space-4) 0 var(--space-2); font-size: var(--fs-meta); font-weight: var(--fw-label); color: var(--text); }}
.et-table {{ width: 100%; border-collapse: collapse; font-size: var(--fs-meta); }}
.et-table th, .et-table td {{ padding: 6px 4px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }}
.et-table th:first-child, .et-table td:first-child {{ text-align: left; }}
.et-table tr.is-on td {{ color: var(--blue); font-weight: var(--fw-label); }}
.et-unit {{ font-weight: var(--fw-body); color: var(--text-sub); font-size: var(--fs-meta); }}
.et-table .et-yr {{ display: block; color: var(--text-sub); font-weight: var(--fw-body); }}
.et-row-wrap {{ overflow-x: auto; }}
.et-row-wrap td.is-on {{ color: var(--blue); font-weight: var(--fw-label); }}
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
      <div class="page-badge">2026 간이세액표 기준</div>
      <div class="ds-title-row">
        <span class="ds-cat-ico ds-title-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-briefcase"></use></svg></span>
        <h1 class="page-title">{NAME}</h1>
        <div class="ds-trust-chips" aria-label="기준 정보">
          <span class="ds-trust-chip">2026.3.1 간이세액표</span>
          <span class="ds-trust-chip">{REVIEW} 검토</span>
        </div>
      </div>
      <p class="page-subtitle">매달 월급에서 떼는 소득세와 지방소득세를 간이세액표로 계산합니다</p>
    </div>
  </div>
</div>

<main class="page-wrap ds-main ds-container">
  <div class="ds-calc">
    <section class="ds-calc-input" aria-labelledby="ds-h-input">
      <h2 class="ds-col-title" id="ds-h-input">계산 입력</h2>
      <div class="ds-input-card">
<div class="card">
      <div class="field-label ds-group-label">급여 입력 방식</div>
      <div class="et-modes" id="et-basis" role="group" aria-label="급여 입력 방식"><button type="button" class="seg-btn active" data-basis="month" onclick="setEtBasis('month',this)">월급</button><button type="button" class="seg-btn" data-basis="year" onclick="setEtBasis('year',this)">연봉</button></div>
    </div>
    <div class="card">
      <div class="field"><div class="field-label" id="et-pay-label">세전 월급 <span class="label-hint">비과세 포함 금액</span></div><div class="input-wrap"><input type="text" inputmode="numeric" autocomplete="off" data-ds-num id="et-pay" placeholder="예) 3500000" oninput="calcEt()" aria-label="세전 급여" /><span class="unit">원</span></div>
        <div class="et-read" id="et-read"></div>
        <div class="et-chips" role="group" aria-label="급여 예시" id="et-chips"></div>
      </div>
      <div class="field"><div class="field-label">월 비과세 금액 <span class="label-hint">식대는 월 20만원까지</span></div><div class="input-wrap"><input type="text" inputmode="numeric" autocomplete="off" data-ds-num id="et-free" value="0" oninput="calcEt()" aria-label="월 비과세 금액" /><span class="unit">원</span></div>
        <div class="et-chips" role="group" aria-label="비과세 예시"><button type="button" class="et-chip" onclick="setEtFree(0)">없음</button><button type="button" class="et-chip" onclick="setEtFree(200000)">식대 20만</button><button type="button" class="et-chip" onclick="setEtFree(400000)">식대+차량 40만</button></div>
      </div>
      <div class="field"><div class="field-label">공제대상 가족 수 <span class="label-hint">본인·배우자 포함</span></div><select id="et-fam" onchange="calcEt()" aria-label="공제대상 가족 수 (본인 포함)">FAM_OPTIONS</select></div>
      <div class="field"><div class="field-label">8세 이상 20세 이하 자녀 수 <span class="label-hint">가족 수에 포함된 자녀 중</span></div><select id="et-kids" onchange="calcEt()" aria-label="8세 이상 20세 이하 자녀 수">KID_OPTIONS</select></div>
      <div id="et-warn" class="et-warn" style="display:none"></div>
    </div>
    <div class="card">
      <div class="field-label ds-group-label">원천징수 비율</div>
      <div class="et-modes" id="et-pct" role="group" aria-label="원천징수 비율"><button type="button" class="seg-btn" data-pct="80" onclick="setEtPct(80,this)">80%</button><button type="button" class="seg-btn active" data-pct="100" onclick="setEtPct(100,this)">100%</button><button type="button" class="seg-btn" data-pct="120" onclick="setEtPct(120,this)">120%</button></div>
      <p class="et-hint">회사에 따로 신청하지 않았다면 100%입니다.</p>
    </div>

        <button type="button" class="ds-btn-calc" data-calc-submit="submitEt" data-result="et-result" data-required="et-pay">계산하기</button>
      </div>
    </section>

    <section class="ds-calc-result" aria-labelledby="ds-h-result">
      <h2 class="ds-col-title" id="ds-h-result">계산 결과</h2>
      <div class="result-card ds-wrap" id="et-result"><div class="result-highlight"><div class="rh-label" id="et-label">매달 떼는 세금</div><div class="rh-value" id="et-main">-</div><div class="rh-sub" id="et-sub">-</div></div>
        <div id="et-rows"></div>
        <div class="et-sub-title">80% · 100% · 120% 비교 <span class="et-unit">(단위: 원)</span></div>
        <div class="et-row-wrap"><table class="et-table" id="et-cmp"></table></div>
        <div class="et-sub-title" id="et-tbl-title">간이세액표에서 내 월급이 걸리는 행</div>
        <div class="et-row-wrap" id="et-tbl"></div>
        <p class="result-note" id="et-note">※ 2026년 3월 1일 이후 지급분에 적용하는 근로소득 간이세액표(소득세법 시행령 별표2) 기준 매달 원천징수액입니다. 1년 세금은 연말정산에서 확정되며, 상여금을 받은 달은 계산 방식이 다릅니다.</p>
        <div class="ds-result-actions">
          <button type="button" class="ds-btn-outline" onclick="DSCalc.copy('et-result')"><svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-copy"></use></svg>결과 복사</button>
          <a class="ds-btn-primary" id="ds-primary-next" href="/calc/salary/take-home-pay/">실수령액 계산 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-right"></use></svg></a>
        </div>
      </div>

      <div class="ds-result-empty">
        <div class="ds-rbox is-ghost"><span class="ds-result-label">매달 떼는 세금</span><span class="ds-result-number">--원</span><span class="ds-ghost-msg">월급을 입력하면 계산됩니다</span></div>
      </div>
    </section>

    <section class="ds-calc-next" aria-labelledby="ds-h-next">
      <h2 class="ds-col-title" id="ds-h-next">이어서 계산</h2>
      <div class="ds-next" id="{SLUG}-next">
        <a class="ds-next-card" href="/calc/salary/take-home-pay/" data-next="take-home-pay"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-briefcase"></use></svg></span><span class="ds-next-body"><b>연봉 실수령액 계산기</b><span>4대보험까지 뺀 월 실수령액</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
        <a class="ds-next-card" href="/calc/salary/year-end-tax/" data-next="year-end-tax"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-briefcase"></use></svg></span><span class="ds-next-body"><b>연말정산 계산기</b><span>매달 뗀 세금이 돌려받을지 더 낼지</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
      </div>

    </section>
  </div>
  <div class="adfit-slot ds-ad">
    <ins class="kakao_ad_area" style="display:none" data-ad-unit="DAN-hNe8uZYR1mwCNEke" data-ad-width="300" data-ad-height="250"></ins>
    <script async type="text/javascript" src="//t1.kakaocdn.net/kas/static/ba.min.js"></script>
  </div>

  <section class="ds-basis" aria-labelledby="ds-h-basis">
    <h2 class="ds-block-title" id="ds-h-basis">계산 근거</h2>
    <div class="ds-basis-card">{esc(BASIS)} <a href="{SRC_DECREE}" target="_blank" rel="noopener">소득세법 시행령 확인 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-up-right"></use></svg></a></div>
  </section>

  <div class="ds-calc-flow">

      <nav class="ds-toc" aria-label="이 페이지 내용">
        <a href="#{SLUG}-s1">계산 순서</a><a href="#{SLUG}-s2">월급별 세금</a><a href="#{SLUG}-s3">80·100·120%</a><a href="#{SLUG}-s4">명세서와 다를 때</a><a href="#{SLUG}-s5">자녀 나이 기준</a><a href="#{SLUG}-faq">FAQ</a>
      </nav>

  <div class="guide-section">
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s1">
          <div class="ds-section-head"><h2 id="{SLUG}-s1">매달 떼는 근로소득세는 간이세액표로 정합니다</h2></div>
<p>회사는 월급을 줄 때 근로소득 간이세액표에 적힌 금액만큼 소득세를 떼어 대신 냅니다. 이것이 흔히 말하는 근로소득세(갑근세)입니다. 간이세액표는 소득세법 시행령 별표2에 있고, 지금 쓰는 표는 2026년 2월 27일에 개정되어 2026년 3월 1일 이후 원천징수하는 급여부터 적용합니다.</p>
      <ol>
        <li>월급에서 식대(월 20만원까지) 같은 비과세 금액을 뺍니다. 회사가 학자금을 지급하는 달에는 학자금도 빼고 계산할 수 있습니다. 이 금액이 간이세액표의 월급여액입니다.</li>
        <li>간이세액표에서 그 월급여액이 들어가는 행을 찾고, 공제대상 가족 수(본인과 배우자도 각각 1명) 칸의 세액을 읽습니다.</li>
        <li>8세 이상 20세 이하 자녀가 있으면 1명 20,830원, 2명 45,830원, 3명 이상은 45,830원에 2명을 넘는 1명마다 33,330원을 더한 금액을 뺍니다. 빼고 남은 금액이 0원보다 작으면 0원입니다.</li>
        <li>80%나 120%를 신청했다면 그 비율을 곱하고 10원 미만은 버립니다.</li>
        <li>지방소득세는 그렇게 나온 소득세의 10%이고 역시 10원 미만은 버립니다.</li>
      </ol>
<p>월급여액이 정확히 1,000만원이면 표의 1,000만원 행 세액을 쓰고, 1,000만원을 넘으면 공식으로 계산합니다. 1,000만원일 때 세액에, 1,000만원을 넘는 금액의 98%에 35%를 곱한 금액과 25,000원을 더하는 식이며(1,400만원까지), 금액이 커질수록 38%·40%·42%·45% 구간이 이어집니다.</p>
<p>일용근로자는 간이세액표를 쓰지 않고 일당 기준의 별도 방식으로 원천징수하므로(소득세법 제134조제3항) 이 계산기 대상이 아닙니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s2">
          <div class="ds-section-head"><h2 id="{SLUG}-s2">월급별 근로소득세 (소득세 + 지방소득세)</h2></div>
<p class="ds-table-lead">비과세를 뺀 월급여 기준, 원천징수 비율 100%로 이 계산기와 같은 식으로 계산한 값입니다.</p>
<div class="ds-table-card"><table><thead><tr><th>월급여 (비과세 제외)</th>{EX_HEAD}</tr></thead><tbody>{ex_rows()}</tbody></table></div>
      <p>같은 월급이라도 공제대상 가족이 많을수록 세금이 줄어듭니다. 공제대상 가족은 연간 소득금액 100만원 이하(근로소득만 있으면 총급여 500만원 이하)인 배우자와, 같은 소득요건에 나이 요건까지 갖춘 자녀·부모 등이며(본인도 1명), 회사에 낸 근로소득자 소득·세액 공제신고서를 기준으로 셉니다. 2027년 귀속부터 이 소득요건을 연간 소득금액 300만원 이하(총급여 750만원 이하)로 완화하는 소득세법 개정안이 2026년 12월 2일 국회를 통과했고, 2026년 12월 16일 현재 공포를 기다리고 있습니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s3">
          <div class="ds-section-head"><h2 id="{SLUG}-s3">80% · 100% · 120%는 매달 떼는 양만 바꿉니다</h2></div>
<p>근로자는 간이세액표 세액의 80%나 120%로 원천징수해 달라고 신청할 수 있습니다(소득세법 시행령 제194조제1항). 1년 세금은 연말정산에서 확정되므로 비율을 바꿔도 1년 동안 내는 세금 총액은 같고, 매달 떼는 양과 연말정산 때 돌려받거나 더 내는 금액만 달라집니다.</p>
<p class="ds-table-lead">월급 350만원, 공제대상 가족 4명(8~20세 자녀 2명) 기준이며 홈택스 간이세액표 조회 결과와 같습니다.</p>
<div class="ds-table-card"><table><thead><tr><th>비율</th><th>소득세</th><th>지방소득세</th><th>합계</th></tr></thead><tbody>{''.join(f'<tr><td>{p}%</td><td>{won(w[0])}</td><td>{won(w[1])}</td><td>{won(sum(w))}</td></tr>' for p, w in zip((80, 100, 120), W350_4))}</tbody></table></div>
      <ul>
        <li>신청은 회사에 소득세 원천징수세액 조정신청서를 내거나, 근로소득자 소득·세액 공제신고서에 비율을 적어 냅니다.</li>
        <li>낸 날 이후 지급하는 급여부터 바뀐 비율이 적용되고, 다시 바꾸지 않으면 그해 말까지 계속 적용됩니다(제194조제3항·제4항).</li>
        <li>시행령은 바꾼 비율을 다른 비율로 다시 바꾸는 신청도 정해 두고 있지만, 홈택스는 "변경한 과세기간에는 재변경 불가"라고 안내합니다. 다시 바꿀 생각이라면 회사 급여 담당자에게 먼저 확인하세요.</li>
        <li>연말정산 때 매번 추가 납부가 나왔다면 120%, 매달 쓸 돈이 빠듯하다면 80%를 고려할 수 있습니다.</li>
      </ul>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s4">
          <div class="ds-section-head"><h2 id="{SLUG}-s4">급여명세서와 숫자가 다를 때 확인할 것</h2></div>
      <ul>
        <li><b>비과세 금액</b>: 식대·자가운전보조금 같은 비과세 금액을 빼지 않고 넣으면 세금이 더 크게 나옵니다.</li>
        <li><b>가족 수·자녀 수</b>: 회사에 신고한 공제대상 가족 수와 자녀 수가 기준입니다. 신고하지 않은 가족은 반영되지 않습니다.</li>
        <li><b>구간</b>: 간이세액표는 월급여를 5천원~2만원 구간으로 나눕니다. 같은 구간 안이면 월급이 조금 달라도 세액이 같습니다. 결과 아래 "내 월급이 걸리는 행"에서 구간을 확인할 수 있습니다.</li>
        <li><b>원천징수 비율</b>: 80%나 120%를 신청해 두었다면 그 비율이 적용됩니다.</li>
        <li><b>상여금·연말정산 달</b>: 상여금을 받은 달과 연말정산 결과가 반영되는 달(보통 2월 또는 3월 급여)은 금액이 다르게 나옵니다.</li>
      </ul>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="{SLUG}-s5">
          <div class="ds-section-head"><h2 id="{SLUG}-s5">자녀 나이 기준이 매달 떼는 세금과 연말정산에서 다릅니다</h2></div>
<p>간이세액표의 자녀 공제는 8세 이상 20세 이하 자녀가 기준입니다. 반면 연말정산 자녀세액공제(소득세법 제59조의2)의 나이 기준은 2026년 4월 법 개정으로 2026년 귀속 9세 이상, 2027년 귀속 10세 이상, 2028년 귀속 11세 이상, 2029년 귀속 12세 이상으로 단계적으로 올라가고, 2030년 귀속부터는 본칙대로 13세 이상입니다. 2017년생 자녀에게는 이 단계적 기준을 적용하지 않으므로(법률 제21548호 부칙 제2조제3항) 본칙의 13세 이상 기준을 따릅니다.</p>
<p>그래서 8세 자녀가 있으면 매달은 자녀 공제만큼 덜 떼지만, 연말정산에서는 자녀세액공제를 받지 못해 그만큼 다시 낼 수 있습니다. 연말정산 결과는 연말정산 계산기로 미리 확인할 수 있습니다.</p>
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
    appliedFrom: '2026년 3월 1일 이후 원천징수분 (소득세법 시행령 별표2, 2026.2.27 개정)',
    exceptions: [
      '상여금을 받은 달은 소득세법 제136조의 상여 원천징수 방식이 따로 적용됩니다',
      '일용근로자는 간이세액표가 아니라 일당 기준 별도 방식으로 원천징수합니다',
      '연말정산 자녀세액공제 나이 기준(2026년 귀속 9세 이상)은 간이세액표 자녀 기준(8세 이상)과 다릅니다',
    ],
    references: [
      {{ name: '소득세법 시행령 제194조·별표2(국가법령정보센터)', url: '{SRC_DECREE}' }},
      {{ name: '국세청 홈택스 근로소득 간이세액표(2026.3.1)', url: '{SRC_TABLE}' }},
      {{ name: '소득세법 제59조의2(국가법령정보센터)', url: '{SRC_LAW}' }},
    ],
    lastReviewed: '{REVIEW}',
  }};
  </script>
  <script src="/assets/trust-block.js"></script>
  <div class="sibling-section ds-section">
    <h2 class="sibling-title">다른 이직/연봉 계산기</h2>
    <div class="sibling-list">
      <a href="/calc/salary/take-home-pay/" class="sibling-link">연봉 실수령액</a>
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
    <p class="ds-footer-copy footer-copy">&copy; 2026 제이퍼 계산기 - 본 결과는 참고용이며 정확한 세액은 전문가에게 문의하세요.</p>
  </div>
</footer>

<script src="/assets/ds/calc-kit.js"></script>
<script src="/assets/salary-tax-table.js"></script>
'''

FAM_OPTIONS = ''.join(f'<option value="{i}"{" selected" if i == 1 else ""}>{i}명{" (본인)" if i == 1 else ""}</option>' for i in range(1, 16))
KID_OPTIONS = ''.join(f'<option value="{i}"{" selected" if i == 0 else ""}>{i}명</option>' for i in range(0, 11))
PAGE_HEAD = PAGE_HEAD.replace('FAM_OPTIONS', FAM_OPTIONS).replace('KID_OPTIONS', KID_OPTIONS)

# 계산 스크립트(중괄호가 많아 f-string 밖에 둔다)
PAGE_JS = r'''<script>
/* 근로소득세 계산기 (data-points §114)
   과세 월급여 = 월급 − 비과세 → JPT_simplifiedTax(별표2 표·1천만원 초과 공식·비고 4, 자녀 공제 포함, 공용 엔진)
   → × 80·100·120% 후 10원 미만 절사 → 지방소득세 10% 10원 미만 절사 (홈택스 조회와 같은 방식) */
var etBasis='month',etPct=100;
var ET_CHIPS={month:[[2500000,'250만'],[3000000,'300만'],[3500000,'350만'],[5000000,'500만']],year:[[30000000,'3천만'],[40000000,'4천만'],[50000000,'5천만'],[70000000,'7천만']]};
function etN(id){var v=parseInt(String(document.getElementById(id).value).replace(/[^0-9]/g,''),10);return isFinite(v)?v:NaN}
function etF(n){return Math.round(n).toLocaleString('ko-KR')+'원'}
function etN0(n){return Math.round(n).toLocaleString('ko-KR')}
function etK(n){
  if(!(n>0))return '';
  var e=Math.floor(n/100000000),m=Math.floor(n%100000000/10000),w=n%10000,s='';
  if(e)s+=e.toLocaleString('ko-KR')+'억 ';if(m)s+=m.toLocaleString('ko-KR')+'만 ';if(w)s+=w.toLocaleString('ko-KR');
  return s.trim()+'원';
}
function etF10(x){return Math.floor(x/10)*10}
function etRow(l,v){return '<div class="result-row"><span class="result-label">'+l+'</span><span class="result-value">'+v+'</span></div>'}
function etWithhold(taxable,fam,kids,pct){var base=JPT_simplifiedTax(taxable,fam,kids);var inc=etF10(base*pct/100);return {inc:inc,loc:etF10(inc/10)}}
function etChips(){
  document.getElementById('et-chips').innerHTML=ET_CHIPS[etBasis].map(function(c){return '<button type="button" class="et-chip" onclick="setEtPay('+c[0]+')">'+c[1]+'</button>'}).join('');
}
function setEtBasis(b,btn){
  if(b===etBasis)return;
  var el=document.getElementById('et-pay'),v=etN('et-pay');
  etBasis=b;
  document.querySelectorAll('#et-basis .seg-btn').forEach(function(x){x.classList.toggle('active',x===btn)});
  document.getElementById('et-pay-label').innerHTML=(b==='month'?'세전 월급':'세전 연봉')+' <span class="label-hint">비과세 포함 금액</span>';
  el.placeholder=b==='month'?'예) 3500000':'예) 42000000';
  if(isFinite(v)&&v>0){var nv=b==='year'?v*12:Math.floor(v/12);el.value=nv.toLocaleString('ko-KR')}
  etChips();calcEt();
}
function setEtPct(p,btn){etPct=p;document.querySelectorAll('#et-pct .seg-btn').forEach(function(x){x.classList.toggle('active',x===btn)});calcEt()}
function setEtPay(n){document.getElementById('et-pay').value=n.toLocaleString('ko-KR');calcEt()}
function setEtFree(n){document.getElementById('et-free').value=n.toLocaleString('ko-KR');calcEt()}
function etTableRow(taxable,fam){
  var T=window.SIMPLIFIED_TAX_TABLE,box=document.getElementById('et-tbl'),title=document.getElementById('et-tbl-title');
  var thou=taxable/1000,cells='',i,lo=-1;
  if(taxable===10000000){
    title.textContent='간이세액표의 1,000만원 행';
    for(i=1;i<=11;i++){cells+='<tr'+((fam===i||(fam>11&&i===11))?' class="is-on"':'')+'><td>'+i+'명'+(i===1?' (본인)':'')+'</td><td>'+JPT_simplifiedTax(taxable,i,0).toLocaleString('ko-KR')+'원</td></tr>'}
    box.innerHTML='<p class="et-hint">월급여가 정확히 10,000천원이면 이 행의 세액을 쓰고, 넘으면 공식으로 계산합니다.</p><table class="et-table"><thead><tr><th>공제대상 가족 수</th><th>세액 (자녀 공제 전)</th></tr></thead><tbody>'+cells+'</tbody></table>';return;
  }
  if(thou>=10000){
    title.textContent='월급여 1,000만원 초과는 표 대신 공식으로 계산합니다';
    box.innerHTML='<p class="et-hint">1,000만원일 때 세액에 초과 금액 구간별 금액을 더합니다. 1,000만원 초과 1,400만원 이하는 초과 금액의 98%에 35%를 곱하고 25,000원을 더하며, 이후 38%·40%·42%·45% 구간이 이어집니다(별표2). 결과는 10원 미만을 버립니다.</p>';return;
  }
  title.textContent='간이세액표에서 내 월급이 걸리는 행';
  if(thou<1060){box.innerHTML='<p class="et-hint">월급여 106만원 미만은 가족 수와 관계없이 소득세가 없습니다.</p>';return}
  for(i=0;i<T.length;i++){if(T[i][0]<=thou)lo=i;else break}
  var a=T[lo][0],b=(lo+1<T.length)?T[lo+1][0]:10000;
  for(i=1;i<=11;i++){cells+='<tr'+((fam===i||(fam>11&&i===11))?' class="is-on"':'')+'><td>'+i+'명'+(i===1?' (본인)':'')+'</td><td>'+(T[lo][i]?T[lo][i].toLocaleString('ko-KR')+'원':'0원')+'</td></tr>'}
  box.innerHTML='<p class="et-hint">월급여 '+a.toLocaleString('ko-KR')+'천원 이상 '+b.toLocaleString('ko-KR')+'천원 미만 구간</p><table class="et-table"><thead><tr><th>공제대상 가족 수</th><th>세액 (자녀 공제 전)</th></tr></thead><tbody>'+cells+'</tbody></table>'+(fam>11?'<p class="et-hint">가족 12명 이상은 11명 세액에서 (10명 세액 − 11명 세액) × 초과 인원을 뺍니다(별표2 비고 4).</p>':'');
}
function calcEt(){
  var res=document.getElementById('et-result'),warn=document.getElementById('et-warn'),rows=[];warn.style.display='none';
  var pay=etN('et-pay'),free=etN('et-free');if(!isFinite(free))free=0;
  var fam=parseInt(document.getElementById('et-fam').value,10)||1,kids=parseInt(document.getElementById('et-kids').value,10)||0;
  document.getElementById('et-read').textContent=isFinite(pay)&&pay>0?('= '+etK(pay)+(etBasis==='year'?' (월 '+etK(Math.floor(pay/12))+')':'')):'';
  if(!isFinite(pay)||pay<=0){res.classList.remove('show');return}
  var month=etBasis==='year'?Math.floor(pay/12):pay;
  if(free>month){warn.textContent='비과세 금액이 월급보다 클 수 없습니다.';warn.style.display='block';res.classList.remove('show');return}
  if(kids>=fam){warn.textContent='자녀 수는 본인을 포함한 가족 수보다 적어야 합니다. 가족 수에 자녀와 본인을 모두 넣어 주세요.';warn.style.display='block';res.classList.remove('show');return}
  var taxable=month-free;
  var base=JPT_simplifiedTax(taxable,fam,0),credit=base-JPT_simplifiedTax(taxable,fam,kids),full=base-credit;
  var cur=etWithhold(taxable,fam,kids,etPct),sum=cur.inc+cur.loc;
  document.getElementById('et-label').textContent='매달 떼는 세금 ('+etPct+'%)';
  document.getElementById('et-main').textContent=etF(sum);
  document.getElementById('et-sub').textContent=sum?('소득세 '+etF(cur.inc)+' + 지방소득세 '+etF(cur.loc)+' · 12개월이면 '+etF(sum*12)):'이 월급과 가족 수에서는 원천징수할 소득세가 없습니다';
  if(etBasis==='year')rows.push(etRow('월급 (연봉 ÷ 12)',etF(month)));
  else rows.push(etRow('세전 월급',etF(month)));
  if(free)rows.push(etRow('비과세 제외',' − '+etF(free)));
  rows.push(etRow('간이세액표 월급여액 (과세 대상)',etF(taxable)));
  rows.push(etRow('간이세액표 세액 (가족 '+fam+'명)',etF(base)));
  if(kids)rows.push(etRow('8~20세 자녀 '+kids+'명 공제',credit?(' − '+etF(credit)):'0원 (뺄 세액 없음)'));
  if(etPct!==100)rows.push(etRow('100% 기준 소득세',etF(full)));
  rows.push(etRow('소득세 ('+etPct+'%)',etF(cur.inc)));
  rows.push(etRow('지방소득세 (소득세의 10%)',etF(cur.loc)));
  rows.push('<div class="result-row result-total-row"><span class="result-total-label">매달 합계</span><span class="result-total-value">'+etF(sum)+'</span></div>');
  document.getElementById('et-rows').innerHTML=rows.join('');
  var cmp='<thead><tr><th>비율</th><th>소득세</th><th>지방소득세</th><th>매달 합계<span class="et-yr">12개월 합계</span></th></tr></thead><tbody>';
  [80,100,120].forEach(function(p){var w=etWithhold(taxable,fam,kids,p),s=w.inc+w.loc;cmp+='<tr'+(p===etPct?' class="is-on"':'')+'><td>'+p+'%</td><td>'+etN0(w.inc)+'</td><td>'+etN0(w.loc)+'</td><td>'+etN0(s)+'<span class="et-yr">'+etN0(s*12)+'</span></td></tr>'});
  document.getElementById('et-cmp').innerHTML=cmp+'</tbody>';
  etTableRow(taxable,fam);
  res.classList.add('show');
}
function submitEt(){
  var el=document.getElementById('et-pay');if(!el.value&&window.DSCalc&&DSCalc.need){DSCalc.need(el,'월급을 입력해 주세요.');return}
  calcEt();
}
etChips();calcEt();
</script>
'''

PAGE_TAIL = f'''<script src="/assets/calc-validate.js"></script>
<script src="/assets/calc-result-tools.js"></script>
<script src="/assets/calc-registry.js"></script>
<script src="/assets/ds/site-shell.js"></script>
<script>
window.ARTICLE_INFO_CONFIG = {{
  author: '제이퍼 계산기 편집팀',
  reviewBasis: "소득세법 시행령 제194조·별표2(2026.2.27 개정), 지방세법 제103조의13, 국고금 관리법 제47조, 소득세법 제59조의2·부칙(법률 제21548호), 국세청 홈택스 근로소득 간이세액표 조회",
  basisDate: '2026년 3월 1일 시행 간이세액표 기준',
  referenceOrg: "국가법령정보센터·국세청",
  lastReviewed: '{REVIEW}',
  category: 'salary'
}};
</script>
<script src="/assets/blog-article-info.js"></script>
<script src="/assets/blog-review-footer.js"></script>
<script>
  // 새 틀 연결: 결과 바 · 결과 복사 · 신뢰 블록 배치
  DSCalc.auto({{"card": "et-result", "required": ["et-pay"], "waitText": "월급을 입력하면 계산됩니다", "nextBox": "#{SLUG}-next", "next": []}});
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
for p in EX_PAY: print(' ', man(p), [sum(withhold(p, f, k, 100)) for f, k, _ in EX_COLS])
print('  400만 80% 1년 덜 떼는 돈', D400)
