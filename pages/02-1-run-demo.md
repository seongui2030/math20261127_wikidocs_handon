## 이 장에서 배울 것

- `scripts\demo.ps1` 한 줄로 체험 모드 켜기
- 계정 고르기 화면: 관리자·담임·학생
- 역할 바꾸기와 끝내기
- 체험 기록은 메모리에만 남는다는 것

## 따라 하기 (압축 풀기부터 체험 모드까지)

01장을 이미 했다면 마지막 줄만 실행합니다.

```powershell
Expand-Archive "$env:USERPROFILE\Downloads\math-ai-tutor-2022.zip" -DestinationPath D:\연수
cd D:\연수\math-ai-tutor-2022
python -m venv .venv                                       # 이 실습 전용 패키지 상자 (01-3)
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip   # 옛 pip 는 한글 주석 때문에 설치가 멈춤 (01-3)
pip install -r requirements.txt
python -m unittest discover -s tests                       # 마지막 줄: Ran 490 tests ... OK
powershell -ExecutionPolicy Bypass -File scripts\demo.ps1
```

이어서 브라우저로 http://localhost:7860 을 엽니다.

## 화면·결과

터미널에는 이렇게 나옵니다.

```
체험 모드: http://localhost:7860  (끝내려면 Ctrl+C)
[체험 모드] 가상 학교로 시작합니다. 기록은 메모리에만 남아요. http://localhost:7860/login
INFO:     Started server process [41400]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:7860 (Press CTRL+C to quit)
INFO:     127.0.0.1:57621 - "GET / HTTP/1.1" 303 See Other
INFO:     127.0.0.1:57621 - "GET /login HTTP/1.1" 200 OK
```

- `Uvicorn running on …` 이 나오면 서버가 켜진 것입니다.
- 그 아래 `GET … 200 OK` 같은 줄은 브라우저가 화면을 요청할 때마다 하나씩 생깁니다. 정상입니다.
- `GET /favicon.ico … 404 Not Found` 는 브라우저가 탭 아이콘을 찾다 없어서 나는 줄로, 동작과 상관없습니다.

브라우저에는 계정 고르기 화면이 나옵니다.

![계정 고르기 화면](../assets/02-login.png)

- **관리자** 1명, **담임** 3명, **학생**은 반마다 접혀 있습니다(▶ 를 누르면 펼쳐짐).
- 이름을 누르면 그 사람으로 들어갑니다. 학생은 풀이 화면(`/app`), 담임은 학급 현황(`/teacher`), 관리자는 관리자 화면(`/admin`)으로 바로 갑니다.
- 화면 아래 "실제 운영에서는 이 화면 대신 구글 로그인을 씁니다"의 운영 방법은 이 책 8장(1권 10장)에 있습니다.

### 역할 바꾸기

화면 오른쪽 위의 **로그아웃**을 누르면 계정 고르기 화면으로 돌아옵니다. 다른 이름을 누르면 그 사람으로 바뀝니다.

### 끝내기

PowerShell 창에서 `Ctrl+C` 를 누릅니다.

```
체험 모드를 끝냈습니다. 운영 작업(06 적재 등)은 새 PowerShell 창에서 하세요.
```

다시 켜면 가상 학교는 **처음 상태**로 돌아갑니다. 체험 중에 푼 문제, 바꾼 설정, 적은 메모는 메모리에만 남기 때문입니다. 연수에서 여러 번 반복해도 됩니다.

## 핵심 코드

### `scripts\demo.ps1`

```powershell
param([int]$Port = 7860)

$here = Split-Path -Parent $PSScriptRoot
Set-Location $here

if (-not (Test-Path "practice_data\demo_school\db.json")) {
    Write-Host "가상 학교를 만듭니다 (처음 한 번, 몇 초)..."
    python scripts\make_demo_school.py
    if ($LASTEXITCODE -ne 0) { Write-Host "가상 학교 만들기 실패. 위 메시지를 확인하세요."; exit 1 }
}

foreach ($n in "SUPABASE_URL", "SUPABASE_SERVICE_KEY", "SUPABASE_PUBLISHABLE_KEY") {
    Remove-Item "Env:$n" -ErrorAction SilentlyContinue
}
$env:DEMO = "on"
$env:PORT = "$Port"
Write-Host "체험 모드: http://localhost:$Port  (끝내려면 Ctrl+C)"
try {
    python -m app.server
} finally {
    Remove-Item Env:DEMO -ErrorAction SilentlyContinue      # 끝나면 이 창의 체험 표시도 지움
    Write-Host "체험 모드를 끝냈습니다. 운영 작업(06 적재 등)은 새 PowerShell 창에서 하세요."
}
```

