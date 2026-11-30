"""로또 세금(복권 당첨금 실수령액) 계산기 페이지 생성기 (2026-11-30 신설).
원본 백업(orig)이 없는 완성형 페이지라 이 스크립트가 원본이다. 고친 뒤: python3 -I design/tools/gen_lotto_tax.py → build_all(하단 목록·?v= 는 그쪽이 맞춘다)
근거: data-points.md §100 (소득세법 제21조①2호·제14조③8호 라목·제84조 2호·제129조①6호, 지방세법 제103조의13, 동행복권 FAQ "당첨금 세금은 얼마나 되나요?")
규칙: 당첨금 건별 200만원 이하 비과세. 초과하면 (당첨금 − 구입비) 중 3억원까지 22%(소득세 20% + 지방소득세 2%), 3억원 초과분 33%(30% + 3%).
      연금복권720+ 연금식 당첨금은 매월 지급액에 22%(구입비는 첫 달에만 차감) - 동행복권 안내 기준.
끝수: 동행복권 공식 예시가 원 단위 그대로라 절사하지 않는다."""
import json, os, html
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(SITE, 'calc', 'finance', 'lotto-tax', 'index.html')
REVIEW = '2026.11.30'
SRC_FAQ = 'https://www.dhlottery.co.kr/faq/home'
SRC_GUIDE = 'https://www.dhlottery.co.kr/guide/wnrGuide'
SRC_LAW = 'https://www.law.go.kr/법령/소득세법'
EXEMPT = 2_000_000; STEP = 300_000_000

def lotto(prize, cost=1000):
    """(과세대상금, 3억까지 세금, 초과분 세금, 총 세금, 실수령)"""
    if prize <= EXEMPT: return (0, 0, 0, 0, prize)
    t = max(prize - cost, 0); base = min(t, STEP); over = max(t - STEP, 0)
    a = base * 22 // 100; b = over * 33 // 100
    return (t, a, b, a + b, prize - a - b)

