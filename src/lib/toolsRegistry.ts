import type { BlogPost, PostLang } from './posts';
import { getCleanSlug } from './posts';

export type ToolId =
  | 'leverage-etf'
  | 'compound-snowball'
  | 'loan-stress'
  | 'ev-tco'
  | 'micromort'
  | 'calerie-diet';

export type ToolCategory = 'finance' | 'science' | 'health' | 'tech';

export const TOOL_CATEGORY_LABELS: Record<ToolCategory, { ko: string; en: string }> = {
  finance: { ko: '금융·투자', en: 'Finance' },
  science: { ko: '과학·위험', en: 'Science & Risk' },
  health: { ko: '건강·라이프', en: 'Health' },
  tech: { ko: '기술·유틸', en: 'Tech & Utility' },
};

export interface ToolDefinition {
  id: ToolId;
  category: ToolCategory;
  icon: string;
  badgeKo: string;
  badgeEn: string;
  titleKo: string;
  titleEn: string;
  shortTitleKo: string;
  shortTitleEn: string;
  descriptionKo: string;
  descriptionEn: string;
  ctaKo: string;
  ctaEn: string;
  companionSlugs: string[];
  /** 포스트 태그/제목/설명과 자동 매칭할 강한 연관 키워드 */
  matchKeywords: string[];
}

