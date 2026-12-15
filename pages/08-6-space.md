내 PC 의 앱은 PC 를 끄면 멈춥니다. Hugging Face Space 는 앱을 24시간 켜 두는 무료 서버입니다. 이 쪽에서는 Space 를 만들고, 변수와 비밀을 넣고, 코드를 보낸 뒤 학생 계정으로 확인합니다.

## 이 장에서 배울 것

- Space 만들기(Docker)와 공개 범위
- Variables 와 Secrets 에 넣을 것
- `deploy_hf.ps1` 로 코드 보내기, Logs 읽기
- `/healthz` 와 학생 계정으로 확인하기

## 1. Space 만들기

| 순서 | 고를 것 |
|---|---|
| 1 | huggingface.co 가입 → 오른쪽 위 **New Space** |
| 2 | 이름: 예) `math-tutor` |
| 3 | SDK: **Docker** → 템플릿 **Blank** |
| 4 | 하드웨어: **CPU basic**(무료) |
| 5 | 공개 범위: **Public** |

**Public 이어도 되나요?** 학생은 Hugging Face 계정이 없으므로 Private 이면 들어올 수 없습니다. Public 으로 공개되는 것은 **코드뿐**입니다. 명단·풀이 기록은 Supabase 에, 키는 Secrets 에만 있고, 문항도 앱이 시작할 때 DB 에서 읽어 오므로 Space 저장소에는 없습니다.

Space 주소는 `https://〈아이디〉-〈space이름〉.hf.space` 입니다(예: 아이디 `teacher-kim`, 이름 `math-tutor` → `https://teacher-kim-math-tutor.hf.space`).

## 2. Variables 와 Secrets

Space → **Settings → Variables and secrets** 에 넣습니다.

| 종류 | 이름 | 값 |
|---|---|---|
| **Secret** | `SUPABASE_SERVICE_KEY` | secret 키 |
| **Secret** | `APP_SECRET` | **새로 만든** 24자 이상 무작위(08-4 의 명령) |
| Variable | `SUPABASE_URL` | 프로젝트 주소 |
| Variable | `SUPABASE_PUBLISHABLE_KEY` | publishable 키 |
| Variable | `BASE_URL` | `https://〈아이디〉-〈space이름〉.hf.space` (끝에 `/` 없이) |
| Variable | `FIGURE_BASE_URL` | `https://〈프로젝트〉.supabase.co/storage/v1/object/public/figures` |
| Variable | `STUDENT_POOL` | `draft` (08-5 의 방법 A 일 때만. 방법 B 면 넣지 않음) |
| Variable | `SUPABASE_EBSI_COLUMNS` | `on` (SQL 005 의 그림 열 `figure_paths` 를 읽음, 08-5) |
| Secret (선택) | `ALLOWED_NETWORKS` | 학교 와이파이에서만 열리게 할 때 학교 공인 IP (09-5). 비우면 어디서나 열림 |

- **Secret** 은 넣은 뒤 다시 볼 수 없고, Space 를 복제(Duplicate)해도 따라가지 않습니다. Variable 은 Space 화면에 보일 수 있으니 공개되어도 되는 값만 넣습니다.
- `DEMO` 는 넣지 않습니다. 넣어도 운영 키가 있으면 안전장치가 실행을 막습니다.
- 값을 붙여 넣을 때 앞뒤 공백이나 줄바꿈이 섞이기 쉽습니다. `FIGURE_BASE_URL` 은 코드가 공백을 지우지만(08-5), 다른 값도 한 번 더 확인합니다.

### Supabase 주소 설정 바꾸기

Supabase → **Authentication → URL Configuration**:

- **Site URL**: `https://〈아이디〉-〈space이름〉.hf.space`
- **Redirect URLs** 에 추가: `https://〈아이디〉-〈space이름〉.hf.space/auth/callback`

`http://localhost:7860/auth/callback` 은 지우지 않고 그대로 둡니다. 내 PC 에서 계속 시험할 수 있습니다.

