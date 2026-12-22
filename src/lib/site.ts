export const SITE_TITLE = '지구의 서재';
export const SITE_ENG_TITLE = 'EARTH ARCHIVE';
export const SITE_SUBTITLE =
  '세상의 흥미로운 이야기, 문화, 과학, 트렌드를 배경지식과 함께 차분히 풀어내는 온라인 매거진';
export const SITE_DESCRIPTION =
  '전 세계에서 화제가 되는 문화, 역사, 과학, 트렌드와 사람들의 이야기를 배경지식과 함께 깊이 있게 정리해 드리는 큐레이션 매거진 지구의 서재입니다.';
export const SITE_LANG = 'ko-KR';

export const EN_SITE_TITLE = 'Earth Archive';
export const EN_SITE_SUBTITLE =
  'Curated deep dives into global science, technology, culture, and everyday economics.';
export const EN_SITE_DESCRIPTION =
  'Earth Archive brings fact-checked, deeply researched stories on science, technology, culture, and global trends.';

export const CONTACT_EMAIL = import.meta.env.PUBLIC_CONTACT_EMAIL || 'dudqls103@nate.com';
export const TWITTER_HANDLE = '@dudqls103';
export const TWITTER_URL = 'https://x.com/dudqls103';

// Google AdSense / Search Console / Naver / Analytics
export const ADSENSE_CLIENT_ID = import.meta.env.PUBLIC_ADSENSE_CLIENT || '';
export const GOOGLE_SITE_VERIFICATION = import.meta.env.PUBLIC_GOOGLE_VERIFICATION || '';
export const NAVER_SITE_VERIFICATION =
  import.meta.env.PUBLIC_NAVER_VERIFICATION || '7e6849151f4b4ff81c683563a172bbc4d3611591';
export const GA_MEASUREMENT_ID = import.meta.env.PUBLIC_GA_ID || 'G-QMDVFSBY3G';
export const GTM_ID = import.meta.env.PUBLIC_GTM_ID || 'GTM-PJQGJ94F';

// 제휴 마케팅 연동 (애드센스 재심사 기간 동안 쿠팡 배너 및 본문 제휴 카드 기본 비활성화; 승인 후 env 플래그로 재활성화)
export const AMAZON_ASSOCIATES_TAG = import.meta.env.PUBLIC_AMAZON_TAG || '';
export const AFFILIATE_CARDS_ENABLED = import.meta.env.PUBLIC_AFFILIATE_ENABLED === 'true';
export const COUPANG_BANNER_ENABLED = import.meta.env.PUBLIC_COUPANG_ENABLED === 'true';
export const COUPANG_PARTNERS_ID = import.meta.env.PUBLIC_COUPANG_ID || 'AF6165212';
export const COUPANG_BANNER_ID = import.meta.env.PUBLIC_COUPANG_BANNER_ID || '1061334';

export const CATEGORIES = [
  '세계·문화',
  '이슈·트렌드',
  '과학·테크',
  '사람·사연',
  '지식·상식',
] as const;

export const EN_CATEGORIES = [
  'Science & Tech',
  'World & Culture',
  'Trends & Economy',
  'Human Stories',
  'Knowledge',
] as const;

export const CATEGORY_DESCRIPTIONS: Record<string, string> = {
  '세계·문화': '나라마다 다른 생활 방식, 음식 문화, 의외의 역사적 비화',
  '이슈·트렌드': '해외에서 주목받는 사회 현상과 흥미로운 최신 흐름',
  '과학·테크': '일상 속 과학 원리, 자연의 신비, 기술 발전 이야기',
  '사람·사연': '전 세계 사람들의 유쾌하거나 따뜻한 경험담과 에피소드',
  '지식·상식': '알아두면 대화가 즐거워지는 실용적인 잡학과 배경지식',
};

export const EN_CATEGORY_DESCRIPTIONS: Record<string, string> = {
  'Science & Tech':
    'Peer-reviewed breakthroughs in AI infrastructure, semiconductors, batteries, biotechnology, and space science.',
  'Trends & Economy':
    'Macroeconomics, central-bank policy, global markets, and data-backed personal finance explainers.',
  'World & Culture':
    'Cross-border tech regulation, global society shifts, history, and cultural trends.',
  'Human Stories':
    'Compelling profiles and real-world human journeys from around the globe.',
  Knowledge:
    'Evidence-based explainers on health, nutrition, everyday science, and decision-making.',
};
