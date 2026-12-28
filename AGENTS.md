# AGENTS.md — 지구의 서재 / Earth Archive 프로젝트 운영 매뉴얼 & 인수인계서

이 문서는 **어떤 PC·OS·에이전트 환경(Antigravity App, IDE, CLI 등)에서 새 대화를 열더라도** 지금까지의 모든 운영 맥락, 애드센스 전략, 품질 검수 루틴을 100% 동일하게 이어서 작업할 수 있도록 정리한 단일 기준 문서(Source of Truth)입니다.

---

## 1. 프로젝트 개요 및 라이브 인프라

- **블로그명**: 지구의 서재 (한국어) / Earth Archive (영어)
- **GitHub 저장소**: `https://github.com/Hub-bin/Hub-bin.github.io` (`main` 브랜치)
- **로컬 경로**: `/home/yeongbin/blogging/Hub-bin.github.io`
- **라이브 주소 (루트 호스팅 — `/earth-archive/` 아님!)**:
  - 한국어 홈: `https://hub-bin.github.io/`
  - 영어 홈: `https://hub-bin.github.io/en/`
  - 계산기 도구 허브 & 개별 랜딩(12개): `https://hub-bin.github.io/tools/[tool]/` · `/en/tools/[tool]/` (`WebApplication` JSON-LD 적용)
  - 영문 카테고리 허브(5개): `https://hub-bin.github.io/en/category/[category]/`
  - 전체 한국어 RSS: `https://hub-bin.github.io/rss.xml`
  - **X 선별 전용 RSS (IFTTT 연동용)**: `https://hub-bin.github.io/rss-x.xml` *(프론트매터 `xShare: true`인 한국어 글만 노출; 영문은 `en/rss-x.xml`이 자동 상속)*
  - 영어 RSS: `https://hub-bin.github.io/en/rss.xml`
  - 사이트맵: `https://hub-bin.github.io/sitemap-index.xml` → `sitemap-0.xml` *(포스트·허브별 정확한 `<lastmod>` 자동 출력, `astro.config.mjs`)*
  - AI 검색 크롤러 가이드: `https://hub-bin.github.io/llms.txt`
- **배포·자동화 파이프라인 (`.github/workflows/deploy.yml`)**:
  - 로컬에 Node.js가 설치되어 있지 않으므로, `git push` 또는 매일 `09:05` / `18:05` KST 크론으로 GitHub Actions가 Astro 5 빌드·배포 수행.
  - 배포 직후 `auto_post_x`(X 자동 발행) + `notify_indexnow`(`pipeline/indexnow_ping.py`, 키 `public/f4c8e2b7a9134d6580e1c2f7a4b9d306.txt`로 Bing·DuckDuckGo·AI 검색에 사이트맵 URL 자동 핑) 실행.
- **연동된 외부 서비스 & SEO/성능 설정**:
  - **GA4 / GTM**: `G-QMDVFSBY3G` / `GTM-PJQGJ94F` (`src/layouts/BaseLayout.astro`)
  - **Google Search Console / Naver Search Advisor / Bing Webmaster Tools**: 메타 태그 반영 및 Bing은 GSC 연동 완료
  - **방문자 카운터**: `Footer.astro`에 `hits.sh` (`Today / Total`) 배지 적용
  - **글로벌 SEO & 성능 최적화 완료**:
    - `hreflang` (`ko-KR` / `en-US` / `x-default`), `BreadcrumbList` JSON-LD, 대표 이미지 `fetchpriority="high"`, X·Reddit·URL 복사 공유 버튼
    - `/en/` 페이지에서는 한국어 웹폰트(`Pretendard`·`Noto Serif KR`) 로딩 스킵
    - `pipeline/media_finder.py`에 Pillow 자동 리사이즈(<=1200px)·압축 내장 *(Pillow 9.0.1 호환: `getattr(getattr(Image, "Resampling", Image), "LANCZOS")`)*
    - `/tags/*` 페이지는 `noindex, follow` 및 사이트맵 제외(얇은 페이지 방지)
  - **수익화 가드레일 (애드센스 심사 중 필수 준수)**:
    - `COUPANG_BANNER_ENABLED = false` (`src/lib/site.ts`)
    - `AFFILIATE_CARDS_ENABLED = false` (`src/lib/site.ts`)
    - **애드센스 재심사 통과 전까지 신규 포스트에 `affiliateItems` 절대 추가 금지.**
    - **Amazon Associates는 사용자 요청으로 가입하지 않음 — 절대 권유 금지.**

