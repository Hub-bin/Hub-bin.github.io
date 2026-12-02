export interface SemanticGroup {
  id: string;
  labelKo: string;
  labelEn: string;
  categoriesKo: string[];
  categoriesEn: string[];
  terms: string[];
}

/**
 * 독자가 정확한 제목·카테고리 단어가 아닌 일상적 유사어(예: "주식", "다이어트", "영화", "공부")를
 * 입력해도 연관 글과 해당 카테고리를 자동으로 찾아 연결해 주는 경량 시맨틱 사전입니다.
 */
export const SEMANTIC_GROUPS: SemanticGroup[] = [
  {
    id: 'finance',
    labelKo: '금융·증시·경제',
    labelEn: 'Finance & Markets',
    categoriesKo: ['이슈·트렌드', '사람·사연'],
    categoriesEn: ['Trends & Economy', 'Human Stories'],
    terms: [
      '주식', '증시', '투자', '재테크', '금융', '경제', '거시경제', '월가', '월스트리트',
      '나스닥', '코스피', '국장', '미장', '서학개미', '동학개미', '금리', '기준금리', '연준',
      'fomc', '빅스텝', '점도표', '인플레이션', '물가', 'etf', '레버리지', '배당', '가치투자',
      '버핏', '워런버핏', '워렌버핏', '버크셔', '그레그아벨', '찰리멍거', '자영업', '치킨집',
      '배달앱', '수수료', '외식물가', '블룸버그', '채권', '달러', '환율', '공시', 'dart', '다트',
      '자사주', '유상증자', '수주', '실적', '밸류업', '상법', '방산', '원전', 'smr', '조선', '배터리', '정책', '규제', '관세',
      '대출', '변동금리', '고정금리', '주담대', '보금자리론', '이자', '원리금균등', '원금균등', '한국은행',
      'stock', 'stocks', 'invest', 'investing', 'finance', 'financial', 'economy', 'macro',
      'market', 'fed', 'rate', 'rates', 'inflation', 'buffett', 'berkshire', 'kospi', 'wall street',
      'disclosure', 'defense', 'nuclear', 'semiconductor', 'policy', 'tariff', 'loan', 'mortgage', 'debt',
    ],
  },
  {
    id: 'ai_tech',
    labelKo: 'AI·로봇·테크',
    labelEn: 'AI & Future Tech',
    categoriesKo: ['과학·테크', '이슈·트렌드'],
    categoriesEn: ['Science & Tech', 'Trends & Economy'],
    terms: [
      'ai', '에이아이', '인공지능', '챗gpt', 'chatgpt', '생성형', '딥러닝', '머신러닝', '딥마인드',
      '로봇', '휴머노이드', '테슬라', '옵티머스', '피지컬ai', '반도체', '칩', 'gpu', '컴퓨터',
      '뇌세포', '뉴런', '바이오컴퓨팅', '뉴로모픽', '기술', '테크', 'it', '기상청', '날씨',
      '일기예보', '태풍', '수출통제', '공급망', '액추에이터', '양자컴퓨터', '양자암호', '양자내성암호',
      'pqc', '보안', '암호화', 'nsa', 'hbm', '낸드', 'essd', 'ssd', '삼성전자', 'sk하이닉스', '메모리',
      'artificial intelligence', 'robot', 'robotics', 'humanoid', 'tesla', 'optimus', 'tech',
      'technology', 'chip', 'computer', 'biocomputing', 'neuron', 'brain', 'weather', 'deepmind',
      'quantum', 'cryptography', 'pqc', 'cybersecurity', 'nsa', 'hbm', 'nand', 'essd', 'samsung', 'hynix',
    ],
  },
  {
    id: 'health_longevity',
    labelKo: '건강·다이어트·항노화',
    labelEn: 'Health & Longevity',
    categoriesKo: ['과학·테크', '지식·상식'],
    categoriesEn: ['Science & Tech', 'Knowledge'],
    terms: [
      '다이어트', '살', '살빼기', '체중', '감량', '비만', '비만약', '비만치료제', '지방', '지방간',
      '위고비', '오젬픽', '마운자로', 'glp1', 'glp-1', '식단', '소식', '단식', '간헐적단식',
      '항노화', '저속노화', '노화', '장수', '수명', '건강', '의학', '신약', '약', '알약',
      '미토콘드리아', '대사', '염증', '면역', 'c3', '예일대', '병원', '치료',
      'diet', 'weight', 'fat', 'obesity', 'ozempic', 'wegovy', 'aging', 'anti-aging', 'longevity',
      'health', 'medical', 'medicine', 'drug', 'calorie', 'mitochondria', 'metabolism', 'yale',
    ],
  },
  {
    id: 'science_materials',
    labelKo: '과학·신소재·기후',
    labelEn: 'Science & Materials',
    categoriesKo: ['과학·테크', '지식·상식'],
    categoriesEn: ['Science & Tech', 'Knowledge'],
    terms: [
      '과학', '신소재', '재료', '공학', '얼음', '슈퍼아이스', '파이크리트', '빙하', '남극', '북극',
      '항공모함', '시멘트', '콘크리트', '건축', '탄소', '탄소중립', '친환경', '그린테크', '기후',
      '환경', '재활용', '플라스마', '전자레인지', '마이크로파', '자동차', '전기차', '충돌', '안전',
      '복합금속폼', '물리', '화학', '우주', '자연',
      'science', 'material', 'materials', 'ice', 'pykrete', 'cement', 'concrete', 'climate',
      'green', 'carbon', 'recycle', 'recycling', 'plasma', 'microwave', 'car', 'safety', 'foam',
    ],
  },
  {
    id: 'culture_history',
    labelKo: '세계·역사·문화',
    labelEn: 'World, History & Culture',
    categoriesKo: ['세계·문화', '지식·상식'],
    categoriesEn: ['World & Culture', 'Knowledge'],
    terms: [
      '역사', '고고학', '인류', '선사', '구석기', '화석', '조약돌', '돌', '유물', '박물관',
      '기념품', '여행', '세계', '해외', '문화', '유럽', '일본', '미국', '중국', '크리스마스',
      '연말', '음식', '통닭', '치킨', '케이크', '딸기', '영화', '시네마', '극장', '넷플릭스',
      'ott', '스트리밍', '구독', '블루레이', '블루래이', 'dvd', 'lp', '바이닐', '레트로', '수집',
      '크리스토퍼놀란', '베스트바이', '2차대전', '전쟁',
      'history', 'archaeology', 'fossil', 'stone', 'pebble', 'souvenir', 'culture', 'world',
      'christmas', 'food', 'movie', 'film', 'cinema', 'streaming', 'netflix', 'blu-ray', 'bluray',
      'vinyl', 'retro', 'collector', 'wwii',
    ],
  },
  {
    id: 'education_gaming',
    labelKo: '교육·게임·트렌드',
    labelEn: 'Education, Gaming & Trends',
    categoriesKo: ['이슈·트렌드', '세계·문화'],
    categoriesEn: ['Trends & Economy', 'World & Culture'],
    terms: [
      '게임', '인디게임', '스팀', '밸브', '아타리', '아타리쇼크', '콘솔', '슬롭', '유행', '트렌드',
      '이슈', '커뮤니티', '학교', '교육', '공부', '입시', '수능', '야자', '야간자율학습', '암기',
      '학원', '학생', 'oecd', 'pisa', '직장인', '세대', '사회',
      'game', 'gaming', 'steam', 'valve', 'indie', 'atari', 'slop', 'school', 'education',
      'study', 'exam', 'memorization', 'student', 'trend', 'trends', 'oecd',
    ],
  },
  {
    id: 'knowledge_life',
    labelKo: '상식·확률·법률·인물',
    labelEn: 'Knowledge, Risk & Stories',
    categoriesKo: ['지식·상식', '사람·사연'],
    categoriesEn: ['Knowledge', 'Human Stories'],
    terms: [
      '상식', '지식', '꿀팁', '확률', '통계', '위험', '사고', '마이크로모트', '비행기', '운전',
      '마라톤', '스카이다이빙', '스쿠버', '에베레스트', '법률', '법', '합의금', '폭행', '안와골절',
      '소송', '배상', '민사', '형사', '심리', '행복', '인간', '사람', '인물', '사연', '명언', '철학',
      'knowledge', 'probability', 'statistics', 'risk', 'micromort', 'flying', 'skydiving',
      'marathon', 'everest', 'law', 'legal', 'settlement', 'happiness', 'psychology', 'story',
      'stories', 'people', 'legacy', 'wisdom',
    ],
  },
];
