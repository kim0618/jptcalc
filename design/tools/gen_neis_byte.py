"""나이스(NEIS) 생기부 글자수·Byte 계산기 페이지 생성기 (2026-11-27 신설).
원본 백업(orig)이 없는 완성형 페이지라 이 스크립트가 원본이다. 고친 뒤: python3 -I design/tools/gen_neis_byte.py → build_all(하단 목록·?v= 는 그쪽이 맞춘다)
근거: data-points.md §102 (2026학년도 학교생활기록부 기재요령 고 208쪽·중 162쪽·초 150쪽 "영역별 입력 가능 최대 글자수" 표와 각주)
규칙: 한글 3Byte, 영문·숫자 1Byte, 엔터 1Byte(원문). 공백·문장부호·그 밖의 문자는 원문에 규정이 없어 UTF-8 바이트 수로 센다(위 세 규칙이 모두 UTF-8과 일치).
재확인: 2027-02 (2027학년도 기재요령 게시 후 한도 표·각주 대조)"""
import json, os, html
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(SITE, 'calc', 'tools', 'neis-byte', 'index.html')
REVIEW = '2026.11.27'
SRC_URL = 'https://star.moe.go.kr/web/contents/m21100.do'

def nbytes(t):
    return len(t.replace('\r\n', '\n').encode('utf-8'))

# 항목: (key, 이름, 한글 기준 글자수 또는 None=제한 없음, 비고)
HIGH = [
    ('auto', '자율·자치활동 특기사항', 500, '3학년은 자율활동'),
    ('club', '동아리활동 특기사항', 500, '자율동아리 소개 포함'),
    ('career', '진로활동 특기사항', 500, '2025학년도까지 700자'),
    ('subj', '과목별 세부능력 및 특기사항', 500, '1·2학년 공통과목은 1·2 합산 500자'),
    ('indiv', '개인별 세부능력 및 특기사항', 500, ''),
    ('behav', '행동특성 및 종합의견', 300, '2025학년도까지 500자'),
    ('vol', '봉사활동실적 활동내용', 50, '실적별'),
    ('daily', '일상생활 활동상황 특기사항', 1000, ''),
    ('attend', '출결상황 특기사항', 500, ''),
]
MID = HIGH[:3] + [('free', '자유학기활동 특기사항', 1000, '진로탐색·주제선택·예술체육·동아리 영역별')] + [
    ('subj', '과목별 세부능력 및 특기사항', 500, ''),
] + HIGH[4:]
ELEM = [
    ('creative', '창의적 체험활동 특기사항(자율·자치·동아리 통합, 진로)', None, '2026학년도부터 제한 없음'),
    ('daily', '일상생활 활동상황 특기사항', None, '2026학년도부터 제한 없음'),
    ('subj', '교과 성취수준 및 특기사항', None, '2026학년도부터 제한 없음'),
    ('behav', '행동특성 및 종합의견', None, '2026학년도부터 제한 없음'),
    ('vol', '봉사활동실적 활동내용', 50, '실적별'),
    ('attend', '출결상황 특기사항', 500, ''),
]
ITEMS = {'high': HIGH, 'mid': MID, 'elem': ELEM}

EX = [
    ('한글만 쓴 문장', '학급 회의에서 의견을 조율하고 결과를 정리하여 발표함.'),
    ('영문·숫자가 섞인 문장', 'AI 윤리 토론(3회)에 참여하여 데이터 편향 사례 2건을 조사함.'),
    ('두 문단(줄바꿈 1번)', '수업 태도가 성실하고 질문이 구체적임.\n모둠 활동에서 자료 조사를 맡아 근거를 제시함.'),
]

