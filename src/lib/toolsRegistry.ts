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
  appCategory: 'FinanceApplication' | 'HealthApplication' | 'UtilitiesApplication';
  icon: string;
  badgeKo: string;
  badgeEn: string;
  titleKo: string;
  titleEn: string;
  seoTitleKo: string;
  seoTitleEn: string;
  shortTitleKo: string;
  shortTitleEn: string;
  descriptionKo: string;
  descriptionEn: string;
  guidePointsKo: string[];
  guidePointsEn: string[];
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
    appCategory: 'FinanceApplication',
    icon: '📉',
    badgeKo: '금융 시뮬레이터 · ETF',
    badgeEn: 'Finance Simulator · ETF',
    titleKo: "레버리지 ETF '음의 복리(변동성 끌림)' 시뮬레이터",
    titleEn: 'Leveraged ETF Volatility Drag Simulator',
    seoTitleKo: '레버리지 ETF 음의 복리(변동성 끌림) 계산기 · 1배 vs 2배 vs 3배 시뮬레이터',
    seoTitleEn: 'Leveraged ETF Volatility Drag Calculator (1x vs 2x vs 3x Decay Simulator)',
    shortTitleKo: '레버리지 ETF 시뮬레이터',
    shortTitleEn: 'Leveraged ETF Drag',
    descriptionKo:
      '기초 주가가 횡보·급등락할 때 1배 vs 2배 vs 3배 일일 레버리지 상품의 원금이 왜 갈리는지 숫자와 그래프로 직접 실험해 보세요.',
    descriptionEn:
      'Test how daily 1x, 2x, and 3x leveraged ETFs diverge during choppy swings, crashes, and rallies—and see compounding decay in real time.',
    guidePointsKo: [
      '일일 2배·3배 레버리지 ETF는 매일 종가 기준으로 배수를 재조정(리밸런싱)하기 때문에, 기초 지수가 제자리에 머물러도 등락 폭이 크면 원금이 서서히 줄어드는 변동성 끌림(음의 복리)이 발생합니다.',
      '예를 들어 지수가 하루 -10% 하락 후 다음 날 +11.11% 반등해 원점을 회복해도, 3배 레버리지 상품은 -30% 후 +33.33%가 적용돼 원금의 93.3% 수준에 머뭅니다.',
      '반면 한 방향으로 꾸준히 상승하는 추세장에서는 양의 복리 효과가 작동해 단순 배수 이상의 수익을 낼 수도 있으므로, 시나리오 프리셋으로 횡보장·급락장·추세장을 비교해 볼 수 있습니다.',
    ],
    guidePointsEn: [
      'Daily 2x and 3x leveraged ETFs reset exposure at the end of every trading session, meaning large back-and-forth swings create compounding volatility drag even when the underlying index finishes flat.',
      'For example, if an index drops 10% and rebounds 11.11% to break even, a 3x daily ETF falls 30% and rises 33.33%—ending at just 93.3% of starting capital.',
      'Conversely, steady low-volatility uptrends can generate positive compounding above the headline multiple. Use the presets above to compare choppy, crash-rebound, and trending regimes.',
    ],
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
    appCategory: 'FinanceApplication',
    icon: '❄️',
    badgeKo: '투자 계산기 · 복리',
    badgeEn: 'Investing Calculator · Compound',
    titleKo: "워런 버핏식 '스노우볼' 복리·실질수익률 계산기",
    titleEn: "Warren Buffett 'Snowball' Compound & Real-Return Calculator",
    seoTitleKo: '복리·인플레이션 실질수익률 계산기 · 장기 적립식 스노우볼 시뮬레이터',
    seoTitleEn: 'Compound Interest & Inflation-Adjusted Real Return Calculator (10–30 Years)',
    shortTitleKo: '스노우볼 복리 계산기',
    shortTitleEn: 'Snowball Compound',
    descriptionKo:
      '초기 투자금·월 적립금·연 수익률에 물가상승률(인플레이션)까지 반영해 10~30년 뒤 명목 자산과 실질 구매력을 한눈에 계산합니다.',
    descriptionEn:
      'Project long-term compounding across 10–30 years—comparing nominal wealth against inflation-adjusted real purchasing power.',
    guidePointsKo: [
      '명목 수익률만 보고 20~30년 뒤 자산을 계산하면 화폐 가치 하락(인플레이션)에 따른 체감 구매력 감소를 과소평가하기 쉽습니다.',
      '이 계산기는 매월 적립 복리 공식과 피셔 방정식 기반 실질 구매력 환산을 동시에 적용해, 최종 명목 금액과 오늘 화폐 가치 기준 실질 금액을 나란히 보여 줍니다.',
      '세금·운용 보수·수익률 변동성에 따라 실제 결과는 달라질 수 있으므로, 보수적(연 4~5%)·중립적(연 7%) 시나리오를 번갈아 점검하는 것이 유용합니다.',
    ],
    guidePointsEn: [
      'Looking solely at nominal balances over 20–30 years hides how steady inflation quietly erodes future purchasing power.',
      'This calculator computes monthly compounded contributions alongside inflation-adjusted real purchasing power expressed in today’s dollars.',
      'Because taxes, fund fees, and sequence-of-returns volatility affect real outcomes, test conservative (4%–5%) and moderate (7%) return assumptions side by side.',
    ],
    ctaKo: '내 복리 스노우볼 계산해 보기 →',
    ctaEn: 'Calculate Your Compound Snowball →',
    companionSlugs: [
      'bank-of-korea-physical-gold-purchase-350kg-13-years-explained-2026',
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
    appCategory: 'FinanceApplication',
    icon: '🏦',
    badgeKo: '대출·금리 시뮬레이터',
    badgeEn: 'Debt & Rate Simulator',
    titleKo: '대출 금리 스트레스 테스트 & 상환 방식 비교 계산기',
    titleEn: 'Loan Rate-Hike Stress Test & Repayment Comparison Calculator',
    seoTitleKo: '대출 금리 인상 스트레스 테스트 계산기 · 원리금균등 vs 원금균등 총이자 비교',
    seoTitleEn: 'Mortgage & Loan Rate-Hike Stress Test Calculator (+0.25% to +1.50% Impact)',
    shortTitleKo: '대출 금리 스트레스 계산기',
    shortTitleEn: 'Loan Rate Stress Test',
    descriptionKo:
      '변동금리가 +0.25%p~+1.50%p 오를 때 내 월 상환액과 총 이자가 얼마나 불어나는지, 원리금균등·원금균등·만기일시 상환 차이를 한눈에 비교합니다.',
    descriptionEn:
      'Stress-test how a +0.25% to +1.50% rate hike impacts your monthly loan payment—and compare total interest across equal-payment, equal-principal, and interest-only plans.',
    guidePointsKo: [
      '변동금리 또는 5년 주기형 주택담보대출은 금리가 1%p만 올라도 만기가 길수록 월 상환액과 누적 총 이자가 크게 늘어납니다.',
      '원금균등 상환은 초반 월 납입액이 다소 높지만 시간이 갈수록 이자가 빠르게 줄어 총 이자 부담이 가장 적으며, 원리금균등 상환은 매달 일정한 현금흐름 관리에 유리합니다.',
      '대출 실행 전이나 금리 재산정 시점을 앞두고 +0.5%p~+1.5%p 스트레스 시나리오에서 가계 현금흐름 여력을 미리 점검해 보세요.',
    ],
    guidePointsEn: [
      'For adjustable-rate mortgages (ARMs) and resetting business loans, even a +1.0% interest rate hike can dramatically raise both monthly cash outflows and lifetime interest costs.',
      'Equal-principal repayment starts with higher monthly payments but minimizes total lifetime interest, whereas equal-payment (standard amortization) keeps monthly budgets predictable.',
      'Run +0.50% to +1.50% rate-shock tests before borrowing or refinancing to confirm your household budget can absorb higher-for-longer rates.',
    ],
    ctaKo: '내 대출 금리 인상 부담 계산 →',
    ctaEn: 'Stress-Test Your Loan Rate →',
    companionSlugs: [
      'bank-of-japan-rate-hike-1-5-percent-31-year-high-2026',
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
    appCategory: 'FinanceApplication',
    icon: '⚡',
    badgeKo: '모빌리티·유지비 계산기',
    badgeEn: 'Mobility & TCO Calculator',
    titleKo: '전기차 vs 하이브리드 총유지비(TCO) & 손익분기점 계산기',
    titleEn: 'EV vs. Hybrid Total Cost of Ownership (TCO) & Break-Even Calculator',
    seoTitleKo: '전기차 vs 하이브리드 총유지비(TCO) 계산기 · 충전비·유류비 손익분기점 비교',
    seoTitleEn: 'EV vs. Hybrid Total Cost of Ownership (TCO) & Break-Even Year Calculator',
    shortTitleKo: '전기차 vs 하이브리드 유지비 계산기',
    shortTitleEn: 'EV vs. Hybrid TCO',
    descriptionKo:
      '차량 구매가(보조금 반영), 연간 주행거리, 전기 충전 단가와 유가를 입력해 몇 년 타야 전기차가 하이브리드·내연기관보다 유리해지는지 손익분기점을 계산합니다.',
    descriptionEn:
      'Compare upfront vehicle prices, electricity vs. gas prices, and annual mileage to see how many years it takes an EV to break even against a hybrid or gas car.',
    guidePointsKo: [
      '전기차의 경제성은 차량 출고가보다 연간 주행거리와 충전 환경(집밥 완속 충전 vs 외부 급속 충전 단가)에 훨씬 크게 좌우됩니다.',
      '주행거리가 길고 완속 충전 비중이 높을수록 연료비·오일 교환·정비비 절감액이 빠르게 누적되어 초기 차량 가격 차이를 앞당겨 회수합니다.',
      '반면 연간 주행거리가 짧고 급속 충전 의존도가 높다면 하이브리드 차량이 5년 총소유비용(TCO)에서 더 유리할 수 있으므로, 본인 조건을 직접 입력해 비교해 보세요.',
    ],
    guidePointsEn: [
      'Electric vehicle economics depend heavily on annual mileage and charging mix—home Level 2 electricity rates versus higher public DC fast-charging tariffs.',
      'Drivers logging higher annual miles with home charging typically recoup upfront purchase premiums faster through lower per-mile energy costs and reduced routine maintenance.',
      'Lower-mileage drivers relying primarily on public fast chargers may find a modern hybrid cheaper over a 5-year holding window; adjust the sliders to match your commute.',
    ],
    ctaKo: '전기차 vs 하이브리드 손익분기 계산 →',
    ctaEn: 'Calculate EV Break-Even Year →',
    companionSlugs: [
      'solid-power-800b-won-korea-solid-state-battery-hub-robots-ev-2026',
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
    appCategory: 'UtilitiesApplication',
    icon: '🎲',
    badgeKo: '위험과학 도구 · 확률',
    badgeEn: 'Risk Science Tool · Odds',
    titleKo: "내 일상 위험도 '마이크로모트(Micromort)' 계산기",
    titleEn: 'Everyday Risk (Micromort) Calculator',
    seoTitleKo: '마이크로모트(Micromort) 일상 위험도 계산기 · 운전·비행기·마라톤 확률 비교',
    seoTitleEn: 'Micromort Calculator · Compare Everyday Risk of Driving, Flying & Sports',
    shortTitleKo: '마이크로모트 위험 계산기',
    shortTitleEn: 'Micromort Risk',
    descriptionKo:
      '이번 달 운전 거리, 비행기 탑승, 마라톤, 스쿠버·스카이다이빙 활동을 조합해 100만분의 1 단위(Micromort)로 내 일상 위험도를 비교해 보세요.',
    descriptionEn:
      'Combine driving miles, commercial flights, marathons, and adventure sports to measure your monthly odds in one-in-a-million micromorts.',
    guidePointsKo: [
      '마이크로모트(Micromort)는 스탠퍼드대 로널드 하워드 교수가 제안한 위험 측정 단위로, 1마이크로모트는 급성 사망 확률 100만분의 1(0.0001%)을 의미합니다.',
      '인간의 직관은 드물지만 극적인 사건(비행기 사고 등)의 위험을 과대평가하고, 매일 반복하는 익숙한 활동(장거리 운전 등)의 누적 위험은 과소평가하는 경향이 있습니다.',
      '공개 역학·교통 안전 통계를 바탕으로 일상 활동들의 상대적 위험도를 같은 눈금 위에서 직관적으로 비교해 볼 수 있습니다.',
    ],
    guidePointsEn: [
      'Introduced by Stanford decision scientist Ronald Howard, one micromort represents a one-in-a-million (0.0001%) chance of acute death.',
      'Human intuition routinely overestimates rare, dramatic events such as commercial aviation while underestimating familiar, repetitive risks like everyday highway driving.',
      'This educational calculator places common travel and recreational activities on a single probabilistic scale using published actuarial and safety statistics.',
    ],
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
    appCategory: 'HealthApplication',
    icon: '🥗',
    badgeKo: '건강·저속노화 계산기',
    badgeEn: 'Health & Longevity Tool',
    titleKo: "예일대 CALERIE 기반 '완만한 소식(12%)' 칼로리 계산기",
    titleEn: 'CALERIE 12% Moderate Calorie Restriction Calculator',
    seoTitleKo: 'CALERIE 12% 완만한 소식 칼로리 계산기 · 기초대사량(BMR)·TDEE 기반 저속노화 목표',
    seoTitleEn: 'CALERIE 12% Moderate Calorie Restriction & TDEE Calculator (Longevity Tool)',
    shortTitleKo: '완만한 소식(12%) 계산기',
    shortTitleEn: '12% Calorie Tool',
    descriptionKo:
      '기초대사량(BMR)과 하루 유지 칼로리(TDEE)를 바탕으로, 예일대 의대 임상에서 염증 단백질 C3를 낮춘 11~14% 완만한 소식 목표량을 계산합니다.',
    descriptionEn:
      'Estimate your daily maintenance calories (TDEE) and your gentle 11%–14% CALERIE clinical target linked to lower age-related C3 inflammation.',
    guidePointsKo: [
      '미국 국립보건원(NIH)이 지원한 CALERIE 2년 인체 임상시험은 극단적 단식이 아닌 약 12%(11~14%) 수준의 완만한 칼로리 제한이 대사·염증 지표 개선과 연관됨을 보였습니다.',
      '이 계산기는 Mifflin-St Jeor 방정식으로 기초대사량(BMR)과 활동 대사량(TDEE)을 추정한 뒤, 영양 결핍을 피하면서 지속 가능한 12% 절감 목표 열량을 산출합니다.',
      '성장기 청소년·임산부·저체중·기저 질환자는 임의의 칼로리 제한을 피해야 하며, 개인별 식단 계획은 전문 의료진·영양사와 상의하시기 바랍니다.',
    ],
    guidePointsEn: [
      'In the NIH-backed 2-year CALERIE human clinical trial, modest ~12% (11%–14%) calorie restriction—rather than extreme crash dieting—was linked to measurable metabolic and inflammatory marker improvements.',
      'This tool estimates your Basal Metabolic Rate (BMR) via the Mifflin-St Jeor equation, adjusts for daily activity (TDEE), and calculates a sustainable 12% gentle reduction target.',
      'Calorie restriction is not appropriate for minors, pregnant individuals, underweight adults, or people with medical conditions; consult a clinician for personalized nutrition advice.',
    ],
    ctaKo: '내 12% 소식 목표 칼로리 계산 →',
    ctaEn: 'Find Your 12% Calorie Target →',
    companionSlugs: [
      'creatine-without-exercise-middle-aged-muscle-strength-jissn-study-2026',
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

export function getToolById(toolId: string): ToolDefinition | undefined {
  return TOOLS_REGISTRY.find((t) => t.id === toolId);
}

export function getToolPath(toolId: ToolId, lang: PostLang = 'ko'): string {
  return lang === 'en' ? `/en/tools/${toolId}/` : `/tools/${toolId}/`;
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
