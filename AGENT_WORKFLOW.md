# Antigravity 에이전트 콘텐츠 가공 표준 절차 (방식 A)

이 문서는 평일 인터넷 연결 시 Antigravity 에이전트가 수집된 소재를 검수·가공해 **예약 발행**할 때 따르는 표준 작업 규칙입니다.

---

## 1. 배치 실행 절차

사용자가 *"블로그 배치 돌려줘"* 또는 *"새 글 N개 수집해서 예약 발행해줘"*라고 요청하면 아래 순서로 진행합니다.

1. **현황 확인**
   ```bash
   python3 pipeline/status.py
   ```
   - 현재 예약 버퍼와 금요일 주말 대비 부족분을 확인합니다.
2. **인기글 수집**
   ```bash
   python3 pipeline/collector.py --limit 10
   ```
   - 차단(HTTP 403/429) 또는 보안 확인 페이지 감지 시 우회하지 않고 즉시 중단하고 사용자에게 보고합니다.
3. **가공 대기 큐 내보내기**
   ```bash
   python3 pipeline/exporter.py export --limit 8
   ```
   - 생성된 `pipeline/work/batch_pending.json`을 읽습니다.
4. **2차 안전·저작권·품질 선별 (매우 중요)**
   - 아래 항목에 해당하면 즉시 반려합니다:
     ```bash
     python3 pipeline/exporter.py reject <article_id> --reason "반려 사유"
     ```
   - **반려 대상**:
     - 이미지(만화·웹툰·방송/SNS 캡처) 없이는 내용이 성립하지 않는 단순 짤방
     - 특정 개인/집단 비방, 혐오, 정치적 갈등 유발, 선정적·폭력적 소재
     - 사실 확인이 불가능한 루머나 명예훼손 우려 글
   - **선발 대상**:
     - 해외의 흥미로운 문화·역사·과학·생활 상식, 유쾌하거나 감동적인 사연, 흥미로운 글로벌 트렌드 등 **배경지식을 덧붙여 풍성한 읽을거리로 확장할 수 있는 주제**
     - 금융·주식·거시경제 화제(`stockus` 미국주식 마이너갤러리, `krstock` 한국주식 마이너갤러리 등): 반드시 공식 실적·중앙은행 발표·주요 외신/경제지로 교차 팩트체크하고, **특정 종목 매수·매도 추천이나 시세 조종성 표현을 절대 금지**하며 객관적 산업·경제 분석 + 투자 유의 문구(정보 제공 목적, 투자 판단은 본인 책임)를 포함합니다.
5. **SEO 블로그 원고 작성 (완전 재창작)**
   - **절대 금지**: 원문 문장 그대로 복사, 원문 이미지 무단 다운로드/핫링크, 커뮤니티 반말/은어/비속어 사용.
   - **필수 구성 (공백 제외 최소 1,200~1,800자 이상 권장)**:
     1. 자연스럽고 검색 친화적인 제목 (클릭베이트·과장 금지)
     2. 120~155자 메타 설명 (`description`)
     3. 도입부: 독자의 호기심을 여는 상황 소개 (2~3문장)
     4. `##` 소제목 3~4개 구성:
        - 핵심 배경과 사실 정리
        - 왜 이런 현상/이야기가 생겼는지(역사적·문화적·과학적 맥락 추가)
        - 흥미로운 포인트 또는 비교 표 / 핵심 요약 불릿
        - 마무리 인사이트 (독자가 얻어갈 상식/생각거리)
     5. 깔끔하고 정중한 해요체 또는 합니다체 유지
   - **카테고리(5종 중 택1)**: `세계·문화`, `이슈·트렌드`, `과학·테크`, `사람·사연`, `지식·상식`
   - **이미지 최소 5장 이상 필수 (대표 썸네일 1장 + 본문 참고 사진/삽화 4장 이상)**:
     - 대표 썸네일(`heroImage`): `image-generator`로 주제에 맞는 깔끔한 에디토리얼 일러스트를 생성해 `public/images/<slug>.jpg`에 저장합니다.
     - 본문 사진(최소 4장): `python3 pipeline/media_finder.py "<영문 키워드>" --download-first <파일명>`으로 **Wikimedia Commons의 Public Domain / CC0 / CC BY / CC BY-SA 검증 이미지**만 내려받아 각 소제목 섹션마다 고르게 배치하고, 출처·라이선스 캡션을 반드시 함께 표기합니다. (원문 커뮤니티 이미지 무단 복사 금지)
6. **예약 발행 파일 저장 & X 선별 지정 (`xShare`)**
   - 임시 JSON 파일(예: `pipeline/work/post_ready.json`)을 작성한 뒤:
     ```bash
     python3 pipeline/publish_post.py pipeline/work/post_ready.json
     ```
   - `pubDate: "auto"`를 넣으면 `scheduler.py`가 주말을 포함한 다음 빈 슬롯(09:00 / 18:00 KST)에 자동 배정합니다.
   - **X 선별 발행(`/rss-x.xml`)**: 하루 발행량이 많을 때는 Buffer 무료 큐와 X 게시 빈도를 지키기 위해 **핵심 1~3편만** JSON에 `"xShare": true`를 넣거나 `--x-share` 옵션을 부여합니다. 이미 작성된 글도 `python3 pipeline/x_select.py on <slug>` / `off <slug>` / `list`로 언제든 조정할 수 있습니다.
7. **최종 상태 확인 & 1회 일괄 푸시**
   ```bash
   python3 pipeline/status.py
   git add src/content/posts public/images
   git commit -m "content: schedule N curated posts"
   git push
   ```

---

## 2. `publish_post.py` 입력 JSON 형식 예시

```json
{
  "article_id": 12,
  "slug": "nordic-coffee-culture-background",
  "title": "북유럽이 세계 최고 커피 소비국이 된 의외의 역사적·기후적 배경",
  "description": "핀란드와 스웨덴 등 북유럽 국가들이 전 세계 1인당 커피 소비량 최상위권을 유지하는 이유와 피카(Fika) 문화의 유래를 정리했습니다.",
  "category": "세계·문화",
  "tags": ["북유럽", "커피문화", "세계상식", "피카"],
  "heroImage": "/images/nordic-coffee-culture-background.png",
  "heroAlt": "눈 내리는 북유럽 창가와 따뜻한 커피잔 일러스트",
  "sourceNote": "해외 문화 관련 화제를 바탕으로 역사·통계적 배경지식을 더해 재구성했습니다.",
  "pubDate": "auto",
  "body": "## 도입\n\n..."
}
```