export const TOOLS_REGISTRY: ToolDefinition[] = [
  {
    id: 'leverage-etf',
    category: 'finance',
    icon: '📉',
    badgeKo: '금융 시뮬레이터 · ETF',
    badgeEn: 'Finance Simulator · ETF',
    titleKo: "레버리지 ETF '음의 복리(변동성 끌림)' 시뮬레이터",
    titleEn: 'Leveraged ETF Volatility Drag Simulator',
    shortTitleKo: '레버리지 ETF 시뮬레이터',
    shortTitleEn: 'Leveraged ETF Drag',
    descriptionKo:
      '기초 주가가 횡보·급등락할 때 1배 vs 2배 vs 3배 일일 레버리지 상품의 원금이 왜 갈리는지 숫자와 그래프로 직접 실험해 보세요.',
    descriptionEn:
      'Test how daily 1x, 2x, and 3x leveraged ETFs diverge during choppy swings, crashes, and rallies—and see compounding decay in real time.',
    ctaKo: '레버리지 ETF 직접 시뮬레이션 →',
    ctaEn: 'Run Leveraged ETF Simulation →',
    companionSlugs: [
      'bloomberg-korea-stock-market-volatility-leveraged-etf-analysis-2026',
    ],
    matchKeywords: [
      '레버리지etf', '레버리지', '음의복리', '변동성끌림', '인버스', '단일종목레버리지',
      '코스피', 'leveragedetf', 'leveraged', 'volatilitydrag', 'kospi',
    ],
  },
  {
    id: 'compound-snowball',
    category: 'finance',
    icon: '❄️',
    badgeKo: '투자 계산기 · 복리',
    badgeEn: 'Investing Calculator · Compound',
    titleKo: "워런 버핏식 '스노우볼' 복리·실질수익률 계산기",
    titleEn: "Warren Buffett 'Snowball' Compound & Real-Return Calculator",
    shortTitleKo: '스노우볼 복리 계산기',
    shortTitleEn: 'Snowball Compound',
    descriptionKo:
      '초기 투자금·월 적립금·연 수익률에 물가상승률(인플레이션)까지 반영해 10~30년 뒤 명목 자산과 실질 구매력을 한눈에 계산합니다.',
    descriptionEn:
      'Project long-term compounding across 10–30 years—comparing nominal wealth against inflation-adjusted real purchasing power.',
    ctaKo: '내 복리 스노우볼 계산해 보기 →',
    ctaEn: 'Calculate Your Compound Snowball →',
    companionSlugs: [
      'warren-buffett-passes-away-at-96-legacy-berkshire-hathaway-2026',
      'december-2026-fomc-rate-hike-25bp-vs-50bp-dot-plot-analysis',
      'jpmorgan-korea-long-term-growth-krw-1000-ltcma-2027',
    ],
    matchKeywords: [
      '워런버핏', '워렌버핏', '버크셔해서웨이', '가치투자', '복리', 'fomc', '기준금리',
      '인플레이션', '미국증시', '적립식', '연금', '배당', 'warrenbuffett', 'berkshire',
      'valueinvesting', 'inflation', 'interestrates', 'compound',
    ],
  },
  {
    id: 'loan-stress',
    category: 'finance',
    icon: '🏦',
    badgeKo: '대출·금리 시뮬레이터',
    badgeEn: 'Debt & Rate Simulator',
    titleKo: '대출 금리 스트레스 테스트 & 상환 방식 비교 계산기',
    titleEn: 'Loan Rate-Hike Stress Test & Repayment Comparison Calculator',
    shortTitleKo: '대출 금리 스트레스 계산기',
    shortTitleEn: 'Loan Rate Stress Test',
    descriptionKo:
      '변동금리가 +0.25%p~+1.50%p 오를 때 내 월 상환액과 총 이자가 얼마나 불어나는지, 원리금균등·원금균등·만기일시 상환 차이를 한눈에 비교합니다.',
    descriptionEn:
      'Stress-test how a +0.25% to +1.50% rate hike impacts your monthly loan payment—and compare total interest across equal-payment, equal-principal, and interest-only plans.',
    ctaKo: '내 대출 금리 인상 부담 계산 →',
    ctaEn: 'Stress-Test Your Loan Rate →',
    companionSlugs: [
      'korea-variable-rate-loan-interest-burden-repayment-guide-2026',
    ],
    matchKeywords: [
      '변동금리', '대출', '자영업자대출', '주택담보대출', '주담대', '보금자리론', '이자부담',
      '원리금균등', '원금균등', '상환방식', '금리인상', 'variable-rate', 'mortgage', 'loan',
      'repayment', 'debt', 'interestburden',
    ],
  },
  {
    id: 'ev-tco',
    category: 'finance',
    icon: '⚡',
    badgeKo: '모빌리티·유지비 계산기',
    badgeEn: 'Mobility & TCO Calculator',
    titleKo: '전기차 vs 하이브리드 총유지비(TCO) & 손익분기점 계산기',
    titleEn: 'EV vs. Hybrid Total Cost of Ownership (TCO) & Break-Even Calculator',
    shortTitleKo: '전기차 vs 하이브리드 유지비 계산기',
    shortTitleEn: 'EV vs. Hybrid TCO',
    descriptionKo:
      '차량 구매가(보조금 반영), 연간 주행거리, 전기 충전 단가와 유가를 입력해 몇 년 타야 전기차가 하이브리드·내연기관보다 유리해지는지 손익분기점을 계산합니다.',
    descriptionEn:
      'Compare upfront vehicle prices, electricity vs. gas prices, and annual mileage to see how many years it takes an EV to break even against a hybrid or gas car.',
    ctaKo: '전기차 vs 하이브리드 손익분기 계산 →',
    ctaEn: 'Calculate EV Break-Even Year →',
    companionSlugs: [
      'hyundai-ulsan-gv90-ev-factory-tco-comparison-2026',
      'hyundai-motional-ioniq5-uber-driverless-robotaxi-las-vegas-2026',
    ],
    matchKeywords: [
      '전기차', 'gv90', '아이오닉5', '하이브리드', '전기차유지비', '충전요금', '전동화',
      '현대차', '미래차', 'ev', 'electricvehicle', 'hybrid', 'tco', 'ioniq5', 'charging',
    ],
  },
  {
    id: 'micromort',
    category: 'science',
    icon: '🎲',
    badgeKo: '위험과학 도구 · 확률',
    badgeEn: 'Risk Science Tool · Odds',
    titleKo: "내 일상 위험도 '마이크로모트(Micromort)' 계산기",
    titleEn: 'Everyday Risk (Micromort) Calculator',
    shortTitleKo: '마이크로모트 위험 계산기',
    shortTitleEn: 'Micromort Risk',
    descriptionKo:
      '이번 달 운전 거리, 비행기 탑승, 마라톤, 스쿠버·스카이다이빙 활동을 조합해 100만분의 1 단위(Micromort)로 내 일상 위험도를 비교해 보세요.',
    descriptionEn:
      'Combine driving miles, commercial flights, marathons, and adventure sports to measure your monthly odds in one-in-a-million micromorts.',
    ctaKo: '내 일상 위험도 계산해 보기 →',
    ctaEn: 'Measure Your Micromort Score →',
    companionSlugs: [
      'micromort-everyday-risk-science-flying-skydiving-marathon',
    ],
    matchKeywords: [
      '마이크로모트', '위험과학', '확률통계', '스카이다이빙', '마라톤', '사망위험',
      'micromort', 'riskscience', 'skydiving', 'decisionanalysis',
    ],
  },
  {
    id: 'calerie-diet',
    category: 'health',
    icon: '🥗',
    badgeKo: '건강·저속노화 계산기',
    badgeEn: 'Health & Longevity Tool',
    titleKo: "예일대 CALERIE 기반 '완만한 소식(12%)' 칼로리 계산기",
    titleEn: 'CALERIE 12% Moderate Calorie Restriction Calculator',
    shortTitleKo: '완만한 소식(12%) 계산기',
    shortTitleEn: '12% Calorie Tool',
    descriptionKo:
      '기초대사량(BMR)과 하루 유지 칼로리(TDEE)를 바탕으로, 예일대 의대 임상에서 염증 단백질 C3를 낮춘 11~14% 완만한 소식 목표량을 계산합니다.',
    descriptionEn:
      'Estimate your daily maintenance calories (TDEE) and your gentle 11%–14% CALERIE clinical target linked to lower age-related C3 inflammation.',
    ctaKo: '내 12% 소식 목표 칼로리 계산 →',
    ctaEn: 'Find Your 12% Calorie Target →',
    companionSlugs: [
      'yale-calorie-restriction-c3-protein-anti-aging-shortcut-2026',
      'mitochondria-magnesium-fat-burning-drug-obesity-study-2026',
    ],
    matchKeywords: [
      '항노화', '저속노화', '소식', '칼로리', 'c3단백질', '비만치료제', '미토콘드리아',
      '지방간', '다이어트', '단식', 'antiaging', 'calorierestriction', 'longevity',
      'mitochondria', 'obesity', 'metabolism',
    ],
  },
];

