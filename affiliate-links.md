# jptcalc 제휴 링크 레퍼런스

## 2026-12-01 현황 (배포 40b9c21 "제휴 최적화") - 이 절이 최신, 아래 링크프라이스 절은 옛 기록 포함

배너 형식: 계산기는 결과 옆 '이어서 계산' 영역 안 `<div class="ds-aff">`(모바일 결과 바로 아래, PC 오른쪽 칸), 블로그는 본문 중간·끝. 모양은 `assets/ds/base.css` 끝 "제휴 카드" 블록. 원본 수정 도구: `design/tools/move_aff.py`(위치), `move_aff_blog.py`(블로그), `set_aff.py`(문구·링크 교체), `aff_tenping_1201.py`·`aff_tenping_1201b.py`·`aff_cleanup_1201.py`(12/1 적용분). 계산기 원본(orig)에 `data-icon`으로 아이콘 지정.
고지 한 줄: "※ 신청 시(구매 시) 제이퍼 계산기가 텐핑을 통해 수수료를 받습니다." / 링크프라이스는 "※ 구매 시 제이퍼 계산기가 링크프라이스를 통해 수수료를 받습니다."

### 텐핑 (마케터 계정, 링크는 캠페인 화면 '소문 URL 추가하기'로 이름 붙여 생성)
| 캠페인 | 이름 | 링크 | 붙은 곳 |
|---|---|---|---|
| 카바 신차 딜러찾기 2025070911110001 (9,600원) | jptcalc-자동차할부 | https://iryan.kr/t8hg0ksvec | calc/auto/auto-loan |
| | jptcalc-자동차취득세 | https://iryan.kr/t8hg0ksved | calc/auto/acquisition-tax |
| | jptcalc-전기차보조금 | https://iryan.kr/t8hg0ksnol | calc/auto/ev-subsidy |
| 아쿠아 사주 2026062509440001 (27%) | jptcalc-음력계산기 | https://iryan.kr/t8hg0ksnok | calc/tools/lunar-calendar |
| | jptcalc-음력블로그 | https://iryan.kr/t8hg0ksfy2 | blog lunar-calendar-guide |
| | 기본 URL | https://iryan.kr/t8hg0j8xs1 | calc/date/age, blog korean-age-system |
| 서경석의 이사방 2019050216000001 (14,520원) | jptcalc-취득세 / 중개수수료 / 전월세전환 / 공동명의 / 양도세 / 등기비용 / 임대수익 | t8hg0lha00 / t8hg0lg3a8 / t8hg0lg3a9 / t8hg0lhiq0 / t8hg0lg3ba / t8hg0lhiq1 / t8hg0lhiq2 | calc/realestate 7개 |
| | blog-취득세2026 / 양도세 / 전세월세 / 집살때비용 / 중개수수료 / 등기비용 / 셀프등기 | t8hg0lha01 / t8hg0lhiq3 / t8hg0lhiq4 / t8hg0lha02 / t8hg0lha03 / t8hg0lhiq5 / t8hg0lhiq6 | 부동산 글 7편(중간·끝) |
| 넥센타이어렌탈 2020111010150001 (9,000원) | jptcalc-중고차취득세 / 유류비 / 자동차세 | t8hg0lhiq7 / t8hg0lhqgl / t8hg0lha04 | calc/auto 3개 |
| | blog-감가상각 / 유류비 | t8hg0lha05 / t8hg0lhqgm | car-depreciation-guide, fuel-cost-guide |
(링크 앞부분은 모두 https://iryan.kr/)

### 링크프라이스 (남은 것)
육아(보리보리·맘큐)·건강식품(아이허브·풀무원·신세계라이브·대상웰라이프) 쇼핑 배너만 유지. **올크레딧·숨고는 12/1 전부 제거**(올크레딧=무료 조회 0원 구조, 숨고=견적서 열람까지 필요, 6~11월 클릭 85·63에 주문 0). 쇼핑 배너도 6개월 약 357클릭·주문 0.

### 애드팟 (사전심사 12/1 제출, 통과 후 교체 예정)
이사방(텐핑) → 모두이사 f7S5 18,600원, 넥센(텐핑) → 넥센 o5g4 18,000원, 내신 등급(+내신 글 2편) → 아이비에듀 SsG5, 상속세 → 유품정리 Bn5i. 애드팟은 소재 사전검수(카톡 adpot633) 필수.

---

## (옛 기록) 링크프라이스 제휴 링크 레퍼런스

계정: **A100703525** (제이퍼계산기 미디어). 총 승인 머천트 77개, 실제 사용분만 아래 정리.
승인 목록 원본: LinkPrice 대시보드 > 제이퍼계산기 > 머천트 승인 (DetailMerchantList 엑셀).

> 링크는 사용자가 LinkPrice 딥링크 생성기로 직접 생성. Claude가 임의 생성 금지.
> 배너 패턴: `<a class="affiliate-banner" ... rel="noopener noreferrer sponsored">` + `affiliate-banner.css` + 대가성 고지 `<p class="affiliate-disclosure">`.

## 사용 중 (배포 완료)

| 머천트 | m= | 링크 | 붙은 곳 |
|---|---|---|---|
| 올크레딧(신용조회 24%) | allcredit | `https://bestmore.net/click.php?m=allcredit&a=A100703525&l=0000` | 신용조회 배너 14p (2026-07-02 mycredit1에서 교체) |
| 숨고(이사견적) | soomgo | `https://linkmoa.kr/click.php?m=soomgo&a=A100703525&l=0000` | 부동산 거래 7p |
| 아이허브(건강) | iherb | `https://bestmore.net/click.php?m=iherb&a=A100703525&l=0000` | health 5p |

## 배포 완료 (2026-07-02 블로그 19편 + baby 계산기 4개)

배치 결과: 블로그 19편(soomgo 6·pulmuone 3·ssglive 3·allcredit 3·iherb 2·dswellife 1·momq 1) + baby 계산기 4개(boribori 이유식/기저귀·momq 2). 배너 위치 = 블로그는 FAQ 앞, 계산기는 결과카드 뒤·adfit 앞. 전체 = 계산기 30p + 블로그 19p.
바로빌·한국정보인증·Babybjorn은 미배치. 사유(2026-07-02 엑셀 확정):
- **바로빌**: 유의사항 "PC에서만 실적 인정" + "모바일웹 결제 실적 미인정" 확정 → jptcalc 모바일 85%라 부적합, 배치 안 함.
- **한국정보인증**(공동인증서 18.16%): 커미션 미인정에 "국세청 홈텍스용(개인)" 포함 → tax 계산기 독자의 유일한 인증서 니즈(홈택스)가 비커미션. 상품의도 매칭 자리 없음, 배치 안 함.
- **Babybjorn**(아기띠 5.6%): baby 페이지가 이미 1페이지 1배너로 채워짐(보리보리·맘큐). 증분 슬롯 없어 보류(due-date를 기저귀→아기띠로 바꾸는 lateral 교체만 가능).

### 링크 원본 (사용자 생성 2026-07-02)

### 단일 서비스 - 딥링크 불필요, 기본 링크 그대로
- **바로빌**(세금계산서 14%): `https://bestmore.net/click.php?m=barobill&a=A100703525&l=0000` ※PC 실적인정 조건 확인 후 사용
- **한국정보인증**(공동인증서 18.16%): `https://lpweb.kr/click.php?m=signgate&a=A100703525&l=0000`
- **Babybjorn**(아기띠 5.6%): `https://lase.kr/click.php?m=babybjorn&a=A100703525&l=0000`

### 종합몰 - 딥링크(tu=) 필요
**보리보리**(유아 2.1%) 기본 `https://linkmoa.kr/click.php?m=boribori&a=A100703525&l=0000`
- 이유식: `https://lase.kr/click.php?m=boribori&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fm.boribori.co.kr%2Fsearch%2F%25EC%259D%25B4%25EC%259C%25A0%25EC%258B%259D`
- 기저귀: `https://linkmoa.kr/click.php?m=boribori&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fm.boribori.co.kr%2Fsearch%2F%25EA%25B8%25B0%25EC%25A0%2580%25EA%25B7%2580`

**맘큐**(육아 3.5%) 기본 `https://lpweb.kr/click.php?m=momq&a=A100703525&l=0000`
- 육아용품: `https://lase.kr/click.php?m=momq&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fwww.momq.co.kr%2Fsearch%2Fresult%3Fq%3D%25EC%259C%25A1%25EC%2595%2584%25EC%259A%25A9%25ED%2592%2588`

**신세계라이브쇼핑**(4.9%) 기본 `https://lpweb.kr/click.php?m=ssglive&a=A100703525&l=0000`
- 건강식품: `https://newtip.net/click.php?m=ssglive&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fwww.shinsegaetvshopping.com%2Fgoods-search%2Fsearch%3FsearchKeyword%3D%25EA%25B1%25B4%25EA%25B0%2595%25EC%258B%259D%25ED%2592%2588%26trackSearchType%3Dy_pc_normal%26new_odd%3Dy`
- 건강기능식품: `https://newtip.net/click.php?m=ssglive&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fwww.shinsegaetvshopping.com%2Fgoods-search%2Fsearch%3FsearchKeyword%3D%25EA%25B1%25B4%25EA%25B0%2595%25EA%25B8%25B0%25EB%258A%25A5%25EC%258B%259D%25ED%2592%2588%26trackSearchType%3Dy_pc_normal%26new_odd%3Dy`

**풀무원**(3.5%) 기본 `https://bestmore.net/click.php?m=pulmuone&a=A100703525&l=0000`
- 단백질: `https://linkmoa.kr/click.php?m=pulmuone&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fshop.pulmuone.co.kr%2Fshop%2Fsearch%3Fsearchword%3D%25EB%258B%25A8%25EB%25B0%25B1%25EC%25A7%2588`
- 다이어트: `https://lase.kr/click.php?m=pulmuone&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fshop.pulmuone.co.kr%2Fshop%2Fsearch%3Fsearchword%3D%25EB%258B%25A4%25EC%259D%25B4%25EC%2596%25B4%25ED%258A%25B8%26mall%3DMALL_DIV.PULMUONE`

**대상웰라이프**(영양식 10.5%) 기본 `https://bestmore.net/click.php?m=dswellife&a=A100703525&l=0000`
- 건강식품 카테고리: `https://newtip.net/click.php?m=dswellife&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fwww.wellife.co.kr%2Fcategories%2Findex%2F104000000000`
- 뉴케어: `https://bestmore.net/click.php?m=dswellife&a=A100703525&l=9999&l_cd1=3&l_cd2=0&tu=https%3A%2F%2Fwww.wellife.co.kr%2Fcategories%2Findex%2F101000000000`

## 미신청 (신청하면 추가 가능)
- 컬리(식품 3.5%) - 우선순위 낮음. 나머지 미신청(여행/패션/VPN)은 콘텐츠 무관, 스킵.