PENSION = {  # key: (이름, [(월 지급액, 개월수)...], 구입비)
    'p1': ('1등 (월 700만원 × 20년)', [(7_000_000, 240)], 1000),
    'p2': ('2등·보너스 (월 100만원 × 10년)', [(1_000_000, 120)], 1000),
    'set': ('1등 + 2등 4매 (세트 구매, 월 1,100만원 × 10년 후 월 700만원 × 10년)', [(11_000_000, 120), (7_000_000, 120)], 5000),
}
def pension(key):
    _, phases, cost = PENSION[key]
    gross = sum(m * n for m, n in phases); tax = 0; first = True; rows = []
    for m, n in phases:
        if first:
            t1 = (m - cost) * 22 // 100; tax += t1 + (n - 1) * (m * 22 // 100); rows.append((m, n, t1, m * 22 // 100)); first = False
        else:
            tax += n * (m * 22 // 100); rows.append((m, n, None, m * 22 // 100))
    return gross, tax, gross - tax, rows

# 공식 예시와 대조(틀리면 생성 중단)
assert lotto(1_000_000_000) == (999_999_000, 66_000_000, 230_999_670, 296_999_670, 703_000_330)
assert pension('p1')[:3] == (1_680_000_000, 369_599_780, 1_310_400_220)
assert pension('p2')[:3] == (120_000_000, 26_399_780, 93_600_220)
assert pension('set')[:3] == (2_160_000_000, 475_198_900, 1_684_801_100)

def esc(t): return html.escape(t, quote=False)
def attr(t): return html.escape(t, quote=True)
def won(n): return f'{n:,}원'
def kor(n):
    """억·만 단위 표기(표 제목용)"""
    e, m = divmod(n, 100_000_000); m //= 10_000
    return (f'{e}억' if e else '') + (f' {m:,}만' if m and e else f'{m:,}만' if m else '') + '원'

EX_PRIZES = [1_500_000, 2_000_000, 30_000_000, 300_000_000, 500_000_000, 1_000_000_000, 2_000_000_000, 3_000_000_000]
def ex_rows():
    r = []
    for p in EX_PRIZES:
        t, a, b, tax, net = lotto(p)
        rate = f'{tax / p * 100:.1f}%' if tax else '0%'
        r.append(f'<tr><td>{kor(p)}</td><td>{won(tax) if tax else "0원 (비과세)"}</td><td>{won(net)}</td><td>{rate}</td></tr>')
    return ''.join(r)
def pen_rows():
    r = []
    for k in ('p1', 'p2', 'set'):
        name, phases, cost = PENSION[k]; gross, tax, net, rows = pension(k)
        m0, n0, t1, tm = rows[0]
        r.append(f'<tr><td>{esc(name)}</td><td>{won(m0 - tm)}</td><td>{won(gross)}</td><td>{won(tax)}</td><td>{won(net)}</td></tr>')
    return ''.join(r)

L20 = lotto(2_000_000_000); L5 = lotto(500_000_000); L3 = lotto(30_000_000)
P1 = pension('p1'); P2 = pension('p2')
FAQ = [
    ('로또 1등에 당첨되면 세금은 몇 %인가요?',
     f'당첨금 전체에 33%가 붙는 것이 아니라 구간별로 나눠 계산합니다. 구입비를 뺀 금액 중 3억원까지는 22%(소득세 20% + 지방소득세 2%), 3억원을 넘는 부분에만 33%(소득세 30% + 지방소득세 3%)를 적용합니다. 예를 들어 1인당 당첨금이 20억원이면 세금은 {won(L20[3])}, 실수령액은 {won(L20[4])}입니다. 당첨금 대비 세금 비율은 약 {L20[3] / 2_000_000_000 * 100:.1f}%입니다.'),
    ('당첨금이 200만원 이하면 세금이 없나요?',
     '없습니다. 소득세법 제84조는 복권 당첨금이 건별로 200만원 이하이면 소득세를 과세하지 않도록 정하고 있고, 이 기준은 2023년 1월 1일 이후 지급받는 당첨금부터 적용됩니다. 로또 4등 5만원과 5등 5천원은 세금이 없고, 3등은 회차마다 당첨금이 달라 200만원을 넘는 회차에만 22%가 붙습니다. 200만원을 넘으면 넘는 부분만이 아니라 구입비를 뺀 당첨금 전체가 과세 대상이 됩니다.'),
    ('연금복권은 세금을 어떻게 떼나요?',
     f'연금식 당첨금은 매월 지급액에 22%를 적용합니다. 동행복권 안내 기준으로 1등(월 700만원 × 20년)은 매월 154만원을 떼고 546만원을 받으며, 20년 총 실수령액은 {won(P1[2])}입니다. 2등과 보너스(월 100만원 × 10년)는 매월 22만원을 떼고 78만원을 받아 10년 총 실수령액이 {won(P2[2])}입니다. 구입비 1,000원은 첫 달에만 빼고 계산합니다.'),
    ('복권 당첨금도 5월에 종합소득세 신고를 해야 하나요?',
     '하지 않습니다. 복권 당첨금은 기타소득이지만 소득세법 제14조 제3항에 따라 분리과세되어 종합소득 과세표준에 합산하지 않습니다. 당첨금을 받을 때 세금을 원천징수하는 것으로 납세가 끝납니다.'),
    ('1등 당첨자가 여러 명이면 세금은 어떻게 계산하나요?',
     '각자 받는 당첨금을 기준으로 계산합니다. 로또 1등·2등·3등 당첨금은 등위별 금액을 당첨자 수로 나누어 지급하고, 세금은 그렇게 나눈 뒤 복권 1매마다 받는 금액에 적용합니다. 이 계산기에는 1인당 받는 당첨금을 넣으면 됩니다.'),
    ('당첨금은 언제까지, 어디서 받나요?',
     '지급 개시일부터 1년 안에 받아야 하고, 기한이 지나면 받을 수 없습니다. 로또 1등은 NH농협은행 본점, 2등과 3등은 NH농협은행 전국 지점, 4등과 5등은 복권 판매점에서 받습니다. 인터넷으로 구매한 복권의 200만원 이하 당첨금은 예치금 계좌로 자동 입금됩니다. 지급 기한의 마지막 날이 은행 영업일이 아니면 다음 영업일까지입니다.'),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
faq_html = '\n'.join(
    f'<details class="faq-item"><summary><h3>{esc(q)}</h3><svg class="ds-i ds-faq-chev" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-down"></use></svg></summary>\n              <p>{esc(a)}</p>\n            </details>'
    for q, a in FAQ)

NAME = '로또 세금 계산기'
TITLE = '로또 세금 계산기 - 당첨금 실수령액, 3억 초과분 33%·연금복권 22% | 제이퍼 계산기'
DESC = f'로또 당첨금을 넣으면 세금과 실수령액을 바로 계산합니다. 200만원 이하는 비과세, 3억원까지 22%, 3억원 초과분만 33%입니다. 20억원 당첨이면 실수령 {won(L20[4])}, 연금복권 1등은 매월 546만원을 받습니다.'
OG_DESC = '로또·연금복권 당첨금의 세금과 실수령액을 소득세법 기준으로 계산합니다. 200만원 이하 비과세, 3억원까지 22%, 초과분 33%.'
BASIS = '소득세법 제84조(건별 200만원 이하 비과세)·제129조(기타소득 20%, 3억원 초과분 30%)·지방세법 제103조의13(소득세의 10%), 구입비 차감과 구간 계산은 동행복권 공식 예시 기준'
pen_js = json.dumps({k: {'name': v[0], 'phases': v[1], 'cost': v[2]} for k, v in PENSION.items()}, ensure_ascii=False)

PAGE = f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{attr(DESC)}" />
  <link rel="icon" href="/assets/logo.svg" type="image/svg+xml" />
  <link rel="canonical" href="https://www.jptcalc.kr/calc/finance/lotto-tax/" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{NAME}" />
  <meta property="og:description" content="{attr(OG_DESC)}" />
  <meta property="og:url" content="https://www.jptcalc.kr/calc/finance/lotto-tax/" />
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
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": "https://www.jptcalc.kr/calc/finance/lotto-tax/", "description": OG_DESC, "applicationCategory": "FinanceApplication", "operatingSystem": "All", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "홈", "item": "https://www.jptcalc.kr/"}, {"@type": "ListItem", "position": 2, "name": "금융·이자 계산기", "item": "https://www.jptcalc.kr/calc/finance/"}, {"@type": "ListItem", "position": 3, "name": NAME, "item": "https://www.jptcalc.kr/calc/finance/lotto-tax/"}]}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
/* 로또 세금 계산기 고유 부품(토큰만 사용) */
.lt-modes {{ display: flex; gap: var(--space-2); }}
.lt-modes .seg-btn {{ flex: 1 1 0; border: 1px solid var(--line); border-radius: var(--radius-md); min-height: var(--h-seg); }}
.lt-modes .seg-btn:first-child {{ border-left: 1px solid var(--line); }}
.lt-modes .seg-btn.active {{ border-color: var(--blue); background: var(--primary-tint); color: var(--text); }}
.lt-chips {{ display: flex; flex-wrap: wrap; gap: var(--space-2); margin-top: var(--space-2); }}
.lt-chip {{ min-height: var(--h-chip); padding: 0 var(--space-3); border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--text); font: inherit; font-size: var(--fs-meta); cursor: pointer; }}
.lt-hint {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--text-sub); }}
.lt-read {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--blue); font-weight: var(--fw-label); min-height: 1.4em; }}
.lt-warn {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--warn-text); }}
  </style>
