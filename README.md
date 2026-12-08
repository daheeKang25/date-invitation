# Will You Date Me? 💌

연인에게 보내는 **모바일 중심 Streamlit 데이트 신청 웹사이트**입니다.

## 구현된 기능

1. **비밀번호 입장:** 힌트는 `내 생일 6자리`, 초기 비밀번호는 `020907`입니다.
2. **편지 봉투 열기:** 봉투를 클릭하면 애니메이션과 함께 다음 화면으로 이동합니다.
3. **애정 메시지:** 한 글자씩 타이핑되며 다음 버튼으로 메시지를 넘깁니다.
4. **데이트 신청:** 마우스가 다가가거나 모바일에서 터치하면 **거절 버튼이 이동**합니다. 수락 시 하트가 퍼집니다.
5. **데이트 선택:** 날짜·시간·데이트 코스·추가 요청을 입력합니다.
6. **데이트 완료:** 결과 화면과 애니메이션, `.txt` 초대장 다운로드를 제공합니다.
7. **저장:** Supabase 연결 시 영구 저장, 미연결 시 로컬 SQLite 저장(데모용).

## 1. 로컬 실행하기

Python 3.10 이상을 권장합니다.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

브라우저에서 로컬 주소가 자동으로 열립니다. 초기 입장 암호는 `020907`입니다.

## 2. 나만의 문구 수정하기

`config.py`에서 제목, 메시지 4개, 선택 가능한 코스와 시간 등을 수정할 수 있습니다. `styles/style.css`에서 색상 및 글꼴을 바꿀 수 있습니다.

## 3. Supabase로 영구 저장 설정하기 (Streamlit Cloud 권장)

Supabase를 연결하지 않아도 날짜 선택과 저장 기능은 작동합니다. 하지만 **Streamlit Community Cloud의 로컬 디스크는 영구 보관용이 아닙니다.** Cloud에서 상대방의 신청 내용을 계속 확인하려면 Supabase 연결이 반드시 필요합니다.

1. [Supabase](https://supabase.com/) 가입 후 프로젝트를 생성합니다.
2. Dashboard → **SQL Editor**에서 프로젝트 루트의 `supabase_setup.sql` 전체를 실행합니다.
3. Dashboard → **Project Settings → API Keys**에서 **Secret key**(`sb_secret_...`)를 확인합니다.
4. Dashboard → **Integrations → Data API**에서 프로젝트 URL(`https://...supabase.co`)을 확인합니다.
5. 로컬에서는 `.streamlit/secrets.toml.example`을 `.streamlit/secrets.toml`로 복사하고 실제 값으로 수정합니다.
6. Streamlit Cloud에서는 해당 Secrets 내용을 App settings → Secrets에 입력합니다.

예시 (`.streamlit/secrets.toml` 파일 혹은 Cloud Secrets):

```toml
INVITATION_PASSWORD = "020907"
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_SECRET_KEY = "sb_secret_YOUR_ACTUAL_SECRET_KEY"
```

보낸 데이트 결과는 Supabase → **Table Editor → date_invitations**에서 확인합니다. 저장값은 `id`, `date`, `time`, `course`, `message`, `created_at`입니다.

**중요:** `SUPABASE_SECRET_KEY`는 테이블에 높은 권한을 갖습니다. 반드시 Streamlit Secrets의 서버 환경에서만 사용하며 프런트엔드 JavaScript나 GitHub에 넣지 마세요. 테이블은 SQL로 RLS를 켜고 공개 사용자에게 접근 권한을 부여하지 않습니다.

## 4. Streamlit Community Cloud에 배포하기

1. GitHub에서 새로운 저장소를 만들고 이 폴더의 내용을 업로드합니다. (가능하면 **Private 저장소**를 사용하세요.)
2. **`.streamlit/secrets.toml`과 `local_data/`는 절대 업로드하지 마세요.** `.gitignore`에 제외해 두었습니다.
3. [Streamlit Community Cloud](https://share.streamlit.io/)에 로그인하고 **Create app**을 클릭합니다.
4. GitHub repository를 선택하고 진입 파일을 **`app.py`**로 지정합니다.
5. **Advanced settings → Secrets** 또는 배포 후 **App settings → Secrets**에 실제 설정값을 입력합니다.
6. 배포 후 제공된 `*.streamlit.app` 링크를 스마트폰으로 열어 테스트합니다.
7. 비밀번호 입력 → 편지 → 메시지 → 도망가는 버튼 → 데이트 선택 → Supabase 결과 저장을 한 번씩 확인합니다.

## 5. 비밀번호에 관한 주의

- 기획상 초기 비밀번호는 **020907**이며 힌트가 생일 6자리이므로, **보안성이 높은 인증 수단이 아닙니다.** 귀여운 입장 연출에 가깝습니다.
- `INVITATION_PASSWORD`를 설정하지 않으면 개발 편의를 위해 기본값 `020907`이 적용됩니다. 실제 배포 시 Secrets에 값을 넣으세요.
- 비공개 사진이나 개인정보를 공개 GitHub 저장소에 올리지 마세요.
- `Secret key`나 실제 비밀번호를 직접 소스 코드에 추가해 GitHub에 커밋하지 마세요.

## 6. 폴더 구조

```text
date-invitation/
├── app.py                      # 전체 화면 흐름, Streamlit UI
├── config.py                   # 문구/코스/시간 설정
├── requirements.txt
├── supabase_setup.sql          # Supabase 테이블 생성 쿼리
├── .streamlit/
│   ├── config.toml             # 웹 테마
│   └── secrets.toml.example    # 비밀정보 입력 예시
├── styles/
│   └── style.css               # 전체 레이아웃/애니메이션
├── components/
│   ├── bridge.py               # Streamlit 커스텀 컴포넌트 연결
│   ├── envelope/index.html     # 봉투 열기
│   ├── message/index.html      # 타이핑 메시지
│   └── proposal/index.html     # 도망가는 거절 버튼
├── utils/database.py           # Supabase / SQLite 저장
├── tests/                      # 저장 로직 단위 테스트
└── .gitignore
```

## 문제 해결

- **비밀번호가 틀림:** 초기 비밀번호는 `020907`, 변경 시 `INVITATION_PASSWORD` 설정을 확인하세요.
- **거절 버튼이 작동하지 않음:** 브라우저의 JavaScript가 켜져 있는지 확인하고 새로고침하세요. 마우스를 가까이 가져가거나 모바일에서 터치해보세요.
- **Supabase 401/403:** `SUPABASE_URL`, `SUPABASE_SECRET_KEY` 설정을 확인하세요. 신형 `sb_secret_` 키는 서버에서 `apikey` 헤더로 전달됩니다.
- **Supabase 404:** `supabase_setup.sql`을 실행하고 `date_invitations` 테이블이 생성되었는지 확인하세요.
- **로컬 SQLite 데이터가 사라짐:** `local_data/date_invitations.sqlite3`는 로컬 컴퓨터 파일입니다. Cloud에서는 Supabase를 사용하세요.
- **배포 화면이 깨짐:** `requirements.txt`가 업로드되었는지, `components/*/index.html`까지 포함했는지 확인하세요.

## 실행 전 점검

```bash
python -m unittest discover -s tests -v
```

Streamlit Community Cloud 공식 가이드: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
