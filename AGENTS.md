# AGENTS.md — 지구의 서재 / Earth Archive 프로젝트 운영 매뉴얼

이 문서는 **어떤 PC·OS·에이전트 환경에서 이 저장소를 클론하더라도** 동일한 품질과 규칙으로 블로그 운영·개발을 즉시 이어갈 수 있도록 핵심 맥락을 정리한 표준 지침서입니다.

---

## 1. 프로젝트 개요 및 라이브 인프라

- **블로그명**: 지구의 서재 (한국어) / Earth Archive (영어)
- **GitHub 저장소**: `https://github.com/Hub-bin/Hub-bin.github.io` (`main` 브랜치)
- **라이브 주소**:
  - 한국어 홈: `https://hub-bin.github.io/`
  - 영어 홈: `https://hub-bin.github.io/en/`
  - 전체 한국어 RSS (검색엔진·구독자용): `https://hub-bin.github.io/rss.xml`
  - **X 선별 전용 RSS (IFTTT 연동용)**: `https://hub-bin.github.io/rss-x.xml` *(프론트매터 `xShare: true`인 한국어 글만 노출)*
  - 영어 RSS: `https://hub-bin.github.io/en/rss.xml`
  - 사이트맵: `https://hub-bin.github.io/sitemap-index.xml`
- **배포 방식**: `.github/workflows/deploy.yml` (로컬 Node.js 없어도 `git push` 및 매일 `09:05` / `18:05` KST 크론으로 GitHub Actions가 Astro 5 빌드·배포)
- **연동된 외부 서비스**:
  - **GA4 / GTM**: `G-QMDVFSBY3G` / `GTM-PJQGJ94F` (`src/layouts/BaseLayout.astro`)
  - **Google Search Console**: `PUBLIC_GOOGLE_VERIFICATION` GitHub Variable
  - **Naver Search Advisor**: `src/lib/site.ts` 메타 태그 반영 완료
  - **방문자 수 카운터**: `Footer.astro`에 `hits.sh` (`Today / Total`) 통합 배지 적용
  - **수익화**: 쿠팡 파트너스(`AF6165212`) 공식 다이나믹 배너(`id: 1061334`, `CoupangBanner.astro` + 공정위 문구)는 **애드센스 재심사 통과 전까지 기본 비활성화**(`COUPANG_BANNER_ENABLED`, `PUBLIC_COUPANG_ENABLED=true`로 재활성화 가능). *(참고: Amazon Associates는 사용자 요청으로 가입하지 않음 — 권유 금지)*
  - **SEO 색인 품질**: 태그 페이지(`/tags/*`)는 `noindex, follow` 적용 및 `sitemap-index.xml`에서 제외해 1포스트 초박형 페이지 색인을 방지합니다.
  - **X(Twitter) 자동 발행 (`@dudqls103`)**: `https://hub-bin.github.io/rss-x.xml` → IFTTT Free (1시간 주기, `Video URL`/`Photo URL` 비움) → Buffer Free (`Add a post to the queue`) → X

---

## 2. 새 PC에서 2분 만에 이어서 작업하기

```bash
git clone https://github.com/Hub-bin/Hub-bin.github.io.git
cd Hub-bin.github.io
python3 -m pip install -r pipeline/requirements.txt
python3 pipeline/setup_check.py
```

- `pipeline/data/pipeline.db`와 `pipeline/work/`는 `.gitignore`에 포함되어 로컬 전용으로 생성됩니다.
- 발행·예약 이력의 진실의 원천(Source of Truth)은 Git에 저장된 `src/content/posts/*.md`와 `public/images/*`이므로, 다른 PC에서 클론해도 예약 슬롯 계산과 중복 확인이 그대로 이어집니다.

---

## 3. 콘텐츠 제작·발행 필수 규칙 (절대 준수)

1. **100% 한영 동시 발행 (Bilingual Parity)**
   - 모든 주제는 한국어(`lang: "ko"`)와 영어(`lang: "en"`, 파일명 `en-<slug>.md`) 1쌍으로 작성하고, 동일한 `translationSlug`로 서로 연결합니다.