FAQ = [
    ('생기부 500자는 몇 바이트인가요?',
     '한글만 쓰면 1,500Byte입니다. 2026학년도 학교생활기록부 기재요령은 교육정보시스템(나이스)의 입력 단위가 Byte이고 한글 1자는 3Byte, 영문·숫자 1자는 1Byte, 엔터는 1Byte라고 적고 있습니다. 그래서 한도 500자는 1,500Byte, 300자는 900Byte, 1,000자는 3,000Byte로 환산합니다. 영문·숫자는 1Byte라 섞어 쓰면 글자 수로는 500자를 넘겨도 1,500Byte 안에 들어갈 수 있습니다.'),
    ('띄어쓰기와 줄바꿈도 바이트에 들어가나요?',
     '줄바꿈(엔터)은 1Byte로 셉니다. 2023학년도 기재요령까지는 2Byte였고 2024학년도 기재요령부터 1Byte로 바뀌었습니다. 띄어쓰기는 기재요령에 Byte 규정이 따로 없습니다. 이 계산기는 띄어쓰기와 영문 자판의 문장부호를 1Byte로 세는데, 한글 3Byte·영문 1Byte 규칙이 UTF-8 방식과 같기 때문에 같은 방식으로 맞춘 것입니다.'),
    ('2026학년도에 글자 수가 줄어든 항목은 무엇인가요?',
     '세 가지입니다. 진로활동 특기사항이 700자에서 500자로, 행동특성 및 종합의견이 500자에서 300자로, 봉사활동실적 활동내용이 250자에서 실적별 50자로 줄었습니다. 학생부 종합지원포털의 공식 답변은 이 축소가 전 학년에 동일하게 적용된다고 안내합니다. 자율·자치활동, 동아리활동, 과목별 세부능력 및 특기사항은 500자로 그대로입니다.'),
    ('고등학교 공통과목 세특은 몇 자까지 쓸 수 있나요?',
     '2022 개정 교육과정을 적용받는 2026학년도 1~2학년은 공통과목 1과 2를 합산해 500자입니다. 대상 과목은 공통국어, 공통수학, 공통영어, 통합사회, 통합과학, 한국사, 과학탐구실험입니다. 그 밖의 과목은 과목별 500자이고, 전공실무과목은 학기별 500자입니다. 과목별 세부능력 및 특기사항을 뺀 나머지 항목은 학년 단위로 한도를 셉니다.'),
    ('초등학교 생기부는 글자 수 제한이 없나요?',
     '2026학년도 초등학교 기재요령은 각 영역별 특기사항에 시스템상 입력 가능한 범위에서 별도의 글자 수 제한이 없다고 적고 있습니다. 창의적 체험활동, 일상생활 활동상황, 교과, 행동특성 및 종합의견이 여기에 해당합니다. 다만 봉사활동실적 활동내용은 실적별 50자, 출결상황 특기사항은 500자 한도가 남아 있습니다.'),
    ('나이스 화면에 표시되는 바이트와 다를 수 있나요?',
     '다를 수 있습니다. 한글·영문·숫자·엔터는 기재요령 규칙대로 세지만, 띄어쓰기와 특수문자, 한자의 Byte는 공식 문서에 규정이 없어 UTF-8 방식으로 셉니다. 또 자율동아리 소개처럼 한도에 합산되는 문구가 따로 있으면 그만큼 쓸 수 있는 분량이 줄어듭니다. 최종 분량은 나이스 입력 화면에서 확인해야 합니다.'),
]

def esc(t): return html.escape(t, quote=False)
def attr(t): return html.escape(t, quote=True)
def fmt(n): return f'{n:,}'

def limit_rows(items):
    r = []
    for _, name, lim, note in items:
        if lim is None:
            r.append(f'<tr><td>{esc(name)}</td><td>제한 없음</td><td>-</td><td>{esc(note)}</td></tr>')
        else:
            r.append(f'<tr><td>{esc(name)}</td><td>{fmt(lim)}자</td><td>{fmt(lim * 3)}Byte</td><td>{esc(note) or "-"}</td></tr>')
    return ''.join(r)

def example_rows():
    r = []
    for label, text in EX:
        t = text.replace('\r\n', '\n')
        han = sum(1 for c in t if '가' <= c <= '힣')
        chars = len(t.replace('\n', ''))
        shown = esc(text).replace('\n', ' ⏎ ')
        r.append(f'<tr><td>{esc(label)}</td><td>{shown}</td><td>{chars}자 (한글 {han}자)</td><td>{fmt(nbytes(text))}Byte</td></tr>')
    return ''.join(r)

faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
faq_html = '\n'.join(
    f'<details class="faq-item"><summary><h3>{esc(q)}</h3><svg class="ds-i ds-faq-chev" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-down"></use></svg></summary>\n              <p>{esc(a)}</p>\n            </details>'
    for q, a in FAQ)

TITLE = '나이스 생기부 글자수 계산기 - 2026 기재요령 기준 Byte·항목별 한도 | 제이퍼 계산기'
DESC = '생기부 글을 붙여넣으면 나이스(NEIS) 기준 Byte를 바로 셉니다. 한글 3Byte·영문 숫자 1Byte·엔터 1Byte, 2026학년도 기재요령의 세특 500자·행동특성 300자·진로활동 500자 한도와 남은 분량, 초과 위치까지 확인하세요.'
OG_DESC = '2026학년도 기재요령 기준으로 생기부 글의 Byte와 항목별 한도 초과 여부를 바로 확인합니다.'
BASIS = '2026학년도 학교생활기록부 기재요령(교육부) 「영역별 입력 가능 최대 글자수」: 한글 1자 3Byte, 영문·숫자 1자 1Byte, 엔터 1Byte'
items_js = json.dumps({k: [[key, name, lim, note] for key, name, lim, note in v] for k, v in ITEMS.items()}, ensure_ascii=False)

