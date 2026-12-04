/**
 * AI 모델 공통 데이터
 * 이 파일만 수정하면 다음 페이지에 자동 반영됩니다:
 *   - /calc/ai/api-token/   (API 토큰 비용 계산기 드롭다운 + 계산 로직)
 *   - /calc/ai/llm-comparison/  (LLM 성능·가격 비교표)
 *
 * 최종 확인: 2026-12-04
 *   (developers.openai.com/api/docs/pricing, platform.claude.com/docs/en/about-claude/pricing, ai.google.dev/gemini-api/docs/pricing)
 * 가격 변경 시 각 벤더 공식 사이트에서 확인 후 이 파일의 input/output 값만 업데이트하세요.
 */

window.AI_MODELS = {
  // 현행 라인업 (2026-12-04 공식 가격 페이지 확인, 입력/출력 $ per 1M 토큰, 표준 처리 기준)
  // coding·reasoning: 새 라인업은 벤더 공통 기준 점수 미확인이라 null (LLM 비교표에서 열 숨김)
  gpt62astra:        { name: 'GPT-6.2 Astra',        input:  8.00, output: 40.00, ctx: '1M',   coding: null, reasoning: null },
  gpt62sol:          { name: 'GPT-6.2 Sol',          input:  2.00, output: 10.00, ctx: '1M',   coding: null, reasoning: null },
  gpt61terra:        { name: 'GPT-6.1 Terra',        input:  1.00, output:  5.00, ctx: '1M',   coding: null, reasoning: null },
  gpt6luna:          { name: 'GPT-6 Luna',           input:  0.10, output:  0.50, ctx: '1M',   coding: null, reasoning: null },
  claude52fable:     { name: 'Claude Fable 5.2',     input:  8.00, output: 40.00, ctx: '1M',   coding: null, reasoning: null },
  claude55opus:      { name: 'Claude Opus 5.5',      input:  4.00, output: 20.00, ctx: '1M',   coding: null, reasoning: null },
  claude55sonnet:    { name: 'Claude Sonnet 5.5',    input:  2.00, output: 10.00, ctx: '1M',   coding: null, reasoning: null },
  // Haiku 5.5는 프롬프트 10만 토큰 이하 단가 (초과 시 $0.50 / $2.50)
  claude55haiku:     { name: 'Claude Haiku 5.5',     input:  0.10, output:  0.50, ctx: '1M',   coding: null, reasoning: null },
  gemini4carbon:     { name: 'Gemini 4 Carbon',      input:  4.00, output: 20.00, ctx: '1M',   coding: null, reasoning: null },
  gemini4neon:       { name: 'Gemini 4 Neon',        input:  3.00, output: 15.00, ctx: '1M',   coding: null, reasoning: null },
  gemini4hydrogen:   { name: 'Gemini 4 Hydrogen',    input:  1.50, output:  7.50, ctx: '1M',   coding: null, reasoning: null },
  gemini35flashlite: { name: 'Gemini 3.5 Flash-Lite', input: 0.30, output:  2.50, ctx: '1M',   coding: null, reasoning: null },
  // 이전 세대 (판매 중, 폐기 예정 미공지) - 계산기 드롭다운 뒤쪽에만 노출
  gpt54:             { name: 'GPT-5.4',              input:  2.50, output: 15.00, ctx: '1M',   coding: 91, reasoning: 91 },
  gpt54mini:         { name: 'GPT-5.4 mini',         input:  0.75, output:  4.50, ctx: '400K', coding: 82, reasoning: 80 },
  claude4sonnet:     { name: 'Claude Sonnet 4.6',    input:  3.00, output: 15.00, ctx: '1M',   coding: 92, reasoning: 90 },
};

// LLM 비교표 표시 순서 (llm-comparison 테이블)
window.AI_MODELS_TABLE_ORDER = [
  'claude52fable', 'claude55opus', 'claude55sonnet', 'claude55haiku',
  'gpt62astra', 'gpt62sol', 'gpt61terra', 'gpt6luna',
  'gemini4carbon', 'gemini4neon', 'gemini4hydrogen', 'gemini35flashlite'
];

// API 토큰 계산기 드롭다운 순서
window.AI_MODELS_SELECT_ORDER = [
  'gpt62sol', 'gpt62astra', 'gpt61terra', 'gpt6luna',
  'claude55sonnet', 'claude55opus', 'claude55haiku', 'claude52fable',
  'gemini4hydrogen', 'gemini4neon', 'gemini4carbon', 'gemini35flashlite',
  'gpt54', 'gpt54mini', 'claude4sonnet'
];

// 기본 선택 모델 (API 토큰 계산기)
window.AI_MODELS_DEFAULT = 'claude55sonnet';

// 데이터 확인 기준일
window.AI_MODELS_UPDATED = '2026-12-04';