</head>
<body data-cat="finance" style="--cat: var(--c-finance)">
<header id="ds-site-header" class="ds-header">
  <div class="ds-container"><div class="ds-header-inner">
    <a class="ds-logo" href="/"><span class="ds-logo-text">제이퍼계산기</span></a>
    <nav class="ds-header-nav" aria-label="주 메뉴"><a href="/#situations">상황별</a><a href="/#categories" aria-current="page">카테고리</a><a href="/blog/">블로그</a></nav>
  </div></div>
</header>

<div class="ds-hero ds-hero--calc">
  <div class="ds-container ds-hero-inner">
    <div class="page-header">
      <div class="breadcrumb ds-crumbs"><a href="/">홈</a> &rsaquo; <a href="/calc/finance/">금융·이자 계산기</a> &rsaquo; {NAME}</div>
      <div class="page-badge">로또·연금복권 실수령액</div>
      <div class="ds-title-row">
        <span class="ds-cat-ico ds-title-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-piggy-bank"></use></svg></span>
        <h1 class="page-title">{NAME}</h1>
        <div class="ds-trust-chips" aria-label="기준 정보">
          <span class="ds-trust-chip">소득세법 기준</span>
          <span class="ds-trust-chip">{REVIEW} 검토</span>
        </div>
      </div>
      <p class="page-subtitle">당첨금을 넣으면 세금과 실수령액을 구간별로 계산합니다</p>
    </div>
  </div>
