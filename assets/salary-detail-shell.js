
(function(){
  const path=(location.pathname||'').replace(/index\.html$/,'').replace(/\/+$/,'/') || '/';
  const pages={
    '/calc/salary/take-home-pay/': {
      key:'take-home-pay',
      quick:['4대보험 요율은 매년 변경되므로 최신 요율을 확인하세요.','소득세는 간이세액표 기준으로 원천징수되며, 부양가족 수에 따라 달라집니다.','부양가족 공제를 반영하면 월 실수령액이 달라질 수 있습니다.','비과세 항목(식대, 차량유지비 등)을 정확히 입력해야 실수령액이 맞습니다.'],
      related:[['/calc/salary/comparison/','연봉 비교','⚖️'],['/calc/salary/job-change/','이직 연봉 비교','📊'],['/calc/salary/hourly-wage/','시급·일급 변환','⏱️']],
      guides:[['/blog/posts/salary-5000-takehome.html','연봉 5,000만원 실수령액은 얼마? 2026년 기준'],['/blog/posts/salary-comparison-guide.html','연봉 비교 분석법 - 동종업계 내 내 연봉 위치 파악하기']]
    },
    '/calc/salary/comparison/': {
      key:'comparison',
      quick:['연봉이 높아도 실수령액 차이는 세금 구간에 따라 달라집니다.','과세표준 구간이 바뀌면 세율이 급격히 올라갈 수 있습니다.','복리후생(식대, 교통비, 성과급 등)도 함께 비교해야 정확합니다.','총 보상(연봉+상여+복리후생)을 기준으로 비교하세요.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/job-change/','이직 연봉 비교','📊'],['/calc/salary/raise-rate/','연봉 인상률','📈']],
      guides:[['/blog/posts/salary-comparison-guide.html','연봉 비교 분석법 - 동종업계 내 내 연봉 위치 파악하기'],['/blog/posts/salary-negotiation.html','이직 연봉 협상 전략 - 얼마나 올려야 실제로 이득일까?']]
    },
    '/calc/salary/hourly-wage/': {
      key:'hourly-wage',
      quick:['월 소정근로시간은 주 40시간 기준 209시간이 표준입니다.','연장·야간·휴일 근로는 통상시급의 1.5배로 계산됩니다.','2027년 최저시급 기준을 확인하고 비교해 보세요.','파트타임·아르바이트는 주휴수당 포함 여부를 확인하세요.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/raise-rate/','연봉 인상률','📈'],['/calc/salary/job-change/','이직 연봉 비교','📊']],
      guides:[['/blog/posts/hourly-wage-guide.html','내 연봉을 시급으로 환산하면 얼마? 실질 시급 계산법'],['/blog/posts/minimum-wage-2026.html','2027년 최저시급 10,700원 - 월급 223만원, 주휴수당 계산까지']]
    },
    '/calc/salary/job-change/': {
      key:'job-change',
      quick:['이직 시 최소 10~15% 이상 인상이 일반적인 기준입니다.','연봉 외 숨은 비용(통근비, 복지, 퇴직금 차이)도 고려하세요.','퇴직금 정산 시점에 따라 실질 수령액이 달라질 수 있습니다.','연봉 협상 시 기본급과 성과급 비율을 확인하세요.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/comparison/','연봉 비교','⚖️'],['/calc/salary/raise-rate/','연봉 인상률','📈']],
      guides:[['/blog/posts/salary-negotiation.html','이직 연봉 협상 전략 - 얼마나 올려야 실제로 이득일까?'],['/blog/posts/salary-raise-guide.html','연봉 인상률 계산법 - 3% 오르면 실수령액 실제로 얼마 늘까?']]
    },
    '/calc/salary/raise-rate/': {
      key:'raise-rate',
      quick:['물가상승률을 반영해야 실질 인상률을 알 수 있습니다.','복리 효과로 매년 소폭 인상도 장기적으로 큰 차이를 만듭니다.','인상 후 과세표준 구간이 바뀌면 실수령 인상률이 낮아질 수 있습니다.','업종·직군별 평균 인상률과 비교해 보세요.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/comparison/','연봉 비교','⚖️'],['/calc/salary/job-change/','이직 연봉 비교','📊']],
      guides:[['/blog/posts/raise-rate-industry.html','연봉인상률 2026 - 업종·연차별 적정 기준표와 협상 전략'],['/blog/posts/salary-raise-guide.html','연봉 인상률 계산법 - 3% 오르면 실수령액 실제로 얼마 늘까?'],['/blog/posts/salary-comparison-guide.html','연봉 비교 분석법 - 동종업계 내 내 연봉 위치 파악하기']]
    },
    '/calc/salary/severance/': {
      key:'severance',
      quick:['퇴직금은 최근 3개월 평균임금 × 근속연수로 계산됩니다.','1년 미만 근무 시 퇴직금 지급 의무가 없을 수 있습니다.','퇴직소득세는 근속연수에 따라 공제가 적용되어 일반소득보다 세율이 낮습니다.','퇴직연금(DB/DC) 유형에 따라 수령 방식과 금액이 다릅니다.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/unemployment/','실업급여','🛟'],['/calc/salary/job-change/','이직 연봉 비교','📊']],
      guides:[['/blog/posts/severance-pay-guide.html','퇴직금 계산법과 지급 기준 완벽 정리 2026'],['/blog/posts/unemployment-benefit-guide.html','실업급여 수급 자격과 계산법 완벽 가이드']]
    },
    '/calc/salary/unemployment/': {
      key:'unemployment',
      quick:['자발적 퇴사는 원칙적으로 실업급여 수급 대상이 아닙니다.','실업급여는 퇴직 전 3개월 평균임금의 60%를 기준으로 산정됩니다.','수급 기간은 연령과 고용보험 가입 기간에 따라 120~270일입니다.','구직활동 보고를 성실히 이행해야 급여가 지속 지급됩니다.'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/severance/','퇴직금','📦'],['/calc/salary/job-change/','이직 연봉 비교','📊']],
      guides:[['/blog/posts/unemployment-benefit-guide.html','실업급여 수급 자격과 계산법 완벽 가이드'],['/blog/posts/severance-pay-guide.html','퇴직금 계산법과 지급 기준 완벽 정리 2026']]
    },
    '/calc/salary/weekly-holiday-pay/': {
      key:'weekly-holiday-pay',
      quick:['주 15시간 이상 근무 + 개근 시 주휴수당이 발생합니다.','단시간 근로자는 (주 소정근로시간÷40)×8시간으로 비례 계산합니다.','주 40시간을 넘게 일해도 주휴수당은 40시간 기준입니다.','월급제는 보통 월 209시간에 주휴수당이 포함되어 있습니다.'],
      related:[['/calc/salary/hourly-wage/','시급·일급 변환','⏱️'],['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/salary/unemployment/','실업급여','🛟']],
      guides:[['/blog/posts/minimum-wage-2026.html','2027년 최저시급 10,700원 - 월급 223만원, 주휴수당 계산까지'],['/blog/posts/hourly-wage-guide.html','내 연봉을 시급으로 환산하면 얼마? 실질 시급 계산법']]
    },
    '/calc/salary/ordinary-wage/': {
      key:'ordinary-wage',
      quick:['통상임금 = 기본급 + 정기·일률적으로 지급되는 고정수당 + 정기상여금입니다.','통상시급은 월 통상임금을 월 소정근로시간 209시간으로 나눠 구합니다.','2024년 12월 대법원 판결로 재직조건부 정기상여금도 통상임금에 포함됩니다.','연장·야간·휴일근로수당과 연차수당, 주휴수당이 모두 통상임금 기준으로 계산됩니다.'],
      related:[['/calc/salary/annual-leave-pay/','연차수당','🏖️'],['/calc/salary/weekly-holiday-pay/','주휴수당','🗓️'],['/calc/salary/hourly-wage/','시급·일급 변환','⏱️']],
      guides:[['/blog/posts/ordinary-wage-guide.html','통상임금 계산법 2027 - 기본급·고정수당으로 통상시급 구하는 법'],['/blog/posts/annual-leave-guide.html','직장인 연차 일수와 수당 - 입사 1년 미만도 11일 생긴다'],['/blog/posts/parental-leave-pay.html','육아휴직급여 계산법 2027 - 통상임금 100%·6+6 최대 4,000만원, 매월 실수령액은 얼마일까'],['/blog/posts/minimum-wage-2026.html','2027년 최저시급 10,700원 - 월급 223만원, 주휴수당 계산까지']]
    },
    '/calc/salary/average-wage/': {
      key:'average-wage',
      quick:['1일 평균임금 = 최근 3개월 임금총액 ÷ 그 기간 총일수, 상여금·연차수당은 연간액의 3/12이 산입됩니다.','산정된 평균임금이 통상임금보다 적으면 통상임금을 평균임금으로 합니다(근로기준법 제2조 제2항).','산재 휴업급여는 원칙 평균임금의 70%지만, 저소득자는 90%로, 요양이 3일 이내면 미지급됩니다.','2027년 최고 보상기준 274,575원을 넘으면 평균임금이 아무리 높아도 휴업급여는 하루 192,203원으로 고정됩니다.'],
      related:[['/calc/salary/severance/','퇴직금','📦'],['/calc/salary/ordinary-wage/','통상임금','⏱️'],['/calc/salary/unemployment/','실업급여','🛟']],
      guides:[['/blog/posts/average-wage-guide.html','평균임금 계산법 2027 - 산재 휴업급여 얼마 받는지 계산하기'],['/blog/posts/severance-pay-guide.html','퇴직금 계산법과 지급 기준 완벽 정리 2026'],['/blog/posts/unemployment-benefit-guide.html','실업급여 수급 자격과 계산법 완벽 가이드']]
    },
    '/calc/salary/year-end-tax/': {
      key:'year-end-tax',
      quick:['환급액 = 기납부세액 - 결정세액이고, 지방소득세 10%가 따로 붙습니다.','신용카드는 소득공제라 100만원당 환급이 작고, 연금저축·IRP는 세액공제라 15%(총급여 5,500만원 초과 12%)가 돌아옵니다.','세액공제 합계가 산출세액을 넘으면 초과분은 사라집니다(소득세법 제61조).'],
      related:[['/calc/salary/take-home-pay/','연봉 실수령액','💵'],['/calc/tax/medical-expense/','의료비 세액공제','🏥'],['/calc/salary/severance/','퇴직금','📦']],
      guides:[['/blog/posts/year-end-refund-timing-claim-guide.html','연말정산 환급금 지급일 2027 - 2월 월급에 안 들어올 때, 공제를 빠뜨렸다면 경정청구 5년'],['/blog/posts/job-change-year-end-tax-guide.html','이직 후 연말정산 2026 - 전 직장 영수증 제출, 중도퇴사자 5월 신고, 환급이 뒤집히는 경우'],['/blog/posts/year-end-housing-subscription-deduction-guide.html','주택청약 소득공제 2026 - 300만원 한도와 무주택 조건, 전세대출 있으면 0원 되는 구간'],['/blog/posts/year-end-education-credit-guide.html','연말정산 교육비 공제 2026 - 학원비 되는 경우와 알바하는 대학생 등록금'],['/blog/posts/year-end-donation-credit-guide.html','연말정산 기부금 공제 2026 - 한도·공제율·이월, 50만원 내도 환급이 0원일 때'],['/blog/posts/parents-dependent-deduction-guide.html','부모님 인적공제 소득 100만원 기준 2026 - 국민연금은 연 516만원까지 됩니다'],['/blog/posts/rent-tax-credit-guide.html','월세 세액공제 조건과 계산 2026 - 최대 170만원, 총급여 5,500만원 넘으면 15%로 줄어듭니다'],['/blog/posts/hometown-donation-tax-credit-guide.html','고향사랑기부제 세액공제 2026 - 10만원은 전액, 20만원은 14.4만원 환급과 12월 31일 마감'],['/blog/posts/year-end-withholding-receipt-guide.html','원천징수영수증 보는 법 2026 - 결정세액·기납부세액·차감징수세액 읽는 순서와 발급 기한'],['/blog/posts/year-end-tax-refund-guide.html','연말정산 환급액 계산법 2026 - 카드 100만원은 약 2.5만원, 연금저축 100만원은 16.5만원'],['/blog/posts/year-end-tax-2026-changes.html','연말정산 2026년 귀속 달라진 점 - 자녀세액공제 9세·카드 자녀 한도·월세 배우자 공제']]
    }
  };
  let cfg=pages[path];
  if(!cfg){
    // registry에 등록된 계산기면 pages 항목 없어도 활성화(사이드바·관련계산기 자동). quick/guides만 비움.
    var sm=path.match(/\/calc\/([^/]+)\/([^/]+)\//);
    var R=window.CALC_REGISTRY;
    if(sm && R && R[sm[1]] && R[sm[1]].calcs.some(function(c){return c.slug===sm[2];})){
      var others=R[sm[1]].calcs.filter(function(c){return c.slug!==sm[2];}).slice(0,3);
      cfg={key:sm[2], quick:[], related:others.map(function(c){return ['/calc/'+sm[1]+'/'+c.slug+'/', c.name, c.icon];}), guides:[]};
    } else return;
  }

  const style=document.createElement('style');
  style.textContent=`
    .site-header{position:sticky!important;top:0!important;z-index:200!important;background:rgba(15,17,23,.95)!important;backdrop-filter:blur(12px)!important;border-bottom:1px solid rgba(255,255,255,.06)!important;padding:0!important;}
    .sh-inner{max-width:1400px;margin:0 auto;padding:0 24px;height:60px;display:flex;align-items:center;gap:32px;}
    .sh-logo{display:flex;align-items:center;gap:10px;text-decoration:none;flex-shrink:0;}
    .sh-logo-icon{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;overflow:hidden;flex-shrink:0;}
    .sh-logo-text{font-size:18px;font-weight:900;color:#fff;letter-spacing:-.5px;line-height:1;}
    .sh-nav{display:flex;align-items:center;gap:2px;flex:1;min-width:0!important;}
    .sh-nav-item{display:flex;align-items:center;gap:6px;padding:6px 12px;border-radius:8px;text-decoration:none;font-size:13px;font-weight:600;color:#9CA3AF;transition:all .15s;white-space:nowrap;}
    .sh-nav-item:hover{background:rgba(255,255,255,.06);color:#fff;}
    .sh-nav-item.sh-active{background:rgba(59,130,246,.12);color:#3B82F6;}
    .sh-nav-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0;}
    .sh-cta{margin-left:auto;flex-shrink:0;}
    .sh-btn-blog{padding:7px 14px;border-radius:8px;font-size:13px;font-weight:700;border:1px solid rgba(255,255,255,.2);background:transparent;color:#D1D5DB;text-decoration:none;transition:all .15s;display:inline-block;}
    .sh-btn-blog:hover{border-color:#3B82F6;color:#3B82F6;}
    .sh-hamburger{display:none;flex-direction:column;gap:5px;cursor:pointer;padding:4px;margin-left:auto;background:none;border:none;}
    .sh-hamburger span{display:block;width:22px;height:2px;background:#9CA3AF;border-radius:2px;}
    .mega-layout{max-width:1400px;margin:0 auto;padding:20px 24px;display:grid;grid-template-columns:220px minmax(0,1fr) 300px;gap:24px;align-items:start;}
    .mega-sidebar-left{position:sticky;top:88px;align-self:start;line-height:normal;}
    .msl-section{margin-bottom:20px;}
    .msl-title{font-size:10px;font-weight:800;letter-spacing:1px;color:#6B7280;text-transform:uppercase;margin-bottom:8px;padding:0 8px;}
    .msl-nav,.msl-calc-list{display:flex;flex-direction:column;gap:2px;}
    .msl-link,.msl-calc-btn{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:10px;text-decoration:none;font-size:13px;font-weight:600;color:#6B7280;transition:all .15s;background:none;border:none;width:100%;text-align:left;font-family:inherit;cursor:pointer;}
    .msl-calc-btn{font-size:12px;padding:8px 10px;border-radius:8px;gap:8px;}
    .msl-link:hover,.msl-calc-btn:hover{background:rgba(0,0,0,.04);color:#111827;}
    .msl-link.msl-active,.msl-calc-btn.msl-calc-active{background:rgba(59,130,246,.12);color:#3B82F6;}
    .msl-icon{font-size:16px;flex-shrink:0;width:20px;text-align:center;}
    .msl-badge{margin-left:auto;font-size:10px;font-weight:700;background:rgba(0,0,0,.06);border-radius:4px;padding:1px 6px;color:#6B7280;}
    .msl-link.msl-active .msl-badge{background:rgba(59,130,246,.15);color:#3B82F6;}
    .msl-divider{height:1px;background:rgba(0,0,0,.06);margin:10px 0;}
    .msl-calc-dot{width:5px;height:5px;border-radius:50%;background:#3B82F6;flex-shrink:0;}
    .mega-sidebar-right{position:sticky;top:88px;display:flex;flex-direction:column;gap:16px;align-self:start;}
    .msr-widget{background:#fff;border:1px solid rgba(0,0,0,.06);border-radius:14px;padding:18px;}
    .msr-widget-title{font-size:11px;font-weight:800;color:#6B7280;letter-spacing:.5px;text-transform:uppercase;margin-bottom:12px;}
    .msr-widget-list{display:flex;flex-direction:column;gap:4px;}
    .msr-widget-link{display:flex;align-items:flex-start;gap:8px;padding:8px 10px;border-radius:8px;text-decoration:none;transition:background .15s;}
    .msr-widget-link:hover{background:rgba(0,0,0,.04);}
    .msr-widget-icon{font-size:14px;flex-shrink:0;line-height:1.4;}
    .msr-widget-text{font-size:12px;font-weight:600;color:#6B7280;line-height:1.6;}
    .msr-widget-link:hover .msr-widget-text{color:#111827;}
    .mega-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:150;}
    .mega-overlay.open{display:block;}
    .page-wrap.salary-shell-main{max-width:none!important;width:100%!important;margin:0!important;padding:0!important;min-width:0;display:flex!important;flex-direction:column!important;gap:12px!important;}
    .salary-shell-main>*{margin-top:0!important;margin-bottom:0!important;min-width:0!important;}
    .salary-shell-main>.page-header{margin-bottom:0px!important;}
        .salary-shell-main .card{width:100%!important;box-sizing:border-box!important;}
    .salary-shell-main .card .field{min-width:0;}
    .salary-shell-main .card,
    .salary-shell-main .result-card,
    .salary-shell-main .explain-section,
    .salary-shell-main .siblings-section,
    .salary-shell-main .sibling-section,
    .salary-shell-main .guide-section{max-width:100%!important;}
    .salary-shell-main .guide-section{margin-top:0!important;gap:12px!important;}
    .salary-shell-main .guide-section>*{margin:0!important;}
    .salary-shell-main .sibling-section{display:none!important;}
    .salary-shell-main .article-info{margin-bottom:0!important;}
    .salary-shell-main .review-footer{margin-top:0!important;}
    .salary-shell-main .guide-section .review-footer{margin-top:0!important;}
    .salary-shell-main .guide-section>.update-note{margin-top:0!important;}
    .mobile-guides,.mobile-related{display:none;margin-top:16px;}
    .mobile-guides__title{font-size:11px;font-weight:800;color:#6B7280;letter-spacing:.5px;text-transform:uppercase;margin-bottom:8px;}
    .mobile-guides__list{display:flex;flex-direction:column;gap:6px;}
    .mobile-guides__link{display:flex;align-items:center;gap:10px;padding:11px 14px;background:#fff;border:1px solid rgba(0,0,0,.06);border-radius:12px;text-decoration:none;transition:border-color .15s;}
    .mobile-guides__link:hover{border-color:#3B82F6;}
    .mobile-guides__icon{font-size:15px;flex-shrink:0;}
    .mobile-guides__text{font-size:13px;font-weight:600;color:#374151;flex:1;line-height:1.4;}
    @media (max-width:1199px){.mega-layout{grid-template-columns:220px minmax(0,1fr);} .mega-sidebar-right{display:none;}}
    @media (max-width:767px){.sh-inner{padding:0 16px;} .sh-nav,.sh-cta{display:none;} .sh-hamburger{display:flex;} .mega-layout{grid-template-columns:1fr;padding:16px;gap:16px;} .mega-sidebar-left{display:none;} .mega-sidebar-left.open{display:block;position:fixed;top:60px;left:0;bottom:0;width:260px;background:#fff;border-right:1px solid rgba(0,0,0,.06);padding:20px 12px;overflow-y:auto;z-index:200;} .mobile-related,.mobile-guides{display:block;} }
  `;
  document.head.appendChild(style);

  const header=document.querySelector('header.site-header');
  if(header){
    header.innerHTML=`<div class="sh-inner">
      <a href="/" class="sh-logo">
        <div class="sh-logo-icon"><img src="/assets/logo.svg" alt="제이퍼 계산기 로고" style="width:32px;height:32px;display:block;" /></div>
        <span class="sh-logo-text">제이퍼<span style="color:#818CF8">계산기</span></span>
      </a>
      <nav class="sh-nav">
        <a href="/calc/realestate/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#F59E0B"></span>부동산</a>
        <a href="/calc/salary/" class="sh-nav-item sh-active"><span class="sh-nav-dot" style="background:#3B82F6"></span>이직/연봉</a>
        <a href="/calc/tools/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#14B8A6"></span>생활·도구</a>
        <a href="/calc/tax/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#10B981"></span>프리랜서 세금</a>
        <a href="/calc/pension-welfare/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#0EA5E9"></span>연금·복지</a>
        <a href="/calc/finance/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#6366F1"></span>금융·이자</a>
        <a href="/calc/date/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#F97316"></span>날짜·D-day</a>
        <a href="/calc/health/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#10B981"></span>건강</a>
        <a href="/calc/ai/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#8B5CF6"></span>AI/테크</a>
        <a href="/calc/pet/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#F472B6"></span>반려동물</a>
        <a href="/calc/auto/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#EF4444"></span>자동차</a>
        <a href="/calc/baby/" class="sh-nav-item"><span class="sh-nav-dot" style="background:#84CC16"></span>출산·육아</a>
      </nav>
      <div class="sh-cta"><a href="/blog/" class="sh-btn-blog">블로그</a></div>
      <button class="sh-hamburger" type="button" aria-label="메뉴 열기"><span></span><span></span><span></span></button>
    </div>`;
  }

  const main=document.querySelector('main.page-wrap');
  if(!main || main.classList.contains('salary-shell-main')) return;
  main.classList.add('salary-shell-main');

  const overlay=document.createElement('div');
  overlay.className='mega-overlay';
  overlay.id='mega-overlay';
  const layout=document.createElement('div');
  layout.className='mega-layout';

  // ── registry 기반 (calc-registry.js 로드 시 자동, 미로드 시 하드코딩 fallback) ──
  const REG = window.CALC_REGISTRY, CATORDER = window.CALC_CAT_ORDER, CURCAT = 'salary';
  const calcItems = (REG && REG[CURCAT])
    ? REG[CURCAT].calcs.map(c=>[c.slug, c.name, `/calc/${CURCAT}/${c.slug}/`])
    : [
        ['take-home-pay','연봉 실수령액','/calc/salary/take-home-pay/'],
        ['comparison','연봉 비교','/calc/salary/comparison/'],
        ['hourly-wage','시급·일급 변환','/calc/salary/hourly-wage/'],
        ['weekly-holiday-pay','주휴수당','/calc/salary/weekly-holiday-pay/'],
        ['job-change','이직 연봉 비교','/calc/salary/job-change/'],
        ['raise-rate','연봉 인상률','/calc/salary/raise-rate/'],
        ['severance','퇴직금','/calc/salary/severance/'],
        ['unemployment','실업급여','/calc/salary/unemployment/']
      ];
  const catNavHtml = (REG && CATORDER)
    ? '<a href="/" class="msl-link"><span class="msl-icon">🧮</span>전체 보기</a>' + CATORDER.map(cat=>{
        const c=REG[cat], act=(cat===CURCAT?' msl-active':'');
        return `<a href="/calc/${cat}/" class="msl-link${act}"><span class="msl-icon">${c.icon}</span>${c.name}<span class="msl-badge">${c.calcs.length}</span></a>`;
      }).join('')
    : `<a href="/" class="msl-link"><span class="msl-icon">🧮</span>전체 보기</a>
        <a href="/calc/realestate/" class="msl-link"><span class="msl-icon">🏠</span>부동산<span class="msl-badge">15</span></a>
        <a href="/calc/tax/" class="msl-link"><span class="msl-icon">💰</span>프리랜서 세금<span class="msl-badge">6</span></a>
        <a href="/calc/salary/" class="msl-link msl-active"><span class="msl-icon">📈</span>이직 / 연봉<span class="msl-badge">8</span></a>
        <a href="/calc/finance/" class="msl-link"><span class="msl-icon">🏦</span>금융 · 이자<span class="msl-badge">5</span></a>
        <a href="/calc/health/" class="msl-link"><span class="msl-icon">🏃</span>건강<span class="msl-badge">5</span></a>
        <a href="/calc/pension-welfare/" class="msl-link"><span class="msl-icon">🏛</span>연금·복지<span class="msl-badge">5</span></a>
        <a href="/calc/date/" class="msl-link"><span class="msl-icon">📅</span>날짜 · D-day<span class="msl-badge">5</span></a>
        <a href="/calc/ai/" class="msl-link"><span class="msl-icon">🤖</span>AI / 테크<span class="msl-badge">5</span></a>
        <a href="/calc/pet/" class="msl-link"><span class="msl-icon">🐾</span>반려동물<span class="msl-badge">5</span></a>`;
  const catTitle = (REG && REG[CURCAT]) ? REG[CURCAT].name : '이직 / 연봉';
  const left=document.createElement('aside');
  left.className='mega-sidebar-left';
  left.id='mega-sidebar-left';
  left.innerHTML=`
    <div class="msl-section">
      <div class="msl-title">카테고리</div>
      <nav class="msl-nav">${catNavHtml}</nav>
    </div>
    <div class="msl-divider"></div>
    <div class="msl-section">
      <div class="msl-title">${catTitle} 계산기</div>
      <div class="msl-calc-list">${calcItems.map(item=>`<a href="${item[2]}" class="msl-calc-btn ${item[0]===cfg.key?'msl-calc-active':''}"><span class="msl-calc-dot"></span>${item[1]}</a>`).join('')}</div>
    </div>`;

  const guidesWidget = (cfg.guides && cfg.guides.length)
    ? `<div class="msr-widget">
        <div class="msr-widget-title">관련 블로그</div>
        <div class="msr-widget-list">${cfg.guides.slice(0,3).map(g=>`<a href="${g[0]}" class="msr-widget-link"><span class="msr-widget-icon">📖</span><span class="msr-widget-text">${g[1]}</span></a>`).join('')}</div>
      </div>`
    : '';
  const right=document.createElement('aside');
  right.className='mega-sidebar-right';
  right.innerHTML=`
    <div class="msr-widget">
      <div class="msr-widget-title">관련 계산기</div>
      <div class="msr-widget-list">${cfg.related.map(item=>`<a href="${item[0]}" class="msr-widget-link"><span class="msr-widget-icon">${item[2]}</span><span class="msr-widget-text">${item[1]}</span></a>`).join('')}</div>
    </div>
    ${guidesWidget}`;

  if (cfg.related && cfg.related.length) {
    const mobileRelated = document.createElement('div');
    mobileRelated.className = 'mobile-related';
    mobileRelated.innerHTML =
      '<div class="mobile-guides__title">관련 계산기</div>' +
      '<div class="mobile-guides__list">' +
      cfg.related.map(item =>
        `<a class="mobile-guides__link" href="${item[0]}"><span class="mobile-guides__icon">${item[2]}</span><span class="mobile-guides__text">${item[1]}</span></a>`
      ).join('') +
      '</div>';
    main.appendChild(mobileRelated);
  }

  if (cfg.guides && cfg.guides.length) {
    const mobileGuides = document.createElement('div');
    mobileGuides.className = 'mobile-guides';
    mobileGuides.innerHTML =
      '<div class="mobile-guides__title">관련 블로그</div>' +
      '<div class="mobile-guides__list">' +
      cfg.guides.slice(0,3).map(g =>
        `<a class="mobile-guides__link" href="${g[0]}"><span class="mobile-guides__icon">📖</span><span class="mobile-guides__text">${g[1]}</span></a>`
      ).join('') +
      '</div>';
    main.appendChild(mobileGuides);
  }

  main.parentNode.insertBefore(overlay, main);
  main.parentNode.insertBefore(layout, main);
  layout.append(left, main, right);

  const hamburger=document.querySelector('.sh-hamburger');
  const toggle=function(){left.classList.toggle('open'); overlay.classList.toggle('open');};
  if(hamburger) hamburger.addEventListener('click', toggle);
  overlay.addEventListener('click', toggle);
})();
