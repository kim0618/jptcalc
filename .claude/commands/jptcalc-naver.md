---
description: 제이퍼 네이버 블로그(blog.naver.com/jptcalc) 1편 작성부터 Aside 예약발행까지 - 큐 칸 확인, 하위 검색어, 계산기 실측 숫자로 원고, 결과 캡처 4장, 별도 에이전트 재검증, 자동 검사, 예약·목록 확인. 사용자가 "제이퍼 네이버 작성해", "제이퍼 글 작성해", "제이퍼 다음꺼 쓰자"라고 할 때
---

# /jptcalc-naver

제이퍼 네이버 블로그 글 1편을 **예약 목록에 올라간 상태까지** 끝낸다. 사용자는 예약 목록(날짜·시각·제목)만 확인한다.
원칙: **고칠 게 사용자 눈에 띄기 전에 여기서 걸러진다.** 아래 단계 중 하나라도 건너뛰면 그 글은 끝난 게 아니다.
폼다 `/formda-naver`(~/formda/.claude/commands/formda-naver.md)를 제이퍼 형식으로 옮긴 것이다(12/10). 폼다 파일은 고치지 않는다.

원고 규칙 정본: `~/jptcalc/naverblog/rules-v7.md`(클로드 웹에서 쓰던 v7 원문, 11/19판). 아래 "v7과 다른 점"이 우선한다.
폴더: `~/jptcalc/naverblog/<MMDD>_<gNNN>/` (meta.json, body.txt, caps.json, cap1~4.png, cap1~4.txt)
도구(전부 `~/jptcalc/naverblog/`, 배포 필터 `.deploy-filter`에서 `/naverblog/` 제외됨):
- `queue_left.py`: 큐 남은 칸·다음 칸·g번호
- `capture_calc.mjs <폴더>`: caps.json대로 실서버 계산기에 값을 넣고 결과 영역을 찍는다(capN.png + capN.txt 첫 줄 `HEADLINE: 대표값`)
- `check_post.py <폴더>`: 원고 자동 검사(v7 규칙 + 캡처 대표값과 본문 대조)
- `build_publish.py <폴더> [--dry]`: 검사 → 예약 스크립트 생성 → 문법 검사
- `preview_reserved.py <폴더>`: 예약된 글을 꺼내 독자 화면(뷰어 CSS)으로 그려 `<폴더>/preview/pv*.png` + **자동 대조**(제목, 본문 줄 전부, 캡처 수, 링크, 예약 목록 같은 날짜 중복). 끝에 `대조 OK`가 나와야 한다(12/10 추가)

## v7과 다른 점 (12/10 실제 운영 기준)
- 원고는 클로드 웹이 아니라 여기서 쓴다. v7 §5 전달 형식(코드블록·썸네일 문구·캡처 가이드)은 필요 없다. 대신 폴더 파일을 만든다.
- **캡처 = 계산기 결과 영역**(결과 카드부터 "결과 복사" 버튼 줄까지, 모바일 폭). v7 §8은 "입력 화면"이라 적혀 있지만 12/4·12/8·12/10·12/21 실제 글은 모두 결과 영역이다. capture_calc.mjs가 찍는다.
- 숫자 검증은 v7 §9의 JS 포팅 대신 **실서버 계산기 결과(capN.txt)**가 1차 근거다. 계산기 공식 자체가 맞는지는 4단계 재검증이 원문·고시로 본다. 입력 단위(만원/원)는 v7 §9 그대로 주의(12/10 시험에서 총급여를 원으로 넣어 6,000억이 나온 걸 check_post가 잡음).
- 캡처 자리 표시는 `----- [캡처 N 삽입] 조건 -----`(v7식 `----- 여기에 캡처N 삽입 (조건) -----`도 읽는다). 각 케이스 소제목(■ 결과 숫자) 바로 아래에 둔다.
- 링크 3개(폼다 링크를 넣으면 4개, `utm_source=naver_blog&utm_campaign=gNNN&utm_content=formda`, 주 1편 상한). 제이퍼 링크는 `https://www.jptcalc.kr/...`.

