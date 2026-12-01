#!/usr/bin/env python3
"""제휴 배너 내용 교체·신규 삽입(2026-12-01 CPA 교체). 원본(orig·blog-source)과 공개본에 같은 내용을 넣는다.
- replace(html, spec): 첫 .affiliate-banner의 링크·제목·설명·버튼과 바로 뒤 고지 문구를 spec으로 바꾼다(아이콘 줄은 그대로)
- banner_html(spec, icon): 새 배너 블록 문자열
spec = dict(href, title, desc, cta, disc)"""
import re, html as H
BLK = re.compile(r'<a class="affiliate-banner"[^>]*>(.*?)</a>(\s*<p class="affiliate-disclosure">.*?</p>)?', re.S)

def banner_html(sp, icon=''):
    ic = f'<span class="ds-icon-badge">{icon}</span>\n' if icon else ''
    di = f' data-icon="{sp["icon"]}"' if sp.get('icon') else ''   # 생성기가 이 이름으로 아이콘을 넣음
    return (f'<a class="affiliate-banner"{di} href="{H.escape(sp["href"])}" target="_blank" rel="noopener noreferrer sponsored">\n{ic}'
            f'<div class="affiliate-banner__text">\n<div class="affiliate-banner__title">{sp["title"]}</div>\n'
            f'<div class="affiliate-banner__desc">{sp["desc"]}</div>\n</div>\n<span class="affiliate-banner__cta">{sp["cta"]}</span>\n</a>\n'
            f'<p class="affiliate-disclosure">{sp["disc"]}</p>')

def replace(s, sp, count=0):
    def f(m):
        body = m.group(1)
        ic = re.search(r'<span class="ds-icon-badge">(.*?)</span>', body, re.S)
        if ic and sp.get('icon_svg'): return banner_html(sp, sp['icon_svg'])   # 공개본: 지정 아이콘으로 교체
        return banner_html(sp, ic.group(1) if ic else '')
    n = len(BLK.findall(s))
    return BLK.sub(f, s, count=count), n