PAGE = f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{attr(DESC)}" />
  <link rel="icon" href="/assets/logo.svg" type="image/svg+xml" />
  <link rel="canonical" href="https://www.jptcalc.kr/calc/tools/neis-byte/" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="나이스 생기부 글자수 계산기" />
  <meta property="og:description" content="{attr(OG_DESC)}" />
  <meta property="og:url" content="https://www.jptcalc.kr/calc/tools/neis-byte/" />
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
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": "나이스 생기부 글자수 계산기", "url": "https://www.jptcalc.kr/calc/tools/neis-byte/", "description": OG_DESC, "applicationCategory": "UtilityApplication", "operatingSystem": "All", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "홈", "item": "https://www.jptcalc.kr/"}, {"@type": "ListItem", "position": 2, "name": "생활·도구 계산기", "item": "https://www.jptcalc.kr/calc/tools/"}, {"@type": "ListItem", "position": 3, "name": "나이스 생기부 글자수 계산기", "item": "https://www.jptcalc.kr/calc/tools/neis-byte/"}]}, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
/* 나이스 글자수 계산기 고유 부품(토큰만 사용) */
.nb-school {{ display: flex; gap: var(--space-2); }}
.nb-school .seg-btn {{ flex: 1 1 0; border: 1px solid var(--line); border-radius: var(--radius-md); min-height: var(--h-seg); }}
.nb-school .seg-btn:first-child {{ border-left: 1px solid var(--line); }}
.nb-school .seg-btn.active {{ border-color: var(--blue); background: var(--primary-tint); color: var(--text); }}
.nb-text {{ display: block; width: 100%; min-height: 220px; padding: var(--space-3) var(--space-4); border: 1px solid var(--line); border-radius: var(--radius-md); background: var(--surface); color: var(--text); font: inherit; font-size: var(--fs-input); line-height: var(--lh-body); resize: vertical; }}
.nb-text:focus {{ outline: 2px solid var(--blue); outline-offset: 1px; }}
.nb-tools {{ display: flex; justify-content: space-between; align-items: center; gap: var(--space-2); margin-top: var(--space-2); }}
.nb-live {{ font-size: var(--fs-meta); color: var(--text-sub); }}
.nb-live.is-over {{ color: var(--bad-text); font-weight: var(--fw-label); }}
.nb-clear {{ min-height: var(--h-chip); padding: 0 var(--space-3); border: 1px solid var(--line); border-radius: var(--radius-md); background: var(--surface); color: var(--text-sub); font: inherit; font-size: var(--fs-meta); cursor: pointer; }}
.nb-hint {{ margin-top: var(--space-2); font-size: var(--fs-meta); color: var(--text-sub); }}
.nb-gauge {{ height: var(--gauge-h); margin-top: var(--space-3); border-radius: var(--radius-sm); background: var(--line); overflow: hidden; }}
.nb-gauge > span {{ display: block; height: 100%; width: 0; background: var(--blue); }}
.nb-gauge.is-over > span {{ background: var(--bad); }}
.result-highlight.is-over .rh-value {{ color: var(--bad-text); }}
.nb-over {{ margin-top: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--bad-tint); color: var(--bad-text); font-size: var(--fs-meta); overflow-wrap: anywhere; }}
.nb-other {{ margin-top: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--warn-tint); color: var(--warn-text); font-size: var(--fs-meta); overflow-wrap: anywhere; }}
  </style>
</head>
<body data-cat="tools" style="--cat: var(--c-tools)">
<header id="ds-site-header" class="ds-header">
  <div class="ds-container"><div class="ds-header-inner">
    <a class="ds-logo" href="/"><span class="ds-logo-text">제이퍼계산기</span></a>
    <nav class="ds-header-nav" aria-label="주 메뉴"><a href="/#situations">상황별</a><a href="/#categories" aria-current="page">카테고리</a><a href="/blog/">블로그</a></nav>
  </div></div>
</header>

<div class="ds-hero ds-hero--calc">
  <div class="ds-container ds-hero-inner">
    <div class="page-header">
      <div class="breadcrumb ds-crumbs"><a href="/">홈</a> &rsaquo; <a href="/calc/tools/">생활·도구 계산기</a> &rsaquo; 나이스 생기부 글자수 계산기</div>
      <div class="page-badge">NEIS Byte·항목별 한도</div>
      <div class="ds-title-row">
        <span class="ds-cat-ico ds-title-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-wrench"></use></svg></span>
        <h1 class="page-title">나이스 생기부 글자수 계산기</h1>
        <div class="ds-trust-chips" aria-label="기준 정보">
          <span class="ds-trust-chip">2026학년도 기재요령 기준</span>
          <span class="ds-trust-chip">{REVIEW} 검토</span>
        </div>
      </div>
      <p class="page-subtitle">생기부 글을 붙여넣으면 나이스 기준 Byte와 항목별 한도까지 남은 분량을 바로 셉니다</p>
    </div>
  </div>
</div>