## 0. 큐에서 다음 칸 고르기
- **맨 먼저** `python3 ~/jptcalc/naverblog/queue_left.py`. 남은 칸이 **3개 이하**(종료 코드 2)면 원고를 쓰기 전에 멈추고 사용자에게 먼저 알린다: "큐가 N개 남았습니다(날짜·주제). 이번 글을 쓸까요, 새 큐부터 잡을까요?" 새 큐는 사용자가 정하라고 할 때만 잡는다.
- 큐: `~/jptcalc/naverblog-queue.md` 마지막 배정 표. g번호는 queue_left.py가 찍는 값(직전 글 +1). 처음 쓰는 날이면 직전 예약 글을 편집기로 열어 UTM 번호를 확인한다(12/10: 12/21 = g272 확인).
- 그 칸의 **계산기 전제**를 먼저 확인한다(v7 §14·§16 ★주의). 필요한 입력 칸이 없거나(취득세 생애최초) 값을 바꿔도 결과가 안 변하면(장기요양) 캡처 4장을 못 나누니 쓰지 말고 사용자에게 교체를 묻는다. `node ~/.claude/tools/calc-runner/describe.mjs <계산기 경로> --live`로 칸을 본다(PW_EXEC 필요, 아래).
- 카니발 판정(v7 §3): `~/jptcalc/naverblog-ledger.tsv`와 rules-v7.md §15 발행 기록에서 같은 계산기 글을 찾고, 제목 숫자를 calc-runner로 역산해 축을 특정한다. 그 글이 쓴 기준 금액·조건은 본문에서 전부 뺀다. 계산기 페이지 예시값도 피한다.
  - **티스토리·사이트 글도 같이 본다(12/18 추가)**: `grep -l <주제어> ~/jptcalc/tistory/posts/*.html ~/jptcalc/blog/posts/*.html`로 같은 주제 글을 찾아 금액·경계·반전을 피한다. 큐 표의 "블로그 0편"은 네이버 기준일 수 있다. 12/18 g279 첫 원고가 티스토리 t004·사이트 rent-tax-credit-guide와 판박이(총급여 축, 5,500/5,600 경계)라 원고·캡처를 두 번 다시 만들었다.

## 1. 하위 검색어 조사 (`/keyword jptcalc` 방식)
- 큐 제목의 헤드 검색어(앞 12자)를 씨앗으로 자동완성 확장 → 키워드사운드 12개월 검색량. 결과는 `~/tools/kwsound/runs/jptcalc-<날짜>-<주제>/`.
- 하위 검색어 4~6개를 고른다(조건형·비교형·기한형). 고른 검색어는 **표현 그대로** 도입·개념 소제목·알아둘 것 항목에 넣는다. 제목은 큐 제목을 쓴다(축이 겹칠 때만 하이픈 뒤를 고치고 보고에 적는다).
- 명령(12/10 g274 실행 순서, 약 5분):
  ```
  R=~/tools/kwsound/runs/jptcalc-<YYYYMMDD>-<주제>; mkdir -p $R
  printf '<헤드 검색어>\n<변형1>\n...' > $R/seeds.txt           # 씨앗 3~5개
  python3 ~/tools/kwsound/kw.py expand $R/seeds.txt $R             # 자동완성 → candidates.tsv
  cut -f1 $R/candidates.tsv | grep -v -E '<지역·브랜드·디시 등 무관어>' > $R/keywords.txt
  python3 ~/tools/kwsound/kw.py groups $R/keywords.txt $R
  LD_LIBRARY_PATH=$HOME/.local/emulib node ~/tools/kwsound/harvest.js $R/groups.txt $R/out
  python3 ~/tools/kwsound/kw.py summary $R jptcalc; sort -t$'\t' -k2,2nr $R/summary.tsv | head -30 | cut -f1-3,7
  ```
- meta.json `keyword`에 헤드 검색어를 적는다(check_post가 제목 앞 12자에 있는지 본다).

## 2. 케이스 4개 확정 + 캡처
- 공통 값(바꾸지 않는 것)과 바꾸는 값 한두 칸을 정해 `caps.json`을 쓴다:
  `{"calc":"/calc/…/","common":{"inputs":{"id":"값"},"clicks":["그룹:버튼글자"]},"caps":[{"inputs":{…}},…4개]}`
  입력 id·세그먼트 그룹 이름은 describe.mjs 출력 그대로. select도 inputs에 값으로 넣는다.
- `cd ~/jptcalc/naverblog && node capture_calc.mjs <폴더>` → 대표값 4개가 찍힌다. 대표값이 케이스 사이에 의미 있게 달라야 한다(같으면 케이스를 다시 잡는다).
- 숫자 입력 칸은 정수만 받는다(`data-ds-num`이 소수점을 지움: 253.284 → 253284). 환급·납부처럼 기준값이 섞이는 계산기는 공통 입력(예: 기납부세액)을 정수 만원으로 고정하고, 고정값을 원고에 밝힌다(12/10 g274: 기납부 260만원 고정, 기부 없을 때 값은 run.mjs로 따로 재서 본문에 씀).
- 케이스 하나는 "한도·경계에 걸리는 경우"(산출세액 한도, 12억 경계 등)로 두면 비교가 산다.
- cap1~4.png를 **Read로 전부 열어 본다**: 잘림, 광고·제휴 문구, 서식 깨짐(12/10 확인: bonus-pay·premium-pay·ordinary-wage는 결과 상단 카드 스타일이 사이트에서 빠져 있음), 입력이 반영된 숫자인지.
- 본문 숫자는 **화면 표시 단위 그대로**(v7 §9). capN.txt의 표기를 따른다.