---

## 2. 현재 운영 상태 스냅샷 (2026-12-28 기준)

- **총 발행 글**: **170편** (한국어 85편 + 영어 85편, 예약 대기 0편, 누락 이미지 0건, 단위 테스트 `14/14 PASS`)
- **애드센스 Phase B 재심사 준비 현황**:
  - 초기 '가치가 별로 없는 콘텐츠' 거절 이후 Phase A(사이트 구조·쿠팡 배너 비활성·태그 noindex) 및 Phase B(하루 1쌍 고품질 플래그십 원고 집중 발행)로 전환.
  - **기존 글 158편 전수 감사 완료 (`8cd37ab`)**: 4개 병렬 `flash` 서브에이전트 감사 후 YMYL 면책 문구 14건 추가, 누락된 `recommendedTool` 16건 보강, 전역 `AFFILIATE_CARDS_ENABLED=false` 적용.
  - **Phase B 고품질 플래그십 누적 14쌍 발행 완료** *(중복 주제 방지를 위한 최근 목록)*:
    1. (12/14) Phase A 전환 첫 플래그십 쌍
    2. (12/15) 한국은행 13년 만의 실물 금 350kg 매입 (`compound-snowball`)
    3. (12/16) AI 스크래퍼·데이터센터 붐과 위키백과 서버 비용 3배 급등
    4. (12/18) 일본은행(BOJ) 기준금리 1.5% 돌파 31년 최고치 (`loan-stress`)
    5. (12/19) 라이스대·휴스턴대 박테리아 셀룰로오스 초강력 신소재(436~553 MPa)
    6. (12/20) EU 틱톡 DSA 19.1억 유로(약 20억 달러) 과징금
    7. (12/21) 솔리드파워(Solid Power) 한국 전고체 배터리 허브 8,000억 원 투자 (`ev-tco`)
    8. (12/22) MIT·MS 5,000개 기업 AI 코딩 채용 연구(테크 -29%, 주니어 -40%)
    9. (12/23) 스페이스X 스타십 16차 비행 인류 최초 1·2단 동시 포획(더블 캐치)
    10. (12/24) EU 집행위 체코 두코바니 원전 5·6호기(한수원 APR1000) 국가보조금 `SA.117794` 최종 승인
    11. (12/25) 1972년 아폴로 17호 50년 밀봉 월석 개봉 & 황-33(³³S) 동위원소 이상 (NASA ANGSA·브라운대)
    12. (12/26) 한국은행 2026년 12월 소비자동향조사 — CCSI 102.0·주택가격전망CSI 106(-12p) (`loan-stress`)
    13. (12/27) 과학 논문 수백 편 속 '난수 시드 42' & AI 학술 감사 논쟁 (Blacklight·Metascience Observatory)
    14. (12/28) Epoch AI 분석: 엔비디아 AI 칩이 전 세계 EUV 노광 용량의 6~9% 소비, 그중 58%가 HBM 메모리
- **현재 핵심 체크포인트 (GSC 색인 & 애드센스 재검토 타이밍)**:
  - `*.github.io` 무료 서브도메인의 고질적 크롤링 지연으로 GSC에서 `사이트맵을 읽을 수 없음`이 2주간 지속되고 세부 글 자동 색인이 지연됨.
  - **2026-12-28 조치 완료**:
    - `astro.config.mjs`에 포스트·허브별 정확한 `<lastmod>` 184개 자동 삽입 배포(`acc3f2d`, 라이브 `200 OK` 검증 완료).
    - 사용자가 GSC에서 `sitemap-0.xml?v=2` 제출 + 4개 허브(`/`, `/en/`, `/archive/`, `/en/archive/`) 및 최신 플래그십 글 수동 색인 요청 완료.
  - **다음 액션 (12/29~12/31 확인)**:
    - 24~72시간 뒤 GSC **Sitemaps(`성공` 전환 여부)** 및 **색인 생성됨** 증가·`site:hub-bin.github.io` 노출 확인.
    - 최근 Phase B 플래그십 글들이 `색인 생성됨`으로 안착하면 → **애드센스 재검토 요청** 진행!
    - 3~4일 뒤에도 `*.github.io` 색인이 계속 막혀 있으면 → 개인 커스텀 도메인(`.com` 등, `CNAME` 연결) 전환 검토.
