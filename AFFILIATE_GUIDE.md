# 쿠팡 파트너스 & 아마존 어소시에이트 연동 가이드

블로그에 이미 **제휴 링크 자동 주입 + 약관 필수 고지 문구(공정위·FTC) + 일괄 반영 스크립트**가 모두 구축되어 있습니다. 아래 순서대로 가입 후 ID·링크만 연결하면 즉시 수익화가 시작됩니다.

---

## 1. 아마존 어소시에이트 (영문판 `/en/` — 가장 간단, 1분 완료!)

영문판의 모든 글(현재 12편)에는 이미 관련 도서·제품 `amazon.com` 링크가 들어가 있습니다.

1. https://affiliate-program.amazon.com/ 무료 가입
   - 웹사이트 URL 입력란: `https://hub-bin.github.io/earth-archive/en/`
   - 발급받은 **Store ID / Tracking Tag** 복사 (예: `eartharchive-20`)
2. GitHub `earth-archive` 저장소 → **Settings → Secrets and variables → Actions → Variables** 추가:
   - Name: **`PUBLIC_AMAZON_TAG`**
   - Value: 발급받은 태그 (예: `eartharchive-20`)
   *(또는 이 태그를 대화창에 알려주시면 제가 `src/lib/site.ts`에 바로 넣어 푸시해 드립니다!)*
3. **자동 적용 결과**:
   - 기존 영문 글 12편 + 앞으로 발행되는 모든 영문 글의 `amazon.com` 링크에 `?tag=eartharchive-20`이 **자동으로 붙습니다**.
   - 하단 고지 문구도 아마존 약관 필수 문구(*"As an Amazon Associate I earn from qualifying purchases."*)로 자동 전환됩니다.

---

## 2. 쿠팡 파트너스 (한국어판 `/` — 3분 연동)

1. https://partners.coupang.com/ 무료 가입 (기존 쿠팡 계정 사용)
   - 웹사이트 등록란: `https://hub-bin.github.io/earth-archive/`
2. **링크 연동 방법 A (가장 빠름 — 가입 직후 바로 가능)**
   - 쿠팡 파트너스 대시보드 → **링크 생성 → 상품 링크**에서 글 주제에 맞는 인기 상품 검색 후 단축 URL(`https://link.coupang.com/a/...`) 복사
   - [pipeline/affiliate_map.yaml](pipeline/affiliate_map.yaml)에 해당 글(slug) 옆에 URL을 붙여넣거나 대화창에 주시면:
     ```bash
     python3 pipeline/affiliate_links.py apply
     git add src/content/posts && git commit -m "chore: update Coupang Partners links" && git push
     ```
   - `AffiliateCard`가 자동으로 쿠팡 필수 문구(*"이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."*)를 표기해 줍니다.
3. **링크 연동 방법 B (완전 자동화 — 정식 승인 후 Open API 사용)**
   - 누적 판매 15만 원 달성 후 정식 승인이 나면, 쿠팡 파트너스 **추가기능 → 파트너스 API**에서 `Access Key`와 `Secret Key` 발급
   - 터미널에서 바로 단축 링크 생성 가능:
     ```bash
     export COUPANG_ACCESS_KEY="..."
     export COUPANG_SECRET_KEY="..."
     python3 pipeline/affiliate_links.py deeplink --keyword "크리스마스 미니트리"
     ```