<main class="page-wrap ds-main ds-container">
  <div class="ds-calc">
    <section class="ds-calc-input" aria-labelledby="ds-h-input">
      <h2 class="ds-col-title" id="ds-h-input">계산 입력</h2>
      <div class="ds-input-card">
<div class="card">
      <div class="field-label ds-group-label">학교급</div>
      <div class="nb-school" id="nb-school" role="group" aria-label="학교급"><button type="button" class="seg-btn active" data-school="high" onclick="setNbSchool('high',this)">고등학교</button><button type="button" class="seg-btn" data-school="mid" onclick="setNbSchool('mid',this)">중학교</button><button type="button" class="seg-btn" data-school="elem" onclick="setNbSchool('elem',this)">초등학교</button></div>
    </div>
    <div class="card">
      <div class="field"><div class="field-label">항목 <span class="label-hint">한글 기준 최대 글자수</span></div><select id="nb-item" onchange="calcNb()" aria-label="생기부 항목"></select></div>
      <div class="field" id="nb-custom-wrap" style="display:none"><div class="field-label">한도 글자수 <span class="label-hint">한글 기준</span></div><div class="input-wrap"><input type="number" step="1" min="1" inputmode="numeric" id="nb-custom" placeholder="예) 500" oninput="calcNb()" aria-label="한도 글자수" /><span class="unit">자</span></div></div>
      <div class="field-label">생기부 내용</div>
      <textarea class="nb-text" id="nb-text" placeholder="여기에 내용을 입력하거나 붙여넣으세요. 입력하는 즉시 Byte를 셉니다." oninput="calcNb()" aria-label="생기부 내용"></textarea>
      <div class="nb-tools"><span class="nb-live" id="nb-live">0Byte</span><button type="button" class="nb-clear" onclick="clearNb()">지우기</button></div>
      <p class="nb-hint">입력한 내용은 이 기기 안에서만 계산하며 서버로 보내거나 저장하지 않습니다.</p>
    </div>

        <button type="button" class="ds-btn-calc" data-calc-submit="submitNb" data-result="nb-result" data-required="">계산하기</button>
      </div>
    </section>

    <section class="ds-calc-result" aria-labelledby="ds-h-result">
      <h2 class="ds-col-title" id="ds-h-result">계산 결과</h2>
      <div class="result-card ds-wrap" id="nb-result"><div class="result-highlight" id="nb-hl"><div class="rh-label" id="nb-label">현재 Byte</div><div class="rh-value" id="nb-main">-</div><div class="rh-sub" id="nb-sub">-</div><div class="nb-gauge" id="nb-gauge"><span id="nb-bar"></span></div></div>
        <div id="nb-over" class="nb-over" style="display:none"></div>
        <div id="nb-rows"></div>
        <div id="nb-other" class="nb-other" style="display:none"></div>
        <p class="result-note" id="nb-note">※ 한글 3Byte·영문 숫자 1Byte·엔터 1Byte는 2026학년도 기재요령 기준입니다. 띄어쓰기·문장부호·그 밖의 문자는 기재요령에 Byte 규정이 없어 UTF-8 방식으로 세므로 나이스 화면과 차이가 날 수 있습니다.</p>
        <div class="ds-result-actions">
          <button type="button" class="ds-btn-outline" onclick="DSCalc.copy('nb-result')"><svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-copy"></use></svg>결과 복사</button>
          <a class="ds-btn-primary" id="ds-primary-next" href="/calc/tools/char-count/">글자수 세기 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-right"></use></svg></a>
        </div>
      </div>

      <div class="ds-result-empty">
        <div class="ds-rbox is-ghost"><span class="ds-result-label">현재 Byte</span><span class="ds-result-number">--</span><span class="ds-ghost-msg">내용을 입력하면 계산됩니다</span></div>
      </div>
    </section>

    <section class="ds-calc-next" aria-labelledby="ds-h-next">
      <h2 class="ds-col-title" id="ds-h-next">이어서 계산</h2>
      <div class="ds-next" id="neis-byte-next">
        <a class="ds-next-card" href="/calc/tools/char-count/" data-next="char-count"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-wrench"></use></svg></span><span class="ds-next-body"><b>글자수 세기</b><span>자소서·리포트용 공백 포함·제외 글자수와 원고지 매수</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
        <a class="ds-next-card" href="/calc/tools/naesin-grade/" data-next="naesin-grade"><span class="ds-cat-ico"><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-wrench"></use></svg></span><span class="ds-next-body"><b>내신 등급 계산기</b><span>석차로 5등급제·9등급제 내신 등급 환산</span></span><svg class="ds-i" aria-hidden="true"><use href="/assets/ds/icons.svg#i-chevron-right"></use></svg></a>
      </div>

    </section>
  </div>
  <div class="adfit-slot ds-ad">
    <ins class="kakao_ad_area" style="display:none" data-ad-unit="DAN-hNe8uZYR1mwCNEke" data-ad-width="300" data-ad-height="250"></ins>
    <script async type="text/javascript" src="//t1.kakaocdn.net/kas/static/ba.min.js"></script>
  </div>

  <section class="ds-basis" aria-labelledby="ds-h-basis">
    <h2 class="ds-block-title" id="ds-h-basis">계산 근거</h2>
    <div class="ds-basis-card">{esc(BASIS)} <a href="{SRC_URL}" target="_blank" rel="noopener">학생부 종합지원포털 기재요령 확인 <svg class="ds-i ds-i-sm" aria-hidden="true"><use href="/assets/ds/icons.svg#i-arrow-up-right"></use></svg></a></div>
  </section>

  <div class="ds-calc-flow">

      <nav class="ds-toc" aria-label="이 페이지 내용">
        <a href="#neis-byte-s1">Byte 규칙</a><a href="#neis-byte-s2">항목별 한도</a><a href="#neis-byte-s3">2026 변경</a><a href="#neis-byte-s4">계산 예시</a><a href="#neis-byte-s5">확인할 점</a><a href="#neis-byte-faq">FAQ</a>
      </nav>

  <div class="guide-section">
        <section class="ds-section ds-prose" aria-labelledby="neis-byte-s1">
          <div class="ds-section-head"><h2 id="neis-byte-s1">나이스는 글자 수가 아니라 Byte로 셉니다</h2></div>