const norm = (text: string) =>
  (text || '').toLowerCase().replace(/[\s·\-_,.'"/!?#()]+/g, '');

export function getToolPath(toolId: ToolId, lang: PostLang = 'ko'): string {
  return lang === 'en' ? `/en/tools/#${toolId}` : `/tools/#${toolId}`;
}

/**
 * 포스트와 연결고리가 강한 도구를 자동 선별합니다.
 * 1) 프론트매터 recommendedTool 지정 시 최우선
 * 2) companionSlugs 직접 일치 시 우선
 * 3) 태그·제목·설명에서 강한 키워드 매칭 시 자동 연결 (무관한 글에는 노출하지 않음)
 */
export function getMatchingToolsForPost(post: BlogPost, max = 1): ToolDefinition[] {
  const cleanSlug = getCleanSlug(post);
  const explicit = post.data.recommendedTool?.trim();
  if (explicit) {
    const found = TOOLS_REGISTRY.find((t) => t.id === explicit);
    if (found) return [found];
  }

  const direct = TOOLS_REGISTRY.filter((t) => t.companionSlugs.includes(cleanSlug));
  if (direct.length > 0) {
    return direct.slice(0, max);
  }

  const normTags = new Set(post.data.tags.map((tag) => norm(tag)));
  const hay = norm(`${post.data.title} ${post.data.description} ${post.data.tags.join(' ')}`);

  const scored = TOOLS_REGISTRY.map((tool) => {
    let score = 0;
    for (const kw of tool.matchKeywords) {
      const nkw = norm(kw);
      if (!nkw) continue;
      if (normTags.has(nkw)) {
        score += 3;
      } else if (hay.includes(nkw)) {
        score += 1;
      }
    }
    return { tool, score };
  })
    .filter((entry) => entry.score >= 3)
    .sort((a, b) => b.score - a.score);

  return scored.slice(0, max).map((entry) => entry.tool);
}

/**
 * 도구함 각 도구 아래에 표시할 관련 심층 분석 글을 찾아 반환합니다.
 */
export function getCompanionPostsForTool(
  tool: ToolDefinition,
  publishedPosts: BlogPost[]
): BlogPost[] {
  const bySlug = new Map<string, BlogPost>();
  for (const p of publishedPosts) {
    bySlug.set(getCleanSlug(p), p);
  }
  const picked: BlogPost[] = [];
  for (const slug of tool.companionSlugs) {
    const found = bySlug.get(slug);
    if (found) picked.push(found);
  }
  if (picked.length < 2) {
    for (const post of publishedPosts) {
      if (picked.length >= 2) break;
      if (picked.some((p) => p.id === post.id)) continue;
      if (getMatchingToolsForPost(post, 1).some((t) => t.id === tool.id)) {
        picked.push(post);
      }
    }
  }
  return picked;
}