2. **사전 교차 팩트체크 필수**
   - 커뮤니티(`singlebungle1472`, `dcbest`, `stockus`, `krstock`), 국내 산업·공시·정책 피드(`dart_disclosures`, `kr_industry_google`, `mk_business_kr`, `yna_economy_policy`), 글로벌 뉴스 피드(`hackernews_top`, `sciencedaily_top`, `bbc_world`, `arstechnica`) — 총 12개 활성 소스 — 의 소재는 반드시 공신력 있는 출처로 교차 확인 후 **완전 오리지널 장문 원고(공백 제외 800자 이상, 권장 1,400~2,000자)**로 재작성합니다.
   - 원문 복사, 커뮤니티 비속어/은어, 확인 안 된 루머, 정치 갈등/혐오/성인 소재는 금지합니다.
3. **금융·주식 분석 원칙 (`stockus`, `krstock`)**
   - 공식 실적·중앙은행 발표·주요 외신/금융당국 자료로 교차 검증합니다.
   - 특정 종목 매수·매도 추천이나 시세 조종성 표현을 금지하고, **객관적 거시·산업·상품 구조 분석 + 투자 유의 문구(정보 제공 목적, 투자 판단은 본인 책임)**를 반드시 포함합니다.
4. **저작권 안전 이미지 최소 5장 필수**
   - 대표 이미지(`heroImage`) 1장 + 본문 사진 4장 = **최소 5장** (`publish_post.py`에서 강제 검증).
   - `python3 pipeline/media_finder.py "<영문 검색어>" --download-first <파일명>`으로 **Wikimedia Commons의 Public Domain / CC0 / CC BY / CC BY-SA** 검증 사진만 사용하며, 다운로드 전 파일명/해상도/주제 일치 여부를 반드시 확인하고 각 사진 아래에 원작자·라이선스 캡션을 표기합니다.
   - 커뮤니티 원본 이미지 핫링크·무단 다운로드 금지.
5. **X 선별 발행 (`xShare: true` → `/rss-x.xml`)**
   - 하루에 여러 편을 발행하더라도, X(`@dudqls103`)에는 하루 **가장 파급력이 큰 핵심 1~3편만 선별**해 `xShare: true`를 부여합니다.
   - 발행 시 JSON에 `"xShare": true`를 넣거나 `--x-share` 옵션을 주고, 기존 글은 `python3 pipeline/x_select.py on <slug>` / `off <slug>` / `list`로 관리합니다.
   - 일반 글은 기본값 `xShare: false`이므로 `rss.xml`(검색엔진/전체)에는 노출되지만 `rss-x.xml`(IFTTT/X)에는 올라가지 않아 Buffer 무료 큐(최대 10개)를 깔끔하게 보호합니다.
6. **쿠팡 파트너스 정책 준수**
   - 일반 쿠팡 URL에 `?lptag=`를 수동으로 붙이지 않습니다. 공식 다이나믹 배너 또는 공식 생성 단축 링크(`link.coupang.com/a/...`) + 공정위 대가성 문구만 허용합니다.

---

## 4. 배포 전 필수 검증 체크리스트

```bash
# 1. 단위 테스트 통과 확인
python3 -m unittest discover -s pipeline/tests -v

# 2. 전체 포스트 이미지 누락 0건 확인
python3 -c "import re, pathlib; root=pathlib.Path('.'); files=list(root.glob('src/content/posts/*.md')); missing=[(f.name,m) for f in files for m in re.findall(r'/images/[a-zA-Z0-9._-]+', f.read_text(encoding='utf-8')) if not (root/'public'/m.lstrip('/')).is_file()]; print('TOTAL_MD:', len(files), 'MISSING:', missing)"

# 3. 발행·예약 대시보드 & X 선별 목록 확인
python3 pipeline/status.py
python3 pipeline/x_select.py list
```