<p>학교생활기록부 기재요령의 한도는 "한글 기준 500자"처럼 글자 수로 적혀 있지만, 나이스(교육정보시스템) 입력 화면은 Byte로 분량을 셉니다. 2026학년도 기재요령은 고등학교·중학교·초등학교 모두 같은 문장으로 기준을 적고 있습니다. "교육정보시스템에서 입력 글자의 단위는 Byte이며, 한글 1자는 3Byte, 영문･숫자 1자는 1Byte, 엔터(Enter)는 1Byte임."</p>
<div class="ds-table-card"><table><thead><tr><th>문자</th><th>Byte</th><th>근거</th></tr></thead><tbody><tr><td>한글 1자</td><td>3Byte</td><td>2026학년도 기재요령</td></tr><tr><td>영문·숫자 1자</td><td>1Byte</td><td>2026학년도 기재요령</td></tr><tr><td>엔터(줄바꿈)</td><td>1Byte</td><td>2026학년도 기재요령 (2023학년도까지 2Byte)</td></tr><tr><td>띄어쓰기·영문 자판 문장부호</td><td>1Byte</td><td>기재요령에 규정 없음, UTF-8 방식</td></tr><tr><td>한자·전각 기호 등 그 밖의 문자</td><td>2~4Byte</td><td>기재요령에 규정 없음, UTF-8 방식</td></tr></tbody></table></div>
      <ul>
        <li>한도 Byte는 한글 기준 글자 수에 3을 곱한 값입니다. 500자는 1,500Byte, 300자는 900Byte입니다.</li>
        <li>영문과 숫자는 1Byte라서, 섞어 쓰면 글자 수가 한도를 넘어도 Byte는 한도 안에 들어갈 수 있습니다.</li>
        <li>기재요령은 문단 단위 줄바꿈은 할 수 있다고 하면서 특수문자와 문단 구분 기호(번호) 입력은 지양하도록 안내합니다.</li>
      </ul>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="neis-byte-s2">
          <div class="ds-section-head"><h2 id="neis-byte-s2">2026학년도 항목별 최대 글자수</h2></div>
<p class="ds-table-lead">고등학교 (2026학년도 기재요령 「영역별 입력 가능 최대 글자수」)</p>
<div class="ds-table-card"><table><thead><tr><th>항목</th><th>한글 기준</th><th>Byte 환산</th><th>비고</th></tr></thead><tbody>{limit_rows(HIGH)}</tbody></table></div>
<p class="ds-table-lead">중학교</p>
<div class="ds-table-card"><table><thead><tr><th>항목</th><th>한글 기준</th><th>Byte 환산</th><th>비고</th></tr></thead><tbody>{limit_rows(MID)}</tbody></table></div>
<p class="ds-table-lead">초등학교</p>
<div class="ds-table-card"><table><thead><tr><th>항목</th><th>한글 기준</th><th>Byte 환산</th><th>비고</th></tr></thead><tbody>{limit_rows(ELEM)}</tbody></table></div>
      <p>한도는 학년 단위로 세고, 고등학교의 과목별 세부능력 및 특기사항만 과목 단위입니다. 고등학교에서 2022 개정 교육과정을 적용받는 2026학년도 1~2학년의 공통과목(공통국어, 공통수학, 공통영어, 통합사회, 통합과학, 한국사, 과학탐구실험)은 1과 2를 합산해 500자 안에서 적습니다. Byte 환산 값은 한글 기준 글자 수에 3을 곱한 것입니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="neis-byte-s3">
          <div class="ds-section-head"><h2 id="neis-byte-s3">2026학년도에 달라진 한도</h2></div>
