export const SITE_TITLE = '지구촌 인사이트 노트';
export const SITE_SUBTITLE = '세계의 흥미로운 이야기, 문화, 과학, 트렌드를 깊이 있게 풀어내는 큐레이션 매거진';
export const SITE_DESCRIPTION =
  '전 세계의 화제가 되는 이슈와 흥미로운 역사·문화·과학·생활 이야기를 배경지식과 함께 알기 쉽게 정리해 드립니다.';
export const SITE_LANG = 'ko-KR';
export const CONTACT_EMAIL = import.meta.env.PUBLIC_CONTACT_EMAIL || 'contact@example.com';

// Google AdSense 승인 후 GitHub Repository Variables에 PUBLIC_ADSENSE_CLIENT (예: ca-pub-1234567890123456) 등록
export const ADSENSE_CLIENT_ID = import.meta.env.PUBLIC_ADSENSE_CLIENT || '';
export const GOOGLE_SITE_VERIFICATION = import.meta.env.PUBLIC_GOOGLE_VERIFICATION || '';

export const CATEGORIES = [
  '글로벌 이슈',
  '역사·문화',
  '과학·기술',
  '흥미로운 사연',
  '생활·상식',
] as const;