</div>

<main class="page-wrap ds-main ds-container">
  <div class="ds-calc">
    <section class="ds-calc-input" aria-labelledby="ds-h-input">
      <h2 class="ds-col-title" id="ds-h-input">계산 입력</h2>
      <div class="ds-input-card">
<div class="card">
      <div class="field-label ds-group-label">복권 종류</div>
      <div class="lt-modes" id="lt-mode" role="group" aria-label="복권 종류"><button type="button" class="seg-btn active" data-mode="lotto" onclick="setLtMode('lotto',this)">로또·일시금</button><button type="button" class="seg-btn" data-mode="pension" onclick="setLtMode('pension',this)">연금복권720+</button></div>
    </div>
    <div class="card">
      <div id="lt-in-lotto">
        <div class="field"><div class="field-label">당첨금 <span class="label-hint">1인당 받는 금액</span></div><div class="input-wrap"><input type="text" inputmode="numeric" autocomplete="off" data-ds-num id="lt-prize" placeholder="예) 2000000000" oninput="calcLt()" aria-label="당첨금" /><span class="unit">원</span></div>
          <div class="lt-read" id="lt-read"></div>
          <div class="lt-chips" role="group" aria-label="당첨금 예시"><button type="button" class="lt-chip" onclick="setLtPrize(1500000)">150만</button><button type="button" class="lt-chip" onclick="setLtPrize(50000000)">5천만</button><button type="button" class="lt-chip" onclick="setLtPrize(1000000000)">10억</button><button type="button" class="lt-chip" onclick="setLtPrize(2000000000)">20억</button><button type="button" class="lt-chip" onclick="setLtPrize(3000000000)">30억</button></div>
        </div>
        <div class="field"><div class="field-label">복권 구입비 <span class="label-hint">로또 1게임 1,000원</span></div><div class="input-wrap"><input type="text" inputmode="numeric" autocomplete="off" data-ds-num id="lt-cost" value="1,000" oninput="calcLt()" aria-label="복권 구입비" /><span class="unit">원</span></div></div>
        <p class="lt-hint">1등 당첨자가 여러 명이면 당첨자 수로 나눈 1인당 당첨금을 넣으세요.</p>
      </div>
      <div id="lt-in-pension" style="display:none">
        <div class="field"><div class="field-label">당첨 등위</div><select id="lt-pen" onchange="calcLt()" aria-label="연금복권 당첨 등위"><option value="p1">1등 (월 700만원 × 20년)</option><option value="p2">2등·보너스 (월 100만원 × 10년)</option><option value="set">1등 + 2등 4매 (세트 구매)</option></select></div>
        <p class="lt-hint">연금복권 3등(100만원) 이하는 일시금이고 200만원 이하라 세금이 없습니다.</p>
      </div>
      <div id="lt-warn" class="lt-warn" style="display:none"></div>
    </div>

        <button type="button" class="ds-btn-calc" data-calc-submit="submitLt" data-result="lt-result" data-required="">계산하기</button>
      </div>
    </section>

    <section class="ds-calc-result" aria-labelledby="ds-h-result">
      <h2 class="ds-col-title" id="ds-h-result">계산 결과</h2>
      <div class="result-card ds-wrap" id="lt-result"><div class="result-highlight"><div class="rh-label" id="lt-label">실수령액</div><div class="rh-value" id="lt-main">-</div><div class="rh-sub" id="lt-sub">-</div></div>
        <div id="lt-rows"></div>
        <p class="result-note" id="lt-note">※ 소득세법상 원천징수 세율로 계산한 값입니다. 구입비 차감과 구간 계산은 동행복권 공식 예시와 같은 방식이며, 실제 지급 때 원 단위 끝수는 다를 수 있습니다.</p>
        <div class="ds-result-actions">
          <button type="button" class="ds-btn-outline" onclick="DSCalc.copy('lt-result')"><svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-copy"></use></svg>결과 복사</button>
          <a class="ds-btn-primary" id="ds-primary-next" href="/calc/finance/deposit/">예금 이자 계산 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-right"></use></svg></a>
        </div>
      </div>

      <div class="ds-result-empty">
        <div class="ds-rbox is-ghost"><span class="ds-result-label">실수령액</span><span class="ds-result-number">--원</span><span class="ds-ghost-msg">당첨금을 입력하면 계산됩니다</span></div>
      </div>
    </section>

    <section class="ds-calc-next" aria-labelledby="ds-h-next">
      <h2 class="ds-col-title" id="ds-h-next">이어서 계산</h2>
      <div class="ds-next" id="lotto-tax-next">
        <a class="ds-next-card" href="/calc/finance/deposit/" data-next="deposit"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-piggy-bank"></use></svg></span><span class="ds-next-body"><b>예금 이자 계산기</b><span>받은 돈을 예금에 넣었을 때 세후 이자</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
        <a class="ds-next-card" href="/calc/realestate/gift/" data-next="gift"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-house"></use></svg></span><span class="ds-next-body"><b>증여세 계산기</b><span>당첨금을 가족에게 나눠 줄 때 증여세</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
      </div>

    </section>
  </div>
  <div class="adfit-slot ds-ad">
    <ins class="kakao_ad_area" style="display:none" data-ad-unit="DAN-hNe8uZYR1mwCNEke" data-ad-width="300" data-ad-height="250"></ins>
    <script async type="text/javascript" src="//t1.kakaocdn.net/kas/static/ba.min.js"></script>
  </div>

  <section class="ds-basis" aria-labelledby="ds-h-basis">
    <h2 class="ds-block-title" id="ds-h-basis">계산 근거</h2>
    <div class="ds-basis-card">{esc(BASIS)} <a href="{SRC_FAQ}" target="_blank" rel="noopener">동행복권 자주 묻는 질문 확인 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-up-right"></use></svg></a></div>
  </section>

  <div class="ds-calc-flow">

      <nav class="ds-toc" aria-label="이 페이지 내용">
        <a href="#lotto-tax-s1">세율 구조</a><a href="#lotto-tax-s2">당첨금별 실수령</a><a href="#lotto-tax-s3">연금복권</a><a href="#lotto-tax-s4">수령 방법</a><a href="#lotto-tax-s5">확인할 점</a><a href="#lotto-tax-faq">FAQ</a>
      </nav>

  <div class="guide-section">
        <section class="ds-section ds-prose" aria-labelledby="lotto-tax-s1">
          <div class="ds-section-head"><h2 id="lotto-tax-s1">로또 세금은 구간별로 계산합니다</h2></div>