<div class="ds-table-card"><table><thead><tr><th>항목</th><th>2025학년도</th><th>2026학년도</th></tr></thead><tbody><tr><td>진로활동 특기사항</td><td>700자 (2,100Byte)</td><td>500자 (1,500Byte)</td></tr><tr><td>행동특성 및 종합의견</td><td>500자 (1,500Byte)</td><td>300자 (900Byte)</td></tr><tr><td>봉사활동실적 활동내용</td><td>250자</td><td>실적별 50자</td></tr><tr><td>엔터(줄바꿈)</td><td>1Byte (2024학년도부터)</td><td>1Byte</td></tr></tbody></table></div>
      <p>중·고등학교의 축소는 전 학년에 동일하게 적용된다는 것이 학생부 종합지원포털의 공식 답변입니다. 초등학교는 2026학년도부터 창의적 체험활동, 일상생활 활동상황, 교과, 행동특성 및 종합의견의 서술형 한도가 없어졌습니다. 옛 자료나 다른 계산기에서 진로활동 2,100Byte, 행동특성 1,500Byte, 엔터 2Byte로 안내하는 경우가 있는데, 2026학년도 기재요령과는 다릅니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="neis-byte-s4">
          <div class="ds-section-head"><h2 id="neis-byte-s4">Byte 계산 예시</h2></div>
<p class="ds-table-lead">이 페이지의 계산기와 같은 규칙으로 센 값입니다.</p>
<div class="ds-table-card"><table><thead><tr><th>구분</th><th>문장</th><th>글자 수</th><th>Byte</th></tr></thead><tbody>{example_rows()}</tbody></table></div>
      <p>표의 ⏎는 줄바꿈 자리입니다. 한글은 3Byte, 띄어쓰기와 마침표·괄호·숫자·영문은 1Byte, 줄바꿈은 1Byte로 더한 값입니다.</p>
        </section>
        <section class="ds-section ds-prose" aria-labelledby="neis-byte-s5">
          <div class="ds-section-head"><h2 id="neis-byte-s5">이것만은 확인하세요</h2></div>
      <ul>
        <li>띄어쓰기와 특수문자의 Byte는 기재요령에 규정이 없습니다. 이 계산기는 UTF-8 방식으로 세므로, 가운뎃점(·)이나 곡선 따옴표, 한자를 썼다면 나이스 화면의 숫자와 다를 수 있습니다.</li>
        <li>동아리활동 특기사항 500자에는 자율동아리 소개(동아리명 포함 30자 이내)가 함께 들어갑니다. 한도에 합산되는 문구가 있으면 그만큼 쓸 수 있는 분량이 줄어듭니다.</li>
        <li>봉사활동실적 활동내용은 실적 한 건마다 50자입니다.</li>
        <li>한도는 해마다 바뀔 수 있습니다. 이 표는 2026학년도 기재요령 기준이며, 2027학년도 기재요령이 나오면 다시 대조합니다.</li>
        <li>최종 분량은 나이스 입력 화면에서 확인해야 합니다.</li>
      </ul>
        </section>
        <section class="ds-section faq-card" aria-labelledby="neis-byte-faq">
          <div class="ds-section-head"><h2 id="neis-byte-faq">자주 묻는 질문</h2></div>
          <div class="ds-faq">
{faq_html}
      <div class="update-note">최종 검토: {REVIEW} · 계산 결과는 참고용이며 최종 분량은 나이스 입력 화면에서 확인하세요.</div>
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
    appliedFrom: '2026학년도 (2026년 3월 1일)',
    exceptions: [
      '띄어쓰기·특수문자·한자의 Byte는 기재요령에 규정이 없어 UTF-8 방식으로 셉니다',
      '자율동아리 소개처럼 한도에 합산되는 문구는 따로 더해 확인해야 합니다',
      '초등학교는 2026학년도부터 서술형 항목 대부분에 글자 수 제한이 없습니다',
    ],
    references: [
      {{ name: '학생부 종합지원포털 기재요령(star.moe.go.kr)', url: '{SRC_URL}' }},
      {{ name: '학교생활기록 작성 및 관리지침(교육부훈령 제555호)', url: 'https://www.law.go.kr/행정규칙/학교생활기록작성및관리지침' }},
    ],
    lastReviewed: '{REVIEW}',
  }};
  </script>
  <script src="/assets/trust-block.js"></script>
  <div class="sibling-section ds-section">
    <h2 class="sibling-title">다른 생활·도구 계산기</h2>
    <div class="sibling-list">
      <a href="/calc/tools/char-count/" class="sibling-link">글자수 세기</a>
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
    <p class="ds-footer-copy footer-copy">&copy; 2026 제이퍼 계산기 - 본 결과는 참고용이며 최종 분량은 나이스 입력 화면에서 확인하세요.</p>
  </div>
