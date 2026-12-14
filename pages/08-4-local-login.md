## 08-4. 내 PC 에서 로그인 시험

Space 에 올리기 전에 **내 PC 에서** 진짜 구글 로그인을 해 봅니다. 여기서 되면 Space 에서도 주소만 바꾸면 됩니다. 반대로 여기서 안 되는 문제는 Space 에서도 똑같이 생기고, 원인 찾기는 훨씬 어려워집니다.

### 이 장에서 배울 것

- 로그인 없이 문항·카드부터 확인하기(`python -m app.main`)
- 운영 창을 따로 열고 환경변수 넣기
- `python -m app.server` 로 진짜 로그인까지 시험하기
- 자주 나는 오류와 해결

### 1. 먼저 카드부터: 로그인 없는 시험 모드

로그인 설정과 문항 문제를 섞어서 고민하지 않도록, 먼저 **문항만** 확인합니다. 7장에서 고른 중1 단원 파일로 앱을 띄웁니다.

```powershell
cd D:\연수\math-ai-tutor-2022
.venv\Scripts\Activate.ps1
$env:DATA_SOURCE = "local"
$env:LOCAL_QUESTIONS = "data\aihub_m\load_m1\aihub_A_fixed.jsonl,data\aihub_m\load_m1\aihub_B_m1.jsonl"
python -m app.main
```

- `LOCAL_QUESTIONS` 에는 파일을 쉼표로 여러 개 줄 수 있습니다. A 와 B 를 함께 주면 카드가 A+B 를 합친 수로 열립니다.
- `python -m app.main` 은 **로그인 없는 교사 시험 모드**입니다. 검수 전(draft) 문항도 모두 보입니다. 화면에 나오는 주소(예: `http://127.0.0.1:7860`)를 엽니다.

**들어가기**를 누르면 영역 카드가 나옵니다. 중1 단원만 넣었으므로 "중학교 복습" 하나만 보입니다.

![영역 카드](../assets/08-local-area.png)

"중학교 복습"을 누르면 고른 13개 단원 카드가 나옵니다. 카드의 하·중·상 수는 7장 `pick_units.py` 가 보여 준 수와 같습니다.

![중1 단원 카드](../assets/08-local-cards.png)

- 고르지 않은 단원(예: 중2·중3)은 카드가 아예 없습니다. 7-3 의 `card_visibility` 가 문항이 10개 미만인 단원을 숨기기 때문입니다.
- 그림 문항은 내 PC 에서 `data\aihub_normalized\figures\` 폴더를 찾습니다(`app/images.py` 의 `LOCAL_MAP`). 7장에서 그림을 다른 폴더에 잘랐다면 그 폴더로 복사해야 그림이 보입니다.

```powershell
New-Item -ItemType Directory -Force data\aihub_normalized\figures | Out-Null
Copy-Item data\aihub_m\figures_m1\*.png data\aihub_normalized\figures\
```

확인이 끝나면 `Ctrl+C` 로 끕니다.

### 2. 운영 창 열기

**새 PowerShell 창**을 엽니다. 체험 모드를 띄웠던 창과 나눠 씁니다. 운영 키가 든 창에서 `DEMO=on` 이 켜지면 앱이 실행을 거부합니다(01-5).

```powershell
cd D:\연수\math-ai-tutor-2022
.venv\Scripts\Activate.ps1
$env:SUPABASE_URL = "https://〈프로젝트〉.supabase.co"
$env:SUPABASE_PUBLISHABLE_KEY = "〈publishable 키〉"
$env:SUPABASE_SERVICE_KEY = "〈secret 키〉"
$env:APP_SECRET = "〈24자 이상 무작위〉"
$env:BASE_URL = "http://localhost:7860"
$env:DATA_SOURCE = "local"
$env:LOCAL_QUESTIONS = "data\aihub_m\load_m1\aihub_A_fixed.jsonl,data\aihub_m\load_m1\aihub_B_m1.jsonl"
$env:STUDENT_POOL = "draft"
python -m app.server
```

| 이름 | 왜 필요한가 |
|---|---|
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` | 로그인 시작·code 교환(08-3) |
| `SUPABASE_SERVICE_KEY` | 명단·역할 확인, 풀이 기록 저장 |
| `APP_SECRET` | 로그인 쿠키 서명(08-3). 24자 이상 |
| `BASE_URL` | 로그인 뒤 돌아올 주소. Supabase Redirect URLs 와 같아야 함 |
| `DATA_SOURCE=local` | 문항은 아직 DB 에 없으므로 파일에서 읽음(08-5 뒤에는 `supabase`) |
| `STUDENT_POOL=draft` | 학생 계정에도 검수 전 문항을 보여 줌(08-5) |

`APP_SECRET` 은 아래 명령으로 만듭니다. 결과를 복사해 넣고, 어디에도 저장하지 않습니다. Space 에는 **다른 값**을 새로 만들어 넣습니다.

```powershell
python -c "import secrets; print(secrets.token_urlsafe(40))"
```

40바이트를 base64 로 바꾼 54자짜리 문자열이 나옵니다.

#### 빠뜨리면

서버는 시작하기 전에 필요한 값부터 확인합니다(`app/auth.py`).