<p>복권 당첨금은 소득세법상 기타소득입니다. 당첨금을 받을 때 세금을 미리 떼는 원천징수로 끝나고, 세율은 금액 구간에 따라 다릅니다. 흔히 "3억원이 넘으면 33%"라고 하지만 당첨금 전체에 33%가 붙는 것은 아닙니다. 3억원까지는 22%, 3억원을 넘는 부분에만 33%를 적용합니다.</p>
<div class="ds-table-card"><table><thead><tr><th>구간</th><th>세율</th><th>구성</th></tr></thead><tbody><tr><td>당첨금 건별 200만원 이하</td><td>0%</td><td>비과세 (소득세법 제84조)</td></tr><tr><td>구입비를 뺀 금액 중 3억원까지</td><td>22%</td><td>소득세 20% + 지방소득세 2%</td></tr><tr><td>3억원을 넘는 부분</td><td>33%</td><td>소득세 30% + 지방소득세 3%</td></tr></tbody></table></div>
      <ul>
        <li>과세 대상 금액은 당첨금에서 복권 구입비를 뺀 금액입니다. 로또는 1게임 1,000원입니다.</li>
        <li>200만원 기준은 구입비를 빼기 전 당첨금으로 판정합니다. 200만원을 넘으면 구입비를 뺀 당첨금 전체에 세금을 계산합니다.</li>
        <li>지방소득세는 소득세의 10%입니다. 그래서 20%는 22%, 30%는 33%가 됩니다.</li>
      </ul>
<p>동행복권이 안내하는 10억원 당첨 예시는 다음과 같습니다. 과세 대상 금액은 1,000,000,000원에서 구입비 1,000원을 뺀 999,999,000원이고, 3억원까지 22%인 66,000,000원과 3억원 초과분 699,999,000원의 33%인 230,999,670원을 더해 세금이 296,999,670원, 실수령액이 703,000,330원입니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="lotto-tax-s2">
          <div class="ds-section-head"><h2 id="lotto-tax-s2">당첨금별 세금과 실수령액</h2></div>
