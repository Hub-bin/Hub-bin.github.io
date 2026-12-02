# 지구의 서재 / Earth Archive

Astro 5 기반 **한·영 이중언어 큐레이션 매거진** (`https://hub-bin.github.io/`)과 Python 수집·검증·예약 발행 파이프라인입니다.
로컬 PC에 Node.js가 없어도, 그리고 **어떤 다른 PC에서 클론하더라도** Python 3.10+와 Git만으로 똑같이 수집·작성·예약 발행할 수 있으며, 실제 Astro 빌드와 배포는 GitHub Actions가 매일 `09:05` / `18:05` KST에 자동 처리합니다.

---

## 시스템 아키텍처

```text
[로컬 PC (어느 컴퓨터에서나 동일 실행)]
  1. python3 pipeline/collector.py    → 8개 소스(디시 4곳 + HN + ScienceDaily + BBC + Ars) 수집 + 1차 프리필터
  2. python3 pipeline/exporter.py     → 가공 대기 큐 JSON 내보내기
  3. Antigravity 에이전트 (방식 A)     → 교차 팩트체크 + 한·영 장문 오리지널 재작성 + Wikimedia 저작권 안전 이미지 5장
  4. python3 pipeline/publish_post.py → pubDate 예약 배정 + 핵심 글만 xShare: true 선별
  5. git push                         → src/content/posts/ 및 public/images/ 일괄 푸시

[24시간 클라우드 자동화 - GitHub Actions + IFTTT + Buffer]
  6. .github/workflows/deploy.yml     → Push 및 매일 09:05 / 18:05 KST 자동 Astro 빌드 & GitHub Pages 배포
  7. /rss.xml (전체 한국어 글)         → 구글·네이버 검색엔진 및 일반 RSS 구독자용
  8. /rss-x.xml (xShare: true 선별)   → IFTTT → Buffer → X(@dudqls103) 자동 홍보 (하루 1~3편 선별 전송)
```

---

## 다른 PC에서 2분 만에 이어서 작업하기

다른 컴퓨터(Linux / macOS / Windows WSL)에서도 아래 4줄만 실행하면 즉시 동일한 환경으로 이어서 작업할 수 있습니다.

```bash
git clone https://github.com/Hub-bin/Hub-bin.github.io.git
cd Hub-bin.github.io
python3 -m pip install -r pipeline/requirements.txt
python3 pipeline/setup_check.py
```

- **왜 다른 PC에서도 바로 이어지나요?**
  - 모든 경로는 `REPO_ROOT` 상대 경로로 처리되어 특정 PC 경로 하드코딩이 없습니다.
  - 발행·예약 이력의 기준은 Git에 저장된 `src/content/posts/*.md`이므로, 새 PC에서 `setup_check.py`를 실행하면 로컬 SQLite DB가 자동 초기화되고 기존 예약 슬롯과 글 현황이 그대로 동기화됩니다.
  - AI 에이전트(Antigravity 등)는 루트의 [`AGENTS.md`](AGENTS.md)와 [`AGENT_WORKFLOW.md`](AGENT_WORKFLOW.md)를 읽고 동일한 규칙(5장 이미지, 한·영 동시 발행, 금융 유의 문구, `xShare` 선별 등)으로 작업을 이어갑니다.

---

## 일상 운영 명령어

```bash
# 1. 현재 공개/예약 버퍼 현황 확인
python3 pipeline/status.py

# 2. 최신 화제 수집 (8개 활성 소스: 싱글벙글, 실베, 미주갤, 한주갤, HN, ScienceDaily, BBC, Ars)
python3 pipeline/collector.py --limit 10

# 3. 가공 대기 큐 내보내기
python3 pipeline/exporter.py export --limit 10

# 4. 원고 발행 (X 선별 피드에도 올릴 핵심 글만 --x-share 옵션 또는 JSON 내 "xShare": true 지정)
python3 pipeline/publish_post.py pipeline/work/post_ready.json --x-share

# 5. X 선별 피드(/rss-x.xml) 포함 글 조회 및 켜기/끄기
python3 pipeline/x_select.py list
python3 pipeline/x_select.py on <slug>
python3 pipeline/x_select.py off <slug>
```

---

## X(Twitter) 선별 자동 발행 구조 (`/rss-x.xml`)

블로그에 하루 여러 편을 발행하더라도 X(`@dudqls103`)에는 하루 **가장 반응이 좋을 핵심 1~3편만 선별**해 올릴 수 있도록 RSS 피드를 두 개로 분리했습니다.

| 피드 URL | 포함 대상 | 용도 |
| :--- | :--- | :--- |
| `https://hub-bin.github.io/rss.xml` | 공개된 **모든 한국어 글** | 구글 서치 콘솔, 네이버 서치어드바이저, 일반 RSS 구독자 |
| `https://hub-bin.github.io/rss-x.xml` | **`xShare: true`로 선별된 한국어 글만** | IFTTT → Buffer → X(`@dudqls103`) 자동 게시 |

- **IFTTT 설정**: RSS Trigger의 Feed URL을 `https://hub-bin.github.io/rss-x.xml`로 지정하고, Buffer 액션(`Add a post to the queue`)의 `Video URL`·`Photo URL` 칸은 반드시 비워둡니다.

---

## GitHub Variables & 주요 문서

| 변수 이름 | 용도 |
| :--- | :--- |
| `PUBLIC_CONTACT_EMAIL` | 문의·정책 페이지 표시 이메일 |
| `PUBLIC_GOOGLE_VERIFICATION` | Google Search Console 소유권 인증 |
| `PUBLIC_ADSENSE_CLIENT` / `SLOT_TOP` / `SLOT_BOTTOM` | Google AdSense 자동 연동 |

- [`AGENTS.md`](AGENTS.md): 다른 PC·에이전트 인계용 전체 프로젝트 운영 매뉴얼
- [`AGENT_WORKFLOW.md`](AGENT_WORKFLOW.md): 방식 A(Antigravity) 콘텐츠 선별·작성 표준 절차
- [`AFFILIATE_GUIDE.md`](AFFILIATE_GUIDE.md): 쿠팡 파트너스 정책 준수 및 링크 관리 가이드
- [`X_API_GUIDE.md`](X_API_GUIDE.md): X 연동 참고 문서