```python
    def problems(self) -> list[str]:
        out = []
        if not self.supabase_url:
            out.append("SUPABASE_URL")
        if not self.service_key:
            out.append("SUPABASE_SERVICE_KEY")
        if len(self.secret) < 24:
            out.append("APP_SECRET (24자 이상의 임의 문자열)")
        return out
```

`app/server.py` 의 `create_app()` 이 이 목록이 비어 있지 않으면 바로 멈춥니다. 아무것도 넣지 않고 실행하면 다음과 같습니다.

```
[중단] 환경변수가 필요합니다: SUPABASE_URL, SUPABASE_SERVICE_KEY, APP_SECRET (24자 이상의 임의 문자열)
```

`APP_SECRET` 을 짧게 넣으면 그 이름만 나옵니다.

```
[중단] 환경변수가 필요합니다: APP_SECRET (24자 이상의 임의 문자열)
```

`SUPABASE_PUBLISHABLE_KEY` 는 이 목록에 없습니다. 비어 있으면 secret 키로 로그인 API 를 부르는데, 그래도 동작은 하지만 publishable 키를 넣는 것이 원칙입니다(키가 하는 일을 나누기 위해).

### 3. 로그인해 보기

`Uvicorn running on http://127.0.0.1:7860` 이 나오면 브라우저로 **http://localhost:7860** 을 엽니다.

1. 로그인 화면(08-3 그림)에서 **Google로 로그인**
2. 구글 계정 고르기 → (처음이면) 앱 이름과 함께 동의 화면
3. 관리자 계정이면 `/app` 의 영역 카드와 위쪽 🛠️ `관리자`·📊 `통계` 링크가 보임
4. 로그아웃(`/logout`) 뒤 시험용 학생 계정으로 다시 로그인 → 학생 화면에도 카드가 보이면 성공

로그인한 뒤에는 Supabase → **Authentication → Users** 에 내 계정이 생기고, **Table Editor → profiles** 에 역할이 `admin` 인 줄이 생깁니다.

#### 왜 localhost 인가

`BASE_URL` 이 `http://localhost:7860` 인데 `http://127.0.0.1:7860` 으로 열면, 로그인 쿠키가 다른 주소에 저장되어 돌아왔을 때 찾지 못합니다. 그래서 서버가 알아서 정식 주소로 돌려보냅니다(`app/server.py` 의 `wrong_host`).

```python
    def wrong_host(request: Request):
        """내 PC 에서 localhost 대신 127.0.0.1 로(또는 반대로) 접속하면 쿠키가 갈라져 로그인이 깨진다 -> 정식 주소로 돌려보냄.
        배포(https 도메인) 환경에서는 프록시 때문에 Host 가 달라 보일 수 있으므로 이 처리를 하지 않는다."""
        h = (request.headers.get("host") or "").split(":")[0]
        if base_name in LOCAL and h in LOCAL and h != base_name:
            return RedirectResponse(cfg.base_url + request.url.path, status_code=303)
        return None
```

가짜 주소로 띄워 확인해 보면 이렇게 동작합니다.

```
healthz: ok
/app -> (303, '/login')                                  로그인 안 했으면 로그인 화면으로
127.0.0.1 /login -> (303, 'http://localhost:7862/login')  127.0.0.1 로 열면 localhost 로
```

### 4. 자주 나는 오류

| 화면·서버 창 | 원인 | 해결 |
|---|---|---|
| "허용 명단에 없는 계정이거나…" + `사유=provider_error:…` | 명단에 그 gmail 이 없음, 또는 명단 올리기 전에 로그인 | 08-2 로 명단 확인 후 다시 로그인 |
| "로그인 시간이 지났거나…" + `사유=pkce_cookie_missing` | 시작한 주소와 돌아온 주소가 다름 | Supabase Redirect URLs 와 `BASE_URL` 을 글자까지 맞춤 |
| 로그인 뒤 `localhost:3000` 같은 엉뚱한 주소로 감 | Redirect URLs 에 주소가 없어 Site URL 로 보냄 | Redirect URLs 에 `http://localhost:7860/auth/callback` 추가 |
| 구글 화면에 `redirect_uri_mismatch` | Google Cloud 에 Supabase 주소가 아닌 다른 주소를 등록 | 08-3 표의 ① 주소로 고침 |
| 학생 계정에 "공개된 문제가 없어요" | 문항이 모두 draft | `STUDENT_POOL=draft` 확인 |
| 서버 창에 `[조회 실패] 표=question_flags` | SQL 008 을 실행하지 않음 | 08-1 의 008 실행(그 전에도 앱은 동작) |

서버 창의 `[로그인 거절]` 줄에는 이메일이 남지 않습니다. 화면을 함께 보며 원인을 찾아도 됩니다.

### 실습

1. `$env:APP_SECRET = "short"` 로 바꿔 서버를 띄워 보고, `[중단]` 메시지를 확인하세요.
2. 로그인한 상태에서 주소를 `http://127.0.0.1:7860/app` 으로 바꿔 열어 보고, 어디로 가는지 확인하세요.
3. 시험용 학생 계정으로 문제를 하나 풀고, Supabase **Table Editor → answer_log** 에 한 줄이 생겼는지 보세요.

### 1권에서 더 보기

- 1권 11-1 로컬 실행: python -m app.main
- 1권 11-2 로컬 서버로 로그인까지 시험하기
- 1권 10-2 서버와 보호 경로