<p class="ds-table-lead">이 페이지의 계산기와 같은 식으로 계산한 값입니다(구입비 1,000원).</p>
<div class="ds-table-card"><table><thead><tr><th>1인당 당첨금</th><th>세금</th><th>실수령액</th><th>세금 비율</th></tr></thead><tbody>{ex_rows()}</tbody></table></div>
      <p>3억원을 넘으면 넘는 부분에만 33%가 붙기 때문에, 당첨금이 커질수록 세금 비율은 33%에 가까워지지만 33%가 되지는 않습니다. 3,000만원이면 세금이 {won(L3[3])}이고, 5억원이면 {won(L5[3])}으로 당첨금의 약 {L5[3] / 500_000_000 * 100:.1f}%입니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="lotto-tax-s3">
          <div class="ds-section-head"><h2 id="lotto-tax-s3">연금복권720+는 매월 22%</h2></div>
<p>연금복권의 연금식 당첨금(1등 20년, 2등·보너스 10년)은 매월 나눠 받고, 동행복권 안내에 따르면 매월 지급하는 당첨금에 22%를 적용합니다. 총액이 3억원을 넘어도 매월 지급액 기준이라 33% 구간이 없습니다. 구입비는 첫 달에만 뺍니다.</p>
<div class="ds-table-card"><table><thead><tr><th>등위</th><th>매월 실수령 (둘째 달부터)</th><th>당첨금 총액</th><th>세금 총액</th><th>실수령 총액</th></tr></thead><tbody>{pen_rows()}</tbody></table></div>
      <p>세트 구매로 1등과 2등 4매에 함께 당첨되면 처음 10년은 월 1,100만원, 이후 10년은 월 700만원을 받습니다. 3등(100만원) 이하는 일시금으로 받고 200만원 이하라 세금이 없습니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="lotto-tax-s4">
          <div class="ds-section-head"><h2 id="lotto-tax-s4">당첨금 받는 곳과 기한</h2></div>
<div class="ds-table-card"><table><thead><tr><th>로또 등위</th><th>당첨금</th><th>받는 곳</th></tr></thead><tbody><tr><td>1등</td><td>회차마다 다름</td><td>NH농협은행 본점</td></tr><tr><td>2등·3등</td><td>회차마다 다름</td><td>NH농협은행 전국 지점</td></tr><tr><td>4등</td><td>50,000원</td><td>복권 판매점</td></tr><tr><td>5등</td><td>5,000원</td><td>복권 판매점</td></tr></tbody></table></div>
      <p>당첨금은 해당 회차 지급 개시일부터 1년 안에 받아야 합니다(복권 및 복권기금법 제9조). 마지막 날이 은행 영업일이 아니면 다음 영업일까지입니다. 인터넷으로 구매한 복권의 200만원 이하 당첨금은 예치금 계좌로 자동 입금됩니다. 당첨금이 200만원을 넘으면 복권 뒷면에 성명과 주민등록번호를 적고 서명한 뒤 청구합니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="lotto-tax-s5">
          <div class="ds-section-head"><h2 id="lotto-tax-s5">이것만은 확인하세요</h2></div>
      <ul>
        <li>복권 당첨금은 분리과세라 종합소득에 합산하지 않습니다. 원천징수로 납세가 끝나므로 5월에 따로 신고하지 않습니다.</li>
        <li>당첨금을 가족이나 다른 사람에게 나눠 주면 증여세가 따로 생길 수 있습니다. 당첨금 세금과는 별개입니다.</li>
        <li>1등 당첨자가 여러 명이면 당첨금을 당첨자 수로 나눈 뒤 각자 받는 금액으로 세금을 계산합니다.</li>
        <li>비거주자는 거주국과의 조세조약에 따라 세율이 정해집니다. 국내 거주자인 외국인은 내국인과 같은 세율입니다.</li>
        <li>실제 지급액의 원 단위 끝수는 이 계산과 다를 수 있습니다.</li>
      </ul>
        </section>
        <section class="ds-section faq-card" aria-labelledby="lotto-tax-faq">
          <div class="ds-section-head"><h2 id="lotto-tax-faq">자주 묻는 질문</h2></div>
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
    appliedFrom: '2023년 1월 1일 (200만원 비과세 기준)',
    exceptions: [
      '비거주자는 거주국과의 조세조약에 따라 세율이 정해집니다',
      '당첨금을 다른 사람에게 나눠 주면 증여세가 따로 생길 수 있습니다',
      '연금복권 연금식 당첨금은 매월 지급액에 22%를 적용합니다(동행복권 안내 기준)',
    ],
    references: [
      {{ name: '동행복권 자주 묻는 질문(dhlottery.co.kr)', url: '{SRC_FAQ}' }},
      {{ name: '동행복권 당첨자 가이드', url: '{SRC_GUIDE}' }},
      {{ name: '소득세법(국가법령정보센터)', url: '{SRC_LAW}' }},
    ],
    lastReviewed: '{REVIEW}',
  }};
  </script>
  <script src="/assets/trust-block.js"></script>
  <div class="sibling-section ds-section">
    <h2 class="sibling-title">다른 금융·이자 계산기</h2>
    <div class="sibling-list">
      <a href="/calc/finance/deposit/" class="sibling-link">예금 이자</a>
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
<script>
/* 로또 세금 계산기 (data-points §100)
   200만원 이하 비과세(제84조), (당첨금 − 구입비) 중 3억원까지 22%·초과분 33%(제129조 + 지방소득세 10%)
   연금복권 연금식: 매월 지급액 × 22%, 구입비는 첫 달만 차감(동행복권 FAQ 예시와 같은 식) */
