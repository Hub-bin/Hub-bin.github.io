# 지구촌 인사이트 노트 (Astro 정적 블로그 + 평일 배치 자동 예약 발행 파이프라인)

평일에만 제한적으로 인터넷이 연결되는 로컬 PC 환경에서도 **365일(주말·야간 포함) 매일 정해진 시각에 블로그 글이 자동 발행**되도록 설계된 Astro 5 정적 블로그 & Python 수집·예약 발행 시스템입니다.

---

## 시스템 아키텍처

```text
[평일 인터넷 연결 시 - 로컬 PC]
  1. python3 pipeline/collector.py    → 인기글 텍스트 수집 + 1차 안전/짤방 프리필터 (SQLite 저장)
  2. python3 pipeline/exporter.py     → 가공 대기 큐 JSON 내보내기
  3. Antigravity 에이전트 (방식 A)     → 2차 안전 검수 + SEO 장문 원고 재작성 + 자체 삽화 생성
  4. python3 pipeline/publish_post.py → 미래 예약 시각(pubDate) 자동 배정 후 src/content/posts/ 저장
  5. git push                         → 평일/주말 버퍼 분량을 GitHub에 일괄 푸시

[야간 / 주말 / PC 오프라인 시 - GitHub Actions]
  6. .github/workflows/deploy.yml     → 매일 09:05, 18:05 KST 자동 빌드 & GitHub Pages 배포
                                        (pubDate <= 현재시각인 글만 사이트·RSS·사이트맵에 자동 공개!)
```

---

## 처음 1회 설정 방법 (GitHub 새 저장소 연결)

### 1. GitHub에서 새 저장소 생성
1. GitHub에서 새 Public 저장소를 만듭니다 (예: `global-insight-blog`).
   - *참고: GitHub 무료 플랜에서 GitHub Pages를 쓰려면 저장소를 **Public**으로 설정해야 합니다.*
2. 로컬 저장소와 연결하고 첫 푸시를 진행합니다:
   ```bash
   git add .
   git commit -m "feat: initialize Astro SEO blog and scheduled publishing pipeline"
   git remote add origin https://github.com/<본인_아이디>/<저장소_이름>.git
   git push -u origin main
   ```

### 2. GitHub Pages 활성화
1. GitHub 저장소 → **Settings** → **Pages** 이동
2. **Build and deployment** → **Source**를 **`GitHub Actions`**로 선택
3. **Actions** 탭에서 `Build and Deploy Scheduled Astro Blog` 워크플로우가 완료되면 블로그 주소가 생성됩니다!

### 3. 구글 검색 등록 & 애드센스 연동 (GitHub Variables)
저장소 → **Settings** → **Secrets and variables** → **Actions** → **Variables** 탭에 아래 변수를 추가하면 코드 수정 없이 자동 반영됩니다.

| 변수 이름 | 예시 값 | 용도 |
| :--- | :--- | :--- |
| `PUBLIC_CONTACT_EMAIL` | `yourname@gmail.com` | 문의/개인정보처리방침 페이지 표시 이메일 |
| `PUBLIC_GOOGLE_VERIFICATION` | `구글 서치 콘솔 메타 태그 content 값` | Google Search Console 소유권 인증 |
| `PUBLIC_ADSENSE_CLIENT` | `ca-pub-1234567890123456` | Google AdSense 스크립트 자동 삽입 |
| `PUBLIC_ADSENSE_SLOT_TOP` | `1234567890` | 글 상단 광고 슬롯 ID |
| `PUBLIC_ADSENSE_SLOT_BOTTOM` | `0987654321` | 글 하단 광고 슬롯 ID |

- **Google Search Console 등록**: 배포 완료 후 `https://<블로그주소>/sitemap-index.xml` 과 `rss.xml`을 제출하세요.
- **커스텀 도메인 연결**: 나중에 개인 도메인(`.com`, `.kr` 등)을 구매하면 GitHub Pages 설정에 도메인만 입력하면 됩니다. 애드센스 승인에는 커스텀 도메인 사용을 강력히 권장합니다.

---

## 평일 일상 운영 명령어

```bash
# 1. 현재 예약 버퍼 현황 확인 (며칠치 글이 남아있는지, 금요일 주말 대비 필요량 확인)
python3 pipeline/status.py

# 2. 인기글 수집 (기본 설정은 pipeline/config.yaml 에서 조정 가능)
python3 pipeline/collector.py --limit 10

# 3. 가공 대기 큐 내보내기
python3 pipeline/exporter.py export --limit 8

# 4. (Antigravity 에이전트에게 요청)
#    "AGENT_WORKFLOW.md 절차대로 batch_pending.json 검토해서 예약 발행해줘"
```

---

## 주요 디렉토리 구조

- `src/`: Astro 5 정적 블로그 소스 (SEO, JSON-LD, RSS, 사이트맵, 애드센스 필수 페이지, 예약 발행 필터)
- `src/content/posts/`: 발행/예약된 마크다운 블로그 글
- `public/images/`: 자체 생성 삽화/썸네일
- `.github/workflows/deploy.yml`: Push 및 매일 09:05 / 18:05 KST 자동 배포 워크플로우
- `pipeline/`: Python 수집기, SQLite 상태 DB, 미래 슬롯 스케줄러, 예약 발행기, 단위 테스트
- `AGENT_WORKFLOW.md`: 방식 A(Antigravity) 원고 가공 표준 절차

---

## 추후 로컬 LLM(방식 B)으로 확장하고 싶을 때

수집(`pipeline/data/pipeline.db`)과 가공(`pipeline/work/batch_pending.json`)과 발행(`pipeline/publish_post.py`)이 완전히 분리되어 있습니다. 추후 Jetson Orin에 Ollama를 설치하면 `batch_pending.json`을 읽어 Ollama로 원고 JSON을 만든 뒤 `publish_post.py`에 넘기는 어댑터 스크립트 1개만 추가하면 그대로 전환됩니다.