## 3. 원고 (body.txt, meta.json)
v7 §6 구조·금지를 따른다. 요약:
- 해요체, 짧은 줄, 생각 단위 빈 줄. 공백 포함 2,700~2,900자 목표(check_post는 2,400~3,100 밖이면 실패).
- 도입(3~8줄) → `■ 개념` + 상단 CTA → `■ 케이스` 4개(소제목에 결과 숫자, 바로 아래 캡처 표시) → `■ 한눈에 비교`(변주) → `■ 알아둘 것`(하나~ 4~6개, 변주) → 댓글 유도 한 줄 → 하단 CTA → `이어서 보면 좋은 계산기`(또는 글) + 링크.
- 캡처 바로 아래 첫 문장에 화면 숫자를 반복하지 않는다. 계산기 화면 묘사(색·버튼·아이콘·사이드바) 금지. 마크다운 볼드·표·em dash 금지. 이전 글을 번호·날짜로 언급 금지. 강조는 [대괄호]·"따옴표".
- 도입 유형·섹션명은 직전 예약 글들과 다르게 돌린다(예약 목록 제목 + 최근 발행 글 본문과 비교).
- 법·고시 숫자(★)는 원문으로 확인한 것만(`~/jptcalc/scripts/law-render.mjs`, 국세청·공단 고시). 조문이 직접 말하지 않는 해석은 구분해 적는다.
- CTA 줄: `👉 <계산기명>: https://www.jptcalc.kr<경로>?utm_source=naver_blog&utm_campaign=<gNNN>&utm_content=top`(하단은 bottom). 이어서 링크는 UTM 없이. 프리필 금지.
- meta.json: `{"gno":"g273","date":"YYYY-MM-DD","time":"09:00","category":"1. 부동산 계산"(6개 중 정확히),"title","keyword","tags":[8개, 한글·영문·숫자만],"calc":"/calc/…/"}`. 카테고리 연속·주 2편 상한은 큐가 이미 맞춰 둠.

## 4. 별도 에이전트 재검증 (작성 맥락 없이)
Agent(general-purpose)에 폴더 경로·rules-v7.md·큐 행, **그리고 이 파일의 "v7과 다른 점" 절**(안 주면 결과 영역 캡처를 v7 §8 위반으로 지적한다, 12/10 g274), 사이트에 같은 주제 블로그 글이 있으면 그 경로(숫자·결론 판박이 확인용)만 주고 아래를 **전부** 보게 한다. 결과에서 틀린 것·티 나는 것만 고친다.
1. 숫자: 본문 숫자를 capN.txt와 대조하고, 같은 계산기를 calc-runner `run.mjs --live`로 다시 돌려 본문의 다른 숫자(차이·배수·비율)도 재계산.
2. 외부 기준(★): 세율·한도·요율·고시를 공식 원문(law.go.kr·국세청·공단)으로 확인, 적용 연도(귀속연도)와 시행일.
3. 카니발: ledger·rules-v7 §15에서 같은 계산기 글의 제목 숫자를 역산해 축·기준 금액이 겹치는지. 티스토리(`~/jptcalc/tistory/posts/`)·사이트 블로그(`~/jptcalc/blog/posts/`)의 같은 주제 글과 숫자·반전이 판박이인지도(경로를 지시에 넣는다).
4. v7 금지 목록(§6·§11): 화면 묘사, 캡처 아래 숫자 반복, 이전 글 언급, 프리필, 링크 수.
5. 하위 검색어가 표현 그대로 들어갔는지.
6. 문체: AI 티 나는 대구·나열, 같은 어미 연속, 최근 예약·발행 글과 도입·섹션명·마무리 문장이 판박이인지.
7. 캡처 자리: 각 캡처가 해당 케이스 소제목 바로 아래인지, 캡처 순서 = 케이스 순서.