**핵심 설명**

- **가상 학교가 없으면 먼저 만듭니다.** `practice_data` 는 GitHub 에 올라가지 않으므로(01-4), 새로 clone 한 PC 에서도 이 스크립트 하나로 시작할 수 있습니다.
- **운영 Supabase 변수를 이 창에서만 뺍니다.** 체험 모드는 운영 키가 있는 창에서는 켜지지 않게 막혀 있습니다(02-5 안전장치). Windows 설정이나 다른 창에는 영향이 없습니다.
- **`DEMO=on` 한 줄로 같은 앱이 체험 모드가 됩니다.** 실행하는 것은 운영 서버와 똑같은 `python -m app.server` 입니다. 그래서 체험 화면이 곧 실제 학생·교사가 보는 화면입니다.
- **`try … finally`** 는 `Ctrl+C` 로 끝내도 `DEMO` 표시를 지워, 같은 창에서 다른 작업을 할 때 헷갈리지 않게 합니다.
- **`-Port`** 로 포트를 바꿀 수 있습니다. 7860 을 다른 프로그램이 쓰고 있으면 `scripts\demo.ps1 -Port 7861` 로 실행하고 http://localhost:7861 을 엽니다. 이때 터미널 둘째 줄 `[체험 모드] … http://localhost:7860/login` 은 포트를 바꿔도 7860 으로 나옵니다(안내 문구만 그렇고 서버는 7861 에서 동작). 첫 줄 `체험 모드: http://localhost:7861` 의 주소를 엽니다.

### 이름을 누르면: 체험 로그인

`app/demo.py` 의 계정 고르기 처리입니다.

```python
    async def pick(request: Request):
        user = _session(database, request.query_params.get("email", ""))
        if not user:
            return _page('<h1>들어갈 수 없는 계정이에요</h1><p><a href="/login">계정 다시 고르기</a></p>', 403)
        resp = RedirectResponse("/app" if user["role"] == "student" else ("/admin" if user["role"] == "admin" else "/teacher"),
                                status_code=303)
        resp.set_cookie(auth.SESSION_COOKIE, auth.sign(user, cfg.secret, auth.SESSION_TTL), max_age=auth.SESSION_TTL,
                        httponly=True, samesite="lax", secure=cfg.secure_cookie, path="/")
        return resp
```

**핵심 설명**

- 실제 운영에서는 구글 로그인을 마친 뒤 서버가 **서명된 쿠키**를 줍니다. 체험 모드는 구글 단계만 건너뛰고, **똑같은 서명 쿠키**를 줍니다(`auth.sign`). 그래서 로그인 뒤의 모든 화면, 역할 확인, 보호 경로는 운영과 똑같이 동작합니다.
- 명단에 없거나 비활성인 계정은 들어갈 수 없습니다(403). 운영의 허용 명단 규칙과 같습니다.

## 직접 해 보기

1. 학생 "1학년 1반 1번"으로 들어갔다가 로그아웃하고, 같은 반 담임으로 들어가 봅니다.
2. 주소창에 `http://localhost:7860/admin` 을 직접 쳐 봅니다. 학생으로 들어간 상태라면 "권한이 없어요"가 나옵니다. 역할 확인이 실제로 동작하는 것입니다.
3. 서버를 껐다 켠 뒤 같은 학생으로 들어가, 앞에서 푼 기록이 사라진 것을 확인합니다.

## 1권에서 더 보기

- 1권 02-3 test 환경과 production 환경, 10-1 구글 OAuth 와 세션 쿠키