- **선택적 기술 부채(여유 있을 때 정리 가능)**:
  - 과거 구 포스트 15편에 `***...***` 문법이 `fix_korean_markdown_bold`를 거치며 생긴 `<strong>*...</strong>*` 중첩 잔재가 남아 있음(최근 Phase B 12/25~28 포스트들은 모두 깨끗함).

---

## 3. 표준 일일 포스팅 워크플로 (하루 1쌍 + `pro` 크리틱 검수)

사용자가 *"오늘도 한 쌍 발행하자"* 또는 *"주말/연휴 예약 발행해 줘"*라고 요청하면 아래 순서를 표준으로 실행합니다.

### Step 1. 동기화 및 소재 수집
```bash
cd /home/yeongbin/blogging/Hub-bin.github.io
git pull origin main
python3 pipeline/status.py
python3 pipeline/collector.py
python3 pipeline/exporter.py export --limit 40
```
- `pipeline/work/batch_pending.json`에서 최근 14쌍과 겹치지 않는 **글로벌 + 한국 독자 모두에게 가치 있는 에버그린/심층 주제 1건** 선정(연휴·주말 요청 시 날짜별 `09:00 KST` 각 1쌍).
- 반드시 `search_web`으로 1차 출처(공식 발표·학술지 DOI·중앙은행 통계·원문 기사)의 수치·날짜·고유명사를 교차 검증.

### Step 2. 저작권 안전 이미지 5장 수집 및 **시각 검증 필수**
- 대표 이미지(`heroImage`) 1장 + 본문 이미지 4장 = **최소 5장**.
- Wikimedia Commons의 검증된 자유 라이선스(`Public domain`, `CC0`, `CC BY`, `CC BY-SA`)만 사용.
- Commons `gsrsearch`가 스로틀될 때는 `action=query&generator=categorymembers&gcmtitle=Category:...&gcmtype=file` 방식 활용.
- 다운로드한 모든 이미지는 Pillow로 가로 1200px 이하·JPEG quality 82로 최적화.
- **모든 다운로드 이미지는 발행 전 반드시 `read_file`로 직접 눈으로 확인**해 주제 불일치·오타 슬라이드·저품질 이미지를 사전 폐기하고, 사진에 실제 찍힌 대상 그대로 정직하게 캡션/alt를 작성합니다.

### Step 3. 국·영문 1쌍 작성 및 파이프라인 발행
- `pipeline/work/<prefix>.json`에 `ko` + `en` 2개 객체 배열 작성:
  - **100% 국·영문 대칭**: 동일 `slug`/`translationSlug`, 동일 `pubDate`, 1:1 매칭 태그 5개, `xShare: true`는 **KO에만** 설정, **`affiliateItems` 생략**.
  - **적합한 내장 계산기가 있을 때만** `recommendedTool` 연결 (`compound-snowball`, `loan-stress`, `ev-tco`, `salary-net`, `inflation-power`, `micromort` 중 선택, KO/EN 양쪽 동일).
  - **고품질 구조**: 핵심 요약 도입부 → 데이터 비교 Markdown 표 → 4장 본문 이미지(원작자·라이선스 캡션) → **클릭 가능한 1차 출처 섹션**(`## 참고 자료 및 1차 출처` / `## Primary Sources & References`) → 금융·부동산·건강·연구윤리·상장사 언급 시 **객관적 비자문 면책 문구**.
  - **문법 주의**:
    - JSON 본문 문자열 안에서 `***...***`(삼중 별표) 사용 금지 → `<strong><em>...</em></strong>` 또는 `*...*` 사용 (`publish_post.py`의 볼드 정규화와 충돌 방지).
    - JSON 문자열 내부의 `$`는 그대로 `$`로 적음(`\$`는 잘못된 JSON 이스케이프).