var LT_PEN={pen_js};
var ltMode='lotto';
function ltN(id){{var v=parseInt(String(document.getElementById(id).value).replace(/[^0-9]/g,''),10);return isFinite(v)?v:NaN}}
function ltF(n){{return Math.round(n).toLocaleString('ko-KR')+'원'}}
function ltKor(n){{
  if(!(n>0))return '';
  var e=Math.floor(n/100000000),m=Math.floor(n%100000000/10000),w=n%10000,s='';
  if(e)s+=e.toLocaleString('ko-KR')+'억 ';if(m)s+=m.toLocaleString('ko-KR')+'만 ';if(w)s+=w.toLocaleString('ko-KR');
  return '= '+s.trim()+'원';
}}
function ltPct(a,b){{return b>0?(a/b*100).toFixed(1)+'%':'0%'}}
function ltRow(l,v){{return '<div class="result-row"><span class="result-label">'+l+'</span><span class="result-value">'+v+'</span></div>'}}
function ltLotto(prize,cost){{
  if(prize<=2000000)return {{taxable:0,a:0,b:0,tax:0,net:prize,free:true}};
  var t=Math.max(prize-cost,0),base=Math.min(t,300000000),over=Math.max(t-300000000,0);
  var a=Math.floor(base*22/100),b=Math.floor(over*33/100);
  return {{taxable:t,base:base,over:over,a:a,b:b,tax:a+b,net:prize-a-b,free:false}};
}}
function ltPension(key){{
  var p=LT_PEN[key],gross=0,tax=0,first=true,rows=[];
  p.phases.forEach(function(ph){{
    var m=ph[0],n=ph[1],tm=Math.floor(m*22/100);gross+=m*n;
    if(first){{var t1=Math.floor((m-p.cost)*22/100);tax+=t1+(n-1)*tm;rows.push({{m:m,n:n,t1:t1,tm:tm}});first=false}}
    else{{tax+=n*tm;rows.push({{m:m,n:n,t1:null,tm:tm}})}}
  }});
  return {{gross:gross,tax:tax,net:gross-tax,rows:rows,cost:p.cost}};
}}
function setLtMode(m,btn){{
  ltMode=m;
  document.querySelectorAll('#lt-mode .seg-btn').forEach(function(b){{b.classList.toggle('active',b===btn)}});
  document.getElementById('lt-in-lotto').style.display=m==='lotto'?'':'none';
  document.getElementById('lt-in-pension').style.display=m==='pension'?'':'none';
  calcLt();
}}
function setLtPrize(n){{var el=document.getElementById('lt-prize');el.value=n.toLocaleString('ko-KR');calcLt()}}
function calcLt(){{
  var res=document.getElementById('lt-result'),warn=document.getElementById('lt-warn'),rows=[];warn.style.display='none';
  if(ltMode==='lotto'){{
    var prize=ltN('lt-prize'),cost=ltN('lt-cost');if(!isFinite(cost))cost=0;
    document.getElementById('lt-read').textContent=isFinite(prize)?ltKor(prize):'';
    if(!isFinite(prize)||prize<=0){{res.classList.remove('show');return}}
    if(prize>2000000&&cost>prize){{warn.textContent='구입비가 당첨금보다 클 수 없습니다.';warn.style.display='block';res.classList.remove('show');return}}
    var r=ltLotto(prize,cost);
    document.getElementById('lt-label').textContent='실수령액';
    document.getElementById('lt-main').textContent=ltF(r.net);
    if(r.free){{
      document.getElementById('lt-sub').textContent='200만원 이하라 세금이 없습니다';
      rows.push(ltRow('당첨금',ltF(prize)));rows.push(ltRow('세금','0원 (비과세)'));
    }}else{{
      document.getElementById('lt-sub').textContent='세금 '+ltF(r.tax)+' (당첨금의 '+ltPct(r.tax,prize)+')';
      rows.push(ltRow('당첨금',ltF(prize)));
      rows.push(ltRow('과세 대상 금액 (구입비 차감)',ltF(r.taxable)));
      rows.push(ltRow('3억원까지 22%',ltF(r.a)));
      if(r.over>0)rows.push(ltRow('3억원 초과분 '+ltF(r.over)+'의 33%',ltF(r.b)));
      var inc=Math.floor(r.base*20/100)+Math.floor(r.over*30/100);
      rows.push(ltRow('소득세',ltF(inc)));
      rows.push(ltRow('지방소득세',ltF(r.tax-inc)));
      rows.push(ltRow('세금 합계',ltF(r.tax)));
    }}
  }}else{{
    var k=document.getElementById('lt-pen').value,p=ltPension(k),f=p.rows[0];
    document.getElementById('lt-label').textContent='매월 실수령액 (둘째 달부터)';
    document.getElementById('lt-main').textContent=ltF(f.m-f.tm);
    document.getElementById('lt-sub').textContent='매월 '+ltF(f.m)+' 중 세금 '+ltF(f.tm)+' (22%)';
    rows.push(ltRow('첫 달 실수령 (구입비 '+ltF(p.cost)+' 차감 후 과세)',ltF(f.m-f.t1)));
    p.rows.forEach(function(x,i){{rows.push(ltRow((i===0?'':'이후 ')+'월 '+ltF(x.m)+' × '+x.n+'개월',  '매월 실수령 '+ltF(x.m-x.tm)))}});
    rows.push(ltRow('당첨금 총액',ltF(p.gross)));
    rows.push(ltRow('세금 총액',ltF(p.tax)));
    rows.push(ltRow('실수령 총액',ltF(p.net)));
  }}
  document.getElementById('lt-rows').innerHTML=rows.join('');res.classList.add('show');
}}
function submitLt(){{
  if(ltMode==='lotto'){{var el=document.getElementById('lt-prize');if(!el.value&&window.DSCalc&&DSCalc.need){{DSCalc.need(el,'당첨금을 입력해 주세요.');return}}}}
  calcLt();
}}
calcLt();
</script>
<script src="/assets/calc-validate.js"></script>
<script src="/assets/calc-result-tools.js"></script>
<script src="/assets/calc-registry.js"></script>
<script src="/assets/ds/site-shell.js"></script>
<script>
window.ARTICLE_INFO_CONFIG = {{
  author: '제이퍼 계산기 편집팀',
  reviewBasis: "소득세법 제14조·제21조·제84조·제129조, 지방세법 제103조의13, 복권 및 복권기금법 제9조, 동행복권 당첨자 가이드·자주 묻는 질문",
  basisDate: '2026년 기준',
  referenceOrg: "국가법령정보센터·동행복권",
  lastReviewed: '{REVIEW}',
  category: 'finance'
}};
</script>
<script src="/assets/blog-article-info.js"></script>
<script src="/assets/blog-review-footer.js"></script>
<script>
  // 새 틀 연결: 결과 바 · 결과 복사 · 신뢰 블록 배치
  DSCalc.auto({{"card": "lt-result", "required": [], "waitText": "당첨금을 입력하면 계산됩니다", "nextBox": "#lotto-tax-next", "next": []}});
  DSCalc.placeTrust('ds-trust-col');
</script>
<script src="/assets/ds/prefill.js" defer></script>
</body>
</html>
'''
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(PAGE)
print('작성', OUT, len(PAGE), '자 | 제목', len(TITLE), '설명', len(DESC))
for p in EX_PRIZES: print(' ', kor(p), lotto(p))