## 5. 자동 검사 → 드라이런 → 예약
```
cd ~/jptcalc/naverblog
python3 build_publish.py <폴더> --dry      # check_post.py 먼저, 실패하면 publish.js 안 만듦
cp <폴더>/publish.js /mnt/c/Users/jinsung/aside_tmp/<gNNN>.js
cd /mnt/c/Users/jinsung && <aside.exe> repl --profile e137c914-2d24-4870-a66e-c414c5b223f5 --agent claude-code --title "<gNNN> 드라이런" --file 'C:\Users\jinsung\aside_tmp\<gNNN>.js'
```
- aside.exe: `/mnt/c/Users/jinsung/AppData/Local/Aside/CLI/versions/win-x64/<버전>/aside.exe`(`ls`로 최신). stdin 파이프 금지.
- **Aside 프로필(12/17~)**: 사용자가 Aside 프로필을 블로그별로 나눴다. 모든 `aside.exe repl`에 `--profile e137c914-2d24-4870-a66e-c414c5b223f5`(김진성 (제이퍼))를 붙인다(목록: `aside.exe host profiles`, 폼다 1a793371…, 부모 076dfffe…). 빼면 첫 프로필(폼다)로 열려 jaybuilds로 넘어가고 "붙여넣기 확인 실패"로 멈춘다(12/17 g278). preview_reserved.py는 12/17에 프로필을 넣어 둠.
- 드라이런 출력에서 `검사 OK`, `줄 수 원고/편집기` 같음, 구성(text/image 번갈아 4장), 링크 3~4개, 발행설정(카테고리·태그 8·날짜·09:00·pre true) 확인. 통과하면 `--dry` 없이 다시 만들어 실행. 출력에 `예약 후 URL`이 있어야 예약된 것.
- 일시 오류(`Element is not visible`)로 멈추면 한 번 더 실행하고, 그 뒤 예약 목록에서 같은 날짜 중복이 없는지 본다.
- calc-runner 실행 시 `export PW_EXEC=$(ls ~/.cache/ms-playwright/chromium-1223/chrome-linux*/chrome)`.

## 6. 예약 목록·화면 확인 후 보고
- `python3 ~/jptcalc/naverblog/preview_reserved.py <폴더>` → `preview/pv*.png`를 **전부 Read로 본다**: 캡처 위치(소제목 바로 아래), 잘림, 문단 빈 줄, 링크 줄. 문제가 있으면 고쳐 다시 예약(제목 같으면 옛 예약 먼저 삭제, 다르면 새로 예약 후 옛 것 삭제. `button[class*=delete_button]` evaluate click, 확인창 없음).
- 예약 목록·중복은 preview_reserved.py가 같이 본다. 목록만 따로 볼 때: `aside.exe repl --profile e137c914-2d24-4870-a66e-c414c5b223f5 --agent claude-code --title "제이퍼 예약 목록" --file 'C:\Users\jinsung\aside_tmp\jpt_list.js'`(원본 `~/jptcalc/naverblog/jpt_list.js`).
- 큐 표 해당 행 `[ ]` → `[x]`로 바꾸고 g번호를 적는다: `| [x] b16 g274 |`. 제목이 큐와 다르면 같은 칸 g번호 뒤 괄호에 적는다(queue_left.py가 읽음, 큐 규칙 7). rules-v7.md §16 표는 11/26 이후 갱신이 안 됐으니 큐는 naverblog-queue.md만 본다.
- 보고: 제목, 예약 일시, g번호, 케이스 4개 대표값, 하위 검색어 반영, 재검증에서 고친 것, 검사 결과.
- 보고 맨 끝에 **"사용자 확인 필요"** 칸을 반드시 둔다: 2차 자료로만 확인한 주장, 재검증과 판단이 갈린 것, 사용자 결정 필요(칸 교체, 계정 로그인, 사이트 계산기 이상 등). 없으면 "확인할 것 없음, 예약 목록만 보시면 됩니다" 한 줄.

## 알아 둘 것
- 제목 30자 상한 때문에 큐 제목을 줄여야 하는 경우가 있다(12/10 b16 34자 → 30자). 줄이면 보고와 큐 행에 적는다.
- 예약본의 "사진 설명을 입력하세요."는 빈 캡션 자리표시라 발행 화면에 안 나온다(대조에서 자동 제외).
- 붙여넣기는 합성 paste 이벤트(DataTransfer). 시스템 클립보드를 안 쓴다.
- Aside repl 스크린샷은 실패(CDP 시간초과) → 화면 확인은 preview_reserved.py.
- 편집기 글자 크기 클래스 `se-fs15` ↔ 뷰어 CSS `se-fs-fs15`: preview_reserved.py가 바꿔서 그린다(12/10 전 폼다 미리보기는 본문이 11px로 그려졌음).
- 실패·드라이런은 임시저장을 남긴다 → 다음 실행 때 복구 팝업을 스크립트가 취소한다(정상).
- 글마다 새 대화가 가볍다(폼다 대화 요청당 15만 토큰 교훈).
