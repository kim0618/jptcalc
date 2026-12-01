#!/bin/bash
# GSC 색인 요청을 크롬(새 창, 최대화)으로 넣는다. 사용: ./index_request.sh 8 9   (글 번호들)
set -e
D=/mnt/c/Users/jinsung/Downloads/claude-chrome/page; mkdir -p "$D"
URLS=""; for n in "$@"; do URLS="$URLS  https://jptcalc.tistory.com/$n
"; done
cat > "$D/index-req-prompt.txt" <<P
A NEW Chrome window (its tab is titled claude-job) was just opened for this job: do all work in that new window, never in the user's existing windows. Do not close the claude-job tab.
Task: in Google Search Console (the user's own property https://jptcalc.tistory.com/ , already signed in to Google in this Chrome), request indexing for these URLs, one at a time:
$URLS
For each URL:
1. Open https://search.google.com/search-console?resource_id=https%3A%2F%2Fjptcalc.tistory.com%2F . Click the "URL 검사" (URL inspection) search box at the very top of the page, type the full URL, press Enter.
2. Wait for the inspection result. Record the status text shown.
3. If it is NOT on Google, click "색인 생성 요청" (REQUEST INDEXING), wait until the dialog says "색인 생성 요청됨", then close the dialog. If it is already on Google, do not request.
4. If a quota or error message appears, record it exactly and stop.
Do not change any other setting. Report in English per URL: inspection status, whether indexing was requested, final dialog text. Close the tab(s) you opened.
P
powershell.exe -NoProfile -Command "Start-Process chrome.exe -WindowStyle Maximized -ArgumentList '--new-window','--start-maximized','data:text/html,<title>claude-job</title>'"; sleep 4
EXE="$(ls -d /mnt/c/Users/jinsung/.vscode/extensions/anthropic.claude-code-*-win32-x64 | sort -V | tail -1)/resources/native-binary/claude.exe"; EXE_WIN="$(wslpath -w "$EXE")"
(cd /mnt/c/Users/jinsung && powershell.exe -NoProfile -Command "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; \$p = Get-Content -Raw -Encoding UTF8 'C:\Users\jinsung\Downloads\claude-chrome\page\index-req-prompt.txt'; \$p | & '$EXE_WIN' --chrome -p --output-format text --max-turns 60 --allowedTools 'mcp__claude-in-chrome__*'" 2>&1 | grep -v "^Permission allow rule\|^Warning: this sign-in" | tail -30)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File 'C:\Users\jinsung\Downloads\claude-chrome\close_job_windows.ps1' | tail -1