</footer>

<script src="/assets/ds/calc-kit.js"></script>
<script>
/* 나이스 생기부 글자수 계산기 (data-points §102)
   한글 3Byte·영문 숫자 1Byte·엔터 1Byte = 2026학년도 기재요령 원문. 그 밖의 문자는 규정이 없어 UTF-8 바이트 수.
   입력 내용은 브라우저 안에서만 계산하고 저장·전송하지 않는다. */
var NB_ITEMS={items_js};
var nbSchool='high';
function nbF(n){{return n.toLocaleString('ko-KR')}}
function nbUtf8(cp){{return cp<0x80?1:cp<0x800?2:cp<0x10000?3:4}}
function nbKind(ch){{
  var cp=ch.codePointAt(0);
  if(ch==='\\n')return 'nl';
  if(ch===' '||ch==='\\t')return 'sp';
  if((cp>=0xAC00&&cp<=0xD7A3)||(cp>=0x3131&&cp<=0x318E)||(cp>=0x1100&&cp<=0x11FF))return 'han';
  if((cp>=48&&cp<=57)||(cp>=65&&cp<=90)||(cp>=97&&cp<=122))return 'an';
  if(cp<0x80)return 'pun';
  return 'etc';
}}
function nbCount(text){{
  var t=String(text).replace(/\\r\\n?/g,'\\n'),chars=Array.from(t);
  var c={{han:0,an:0,sp:0,nl:0,pun:0,etc:0}},b={{han:0,an:0,sp:0,nl:0,pun:0,etc:0}},total=0,cum=[],etc={{}};
  for(var i=0;i<chars.length;i++){{
    var k=nbKind(chars[i]),n=(k==='han')?3:(k==='etc')?nbUtf8(chars[i].codePointAt(0)):1;
    c[k]++;b[k]+=n;total+=n;cum.push(total);
    if(k==='etc')etc[chars[i]]=(etc[chars[i]]||0)+1;
  }}
  return {{chars:chars,c:c,b:b,total:total,cum:cum,etc:etc}};
}}
function nbLimit(){{
  var v=document.getElementById('nb-item').value;
  if(v==='custom'){{var n=parseInt(document.getElementById('nb-custom').value,10);return n>0?n:null}}
  var it=NB_ITEMS[nbSchool].filter(function(x){{return x[0]===v}})[0];
  return it?it[2]:null;
}}
function nbFill(){{
  var sel=document.getElementById('nb-item'),prev=sel.value,h='';
  NB_ITEMS[nbSchool].forEach(function(x){{h+='<option value="'+x[0]+'">'+x[1]+' ('+(x[2]===null?'제한 없음':nbF(x[2])+'자')+')</option>'}});
  h+='<option value="custom">직접 입력</option>';
  sel.innerHTML=h;
  if(prev&&sel.querySelector('option[value="'+prev+'"]'))sel.value=prev;
}}
function setNbSchool(s,btn){{
  nbSchool=s;
  document.querySelectorAll('#nb-school .seg-btn').forEach(function(b){{b.classList.toggle('active',b===btn)}});
  nbFill();calcNb();
}}
function nbRow(l,v){{return '<div class="result-row"><span class="result-label">'+l+'</span><span class="result-value">'+v+'</span></div>'}}
function nbEsc(s){{return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}}
function calcNb(){{
  var text=document.getElementById('nb-text').value,res=document.getElementById('nb-result');
  document.getElementById('nb-custom-wrap').style.display=document.getElementById('nb-item').value==='custom'?'':'none';
  var r=nbCount(text),lim=nbLimit(),limB=lim?lim*3:null,live=document.getElementById('nb-live');
  var over=limB!==null&&r.total>limB;
  live.textContent=nbF(r.total)+'Byte'+(limB!==null?' / '+nbF(limB)+'Byte':'');
  live.classList.toggle('is-over',over);
  if(!r.chars.length){{res.classList.remove('show');return}}
  var hl=document.getElementById('nb-hl'),g=document.getElementById('nb-gauge'),ov=document.getElementById('nb-over');
  hl.classList.toggle('is-over',over);g.classList.toggle('is-over',over);
  document.getElementById('nb-main').textContent=nbF(r.total)+'Byte';
  if(limB===null){{
    document.getElementById('nb-label').textContent='현재 Byte';
    document.getElementById('nb-sub').textContent='이 항목은 글자 수 제한이 없습니다';
    g.style.display='none';ov.style.display='none';
  }}else{{
    document.getElementById('nb-label').textContent='현재 Byte / 한도 '+nbF(limB)+'Byte';
    g.style.display='';
    document.getElementById('nb-bar').style.width=Math.min(100,r.total/limB*100)+'%';
    if(over){{
      var ex=r.total-limB,idx=0;
      while(idx<r.cum.length&&r.cum[idx]<=limB)idx++;
      document.getElementById('nb-sub').textContent='한도 초과 '+nbF(ex)+'Byte (한글 약 '+nbF(Math.ceil(ex/3))+'자를 줄여야 합니다)';
      var before=r.chars.slice(Math.max(0,idx-12),idx).join('').replace(/\\n/g,' '),after=r.chars.slice(idx,idx+12).join('').replace(/\\n/g,' ');
      ov.innerHTML='<b>'+nbF(idx+1)+'번째 글자부터 한도를 넘습니다.</b> 한도 안 마지막 부분: "…'+nbEsc(before)+'" / 넘는 부분 시작: "'+nbEsc(after)+'…"';
      ov.style.display='';
    }}else{{
      var left=limB-r.total;
      document.getElementById('nb-sub').textContent='남은 분량 '+nbF(left)+'Byte (한글 약 '+nbF(Math.floor(left/3))+'자)';
      ov.style.display='none';
    }}
  }}
  var noNl=r.chars.length-r.c.nl,rows=[];
  rows.push(nbRow('글자 수 (공백 포함)',nbF(noNl)+'자'));
  rows.push(nbRow('글자 수 (공백 제외)',nbF(noNl-r.c.sp)+'자'));
  rows.push(nbRow('한글 (3Byte)',nbF(r.c.han)+'자 · '+nbF(r.b.han)+'Byte'));
  rows.push(nbRow('영문·숫자 (1Byte)',nbF(r.c.an)+'자 · '+nbF(r.b.an)+'Byte'));
  rows.push(nbRow('띄어쓰기 (1Byte)',nbF(r.c.sp)+'개 · '+nbF(r.b.sp)+'Byte'));
  rows.push(nbRow('줄바꿈 (1Byte)',nbF(r.c.nl)+'개 · '+nbF(r.b.nl)+'Byte'));
  rows.push(nbRow('문장부호 (1Byte)',nbF(r.c.pun)+'개 · '+nbF(r.b.pun)+'Byte'));
  if(r.c.etc)rows.push(nbRow('그 밖의 문자',nbF(r.c.etc)+'개 · '+nbF(r.b.etc)+'Byte'));
  document.getElementById('nb-rows').innerHTML=rows.join('');
  var ot=document.getElementById('nb-other');
  if(r.c.etc){{
    var ks=Object.keys(r.etc).slice(0,12).map(function(k){{return nbEsc(k)+' '+r.etc[k]+'개'}}).join(', ');
    ot.innerHTML='기재요령에 Byte 규정이 없는 문자가 있습니다: '+ks+(Object.keys(r.etc).length>12?' 등':'')+'. 나이스 화면에서는 다르게 세어질 수 있습니다.';
    ot.style.display='';
  }}else ot.style.display='none';
  res.classList.add('show');
  if(!calcNb.done&&window.DS&&DS.ga){{calcNb.done=true;DS.ga('calc_complete',{{calc:location.pathname.replace(/index\\.html$/,''),cat:'tools'}})}}
}}
function submitNb(){{
  var el=document.getElementById('nb-text');
  if(!el.value&&window.DSCalc&&DSCalc.need){{DSCalc.need(el,'내용을 입력해 주세요.');return}}
  calcNb();
}}
function clearNb(){{var el=document.getElementById('nb-text');el.value='';el.focus();calcNb()}}
nbFill();calcNb();
</script>
<script src="/assets/calc-validate.js"></script>
<script src="/assets/calc-result-tools.js"></script>
<script src="/assets/calc-registry.js"></script>
<script src="/assets/ds/site-shell.js"></script>
<script>
window.ARTICLE_INFO_CONFIG = {{
  author: '제이퍼 계산기 편집팀',
  reviewBasis: "2026학년도 학교생활기록부 기재요령(교육부) 영역별 입력 가능 최대 글자수, 학교생활기록 작성 및 관리지침(교육부훈령 제555호)",
  basisDate: '2026학년도 기준',
  referenceOrg: "교육부 학생부 종합지원포털",
  lastReviewed: '{REVIEW}',
  category: 'tools'
}};
</script>
<script src="/assets/blog-article-info.js"></script>
<script src="/assets/blog-review-footer.js"></script>
<script>
  // 새 틀 연결: 결과 복사 · 신뢰 블록 배치
  DSCalc.auto({{"card": "nb-result", "required": [], "waitText": "내용을 입력하면 계산됩니다", "nextBox": "#neis-byte-next", "next": []}});
  DSCalc.placeTrust('ds-trust-col');
</script>
<script src="/assets/ds/prefill.js" defer></script>
</body>
</html>
'''
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(PAGE)
print('작성', OUT, len(PAGE), '자 | 제목', len(TITLE), '설명', len(DESC))
for label, text in EX:
    print(' 예시', label, nbytes(text), 'Byte')