## 3. Dockerfile: Space 가 앱을 띄우는 방법

Space 는 저장소의 `Dockerfile` 대로 앱을 만듭니다.

```dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    HOST=0.0.0.0 PORT=7860 TUTOR_AUTH=on DATA_SOURCE=supabase

# 허깅페이스 Space 는 일반 사용자(uid 1000)로 실행합니다
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY --chown=user app ./app
COPY --chown=user configs ./configs

EXPOSE 7860
CMD ["python", "-m", "app.server"]
```

코드 설명

- `DATA_SOURCE=supabase` 가 기본입니다. Space 에서는 문항을 DB 에서 읽습니다. 그래서 08-5 의 적재를 먼저 해야 합니다.
- `HOST=0.0.0.0 PORT=7860` 은 Space 가 바깥 요청을 넘겨주는 주소입니다. 바꾸지 않습니다.
- **`app` 과 `configs` 폴더만** 복사합니다. `scripts`, `data`, `practice_data`, 명단 CSV 는 이미지에 들어가지 않습니다.
- 마지막 줄이 08-4 에서 내 PC 로 실행한 `python -m app.server` 와 같습니다. 내 PC 에서 되면 Space 에서도 됩니다.

## 4. 코드 보내기: deploy_hf.ps1

Hugging Face → **Settings → Access Tokens** 에서 **Write** 권한 토큰을 만듭니다(비밀번호 관리자에 저장).

```powershell
git branch --show-current                    # main 이어야 함 (아니면 git branch -M main)
git remote add space https://huggingface.co/spaces/〈아이디〉/〈space이름〉
git add . ; git commit -m "배포 준비"
powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1
```

처음 보낼 때 사용자 이름과 비밀번호를 묻습니다. 사용자 이름은 Hugging Face 아이디, **비밀번호 칸에는 토큰**을 넣습니다.

`scripts/deploy_hf.ps1` 의 핵심입니다.

```powershell
$dirty = git status --porcelain
if ($dirty) {
    Write-Host "There are uncommitted changes. Commit them first (git add . ; git commit -m ...)."
    $dirty
    exit 1
}
…
git checkout --orphan hf-deploy | Out-Null
git rm --cached -q -r --ignore-unmatch -- "*.png" "*.jpg" "*.jpeg" "*.gif" "*.ico" "*.zip"
git commit -q -m ("deploy " + (Get-Date -Format "yyyy-MM-dd HH:mm"))
git push $Remote hf-deploy:main --force
$code = $LASTEXITCODE

git checkout -f main | Out-Null
git branch -D hf-deploy | Out-Null
```

코드 설명

- **커밋하지 않은 변경이 있으면 멈춥니다.** 보낸 코드와 내 저장소의 기록이 항상 같게 하려는 것입니다.
- `--orphan` 으로 기록 없는 새 가지를 만들어 **지금 상태 한 장**만 보냅니다. Space 는 바이너리 파일(그림·zip)을 일반 git 으로 받지 않으므로, 그림 파일은 빼고 보냅니다. 앱 그림은 Storage 에서 읽으니 문제없습니다.
- `space` 원격에만 `--force` 로 보냅니다. **GitHub(`origin`)는 건드리지 않습니다.**
- 끝나면 `main` 으로 돌아오고 임시 가지를 지웁니다.
- 내 저장소의 `README.md` 가 Space 의 README 가 됩니다. 맨 위 `---` 사이의 몇 줄(`sdk: docker`, `app_port: 7860` 등)은 Space 가 앱을 어떻게 띄울지 읽는 **설정**이므로 지우지 않습니다(1권 12-4). 실습 압축파일 12-15 판의 README 에는 이 머리말이 들어 있습니다.

`git push` 는 GitHub 에, `deploy_hf.ps1` 은 Space 에 보냅니다. **GitHub 에 push 해도 앱은 바뀌지 않습니다.**

## 5. Logs 와 healthz

Space 화면 위쪽 **Logs** 를 엽니다. Build 가 끝나고 Container 에 다음 줄이 나오면 서버가 뜬 것입니다(첫 빌드는 몇 분 걸림).

