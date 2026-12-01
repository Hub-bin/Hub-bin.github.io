# X (트위터) 공식 API 무료 자동 포스팅 설정 가이드 (`@dudqls103`)

블로그 배포(Push 또는 매일 09:05·18:05 KST 예약 배포)가 끝나면 GitHub Actions가 자동으로 새 공개 글을 X(`@dudqls103`)에 트윗하도록 이미 연동되어 있습니다.
아래 순서대로 **무료 X API 키 4종**만 발급받아 GitHub Secrets에 넣으시면 즉시 켜집니다!

---

## 1단계: X 개발자 포털 무료 앱 생성 (약 3분)

1. `@dudqls103` 계정으로 https://developer.x.com/en/portal/dashboard 로그인
2. 무료 플랜(**Free Tier** — 월 500건 트윗 작성 무료) 선택 후 간단한 용도 입력:
   - *예시 입력*: `Automated sharing of new blog posts and summaries from my personal magazine https://hub-bin.github.io`
3. 생성된 프로젝트 안의 기본 **App** 클릭 → **User authentication settings** → **Set up** 클릭:
   - **App permissions**: 반드시 **`Read and write`** 선택 *(⚠️ 중요: Read only면 트윗 작성 시 403 오류 납니다!)*
   - **Type of App**: `Web App, Automated App or Bot`
   - **Callback URI**: `https://hub-bin.github.io/`
   - **Website URL**: `https://hub-bin.github.io/`
   - **Save** 클릭
4. 같은 App 화면의 **「Keys and tokens」** 탭 이동:
   - **Consumer Keys** (`API Key and Secret`) → **Regenerate** 후 2개 복사:
     - `API Key` → **`X_API_KEY`**
     - `API Key Secret` → **`X_API_SECRET`**
   - **Authentication Tokens** (`Access Token and Secret`) → *(반드시 3번에서 Read and write 저장 후!)* **Generate / Regenerate** 후 2개 복사:
     - `Access Token` → **`X_ACCESS_TOKEN`**
     - `Access Token Secret` → **`X_ACCESS_TOKEN_SECRET`**

---

## 2단계: GitHub Secrets 등록 (1분)

GitHub `Hub-bin.github.io` 저장소 → **Settings → Secrets and variables → Actions → `Secrets` 탭** → **New repository secret**으로 아래 4개를 등록합니다:

| Secret 이름 | 넣을 값 |
| :--- | :--- |
| `X_API_KEY` | Consumer API Key |
| `X_API_SECRET` | Consumer API Key Secret |
| `X_ACCESS_TOKEN` | Access Token (`Read and write` 권한) |
| `X_ACCESS_TOKEN_SECRET` | Access Token Secret |

*(⚠️ API 키는 보안 비밀값이므로 반드시 `Variables`가 아닌 **`Secrets`** 탭에 넣으세요!)*

---

## 3단계: 동작 확인
- 4개 Secret 등록 후 GitHub **Actions** 탭 → `Build and Deploy Scheduled Astro Blog` → **Run workflow** 실행
- 배포 완료 직후 `auto_post_x` 단계가 실행되어 아직 트윗되지 않은 최신 글 **최대 2편**이 `@dudqls103`에 자동 포스팅되고, 중복 방지를 위해 `pipeline/x_posted.json`에 자동 기록됩니다!
- *(기본값은 한국어 글(`ko`)만 트윗합니다. 영문 글도 함께 올리고 싶으시면 GitHub `Variables`에 `X_POST_LANG` = `all`을 추가하시면 됩니다.)*