- 발행 실행:
  ```bash
  python3 pipeline/publish_post.py pipeline/work/<prefix>.json
  ```

### Step 4. **독립 `pro` 에디토리얼 크리틱 서브에이전트 검수 (필수 품질 관문)**
- 사용자가 멀티에이전트·멀티모델 교차 검수 방식에 매우 만족하므로, **푸시 전 반드시 독립 `research` 서브에이전트(`Model: "pro"`)를 호출**해 새로 생성된 국·영문 마크다운 파일과 이미지를 감사합니다.
- 검수 항목: ① 수치·날짜·단위·고유명사 팩트체크, ② 외부 참고 링크 실제 HTTP `200 OK` 확인(404 차단), ③ KO/EN 내용·태그·스키마 대칭성, ④ 이미지 실물과 alt/캡션 일치 여부, ⑤ YMYL/명예훼손 안전성 및 애드센스 정책 준수.
- 크리틱이 지적한 High/Medium(및 유의미한 Low) 항목을 모두 수정하고, 수정한 파일에는 `fix_korean_markdown_bold`를 다시 한 번 적용해 볼드 깨짐이 없는지 확인합니다.

### Step 5. 최종 검증 및 GitHub 푸시
```bash
# 1. 전체 포스트 이미지 누락 0건 & 신설 파일 마크업 점검
python3 -c "import re, pathlib; root=pathlib.Path('.'); files=list(root.glob('src/content/posts/*.md')); missing=[(f.name,m) for f in files for m in re.findall(r'/images/[a-zA-Z0-9._-]+', f.read_text(encoding='utf-8')) if not (root/'public'/m.lstrip('/')).is_file()]; print('TOTAL_MD:', len(files), 'MISSING:', missing)"

# 2. 단위 테스트 통과 (14/14 PASS)
python3 -m unittest discover -s pipeline/tests -v

# 3. 대시보드 및 X 선별 피드 확인
python3 pipeline/status.py
python3 pipeline/x_select.py list | head -n 10

# 4. 새 마크다운 + 검증된 이미지만 정확히 스테이징 후 푸시 (pipeline/data.db, pipeline/work/ 제외!)
git add src/content/posts/<new>.md src/content/posts/en-<new>.md public/images/<prefix>-*
git commit -m 'Publish <date> KO/EN flagship pair on <topic>'
git -c http.postBuffer=524288000 -c http.version=HTTP/1.1 push origin main
```
- 커밋 메시지에 `$`가 들어갈 경우 반드시 작은따옴표(`'...'`) 사용.
- 대용량 이미지 푸시 시 HTTP 408 방지를 위해 `-c http.postBuffer=524288000 -c http.version=HTTP/1.1` 옵션 유지.

---

## 4. 사용자 커뮤니케이션 & 환경 주의사항

- **어조**: 친근하고 간결한 한국어, 불필요한 장황함 없이 핵심 결과·검증 내역·다음 액션을 깔끔하게 전달.
- **링크·수식**: 언급하는 모든 로컬 파일은 클릭 가능한 `[파일명](file:///절대경로)` 링크로 표기하고, 채팅 본문에서 일반 화폐 기호 `$`는 KaTeX 오인식을 막기 위해 `\$`로 이스케이프.
- **새 PC 셋업**:
  ```bash
  git clone https://github.com/Hub-bin/Hub-bin.github.io.git
  cd Hub-bin.github.io
  python3 -m pip install -r pipeline/requirements.txt
  python3 pipeline/setup_check.py
  ```
- 발행·예약 이력의 진실의 원천은 Git의 `src/content/posts/*.md`와 `public/images/*`이므로, 어떤 PC나 Antigravity App에서 열어도 슬롯 계산과 중복 확인이 그대로 이어집니다.