```
INFO:     Uvicorn running on http://0.0.0.0:7860 (Press CTRL+C to quit)
```

브라우저에서 `https://〈아이디〉-〈space이름〉.hf.space/healthz` 를 엽니다.

```python
    async def healthz(request: Request):
        return PlainTextResponse("ok")
```

`ok` 한 단어가 나오면 서버가 살아 있는 것입니다. 로그인도, DB 도 거치지 않는 가장 단순한 확인입니다.

### Logs 에서 자주 보는 줄

| 줄 | 뜻 | 할 일 |
|---|---|---|
| `[중단] 환경변수가 필요합니다: …` | Secrets/Variables 이름이 틀리거나 빠짐 | 2절 표와 이름을 글자까지 비교 |
| `[로그인 거절] 사유=provider_error:…` | 명단에 없는 계정 | 08-2 |
| `[로그인 거절] 사유=pkce_cookie_missing` | `BASE_URL` 과 실제 주소가 다름, 또는 액자 화면에서 로그인 | `BASE_URL` 확인, 6절 |
| `[그림 실패] aihub/b/…: HTTPError …` (뒤에 Storage 응답과 주소) | 그 그림이 Storage 에 없음 | 08-5 `check_figs.py` |
| `[조회 실패] 표=…` | 그 표를 만드는 SQL 을 실행하지 않음 | 08-1 |

## 6. 학생처럼 들어가 보기

**Hugging Face 화면 안(액자)이 아니라** `https://〈아이디〉-〈space이름〉.hf.space` 를 주소창에 직접 입력해 엽니다. Space 화면 안에서는 브라우저가 로그인 쿠키를 막아 로그인이 되지 않습니다. 그래서 로그인 화면에 "로그인 화면이 안 열리면 주소창에 〈주소〉 를 직접 입력하세요"라는 안내가 있습니다(08-3 그림).

1. 관리자 계정으로 로그인 → 영역·단원 카드, 관리자(🛠️)·통계(📊) 링크 확인
2. 시험용 학생 계정으로 로그인 → 카드가 보이고 문제를 풀 수 있는지, 그림 문항에 그림이 나오는지
3. 휴대폰으로도 같은 주소를 열어 봄

여기까지 되면 08-2 의 **전체 명단**을 올리고, 학생들에게 주소를 안내합니다. 주소는 QR 코드로 만들어 교실에 붙이면 편합니다.

## 7. 배포한 뒤에 바꾸는 법

| 바꾼 것 | 할 일 |
|---|---|
| 코드 | 커밋 → `deploy_hf.ps1` (Space 가 다시 빌드) |
| 문항(06 적재·`--refresh`·공개 SQL) | Space → **Settings → Restart** (문항은 시작할 때 읽음) |
| 그림 | Storage 에 올리기만(재시작 불필요, 08-5) |
| 명단 | 08-2 다시 실행 또는 관리자 화면 학년도 전환(재시작 불필요) |
| Variables·Secrets | 저장하면 Space 가 자동으로 다시 시작 |

- 무료 Space 는 한동안 접속이 없으면 잠듭니다. 첫 학생이 열 때 깨어나는 데 시간이 조금 걸립니다.
- 운영하며 생기는 오류 신고 처리와 문항 고치기는 9장에서 다룹니다.

## 실습

1. `/healthz` 를 열어 `ok` 를 확인하고, Logs 에서 `Uvicorn running` 줄을 찾아 보세요.
2. 코드에서 아무 글자나 고치고 **커밋하지 않은 채** `deploy_hf.ps1` 을 실행해, 어떤 메시지로 멈추는지 확인하세요.
3. Space 화면 안(액자)에서 로그인을 눌렀을 때와 주소를 직접 열었을 때를 비교해 보세요.

## 1권에서 더 보기

- 1권 12-4 Hugging Face Space 만들기와 변수
- 1권 12-5 deploy_hf.ps1 로 배포하고 Logs 로 문제 찾기
