압축을 푼 `math-ai-tutor-2022` 폴더를 **내 GitHub 저장소**로 만듭니다. 이렇게 해 두면 실습하며 고친 내용이 기록으로 남고, 집이나 다른 PC 에서 이어서 할 수 있고, 8장에서 Hugging Face 에 배포할 때도 이 저장소를 그대로 씁니다.

## 이 장에서 배울 것

- GitHub 에 **폴더와 같은 이름**의 빈 저장소 만들기
- `git init` → `add` → `commit` → `push`
- `.gitignore` 가 막아 주는 것 (예시 데이터, 명단, 키)
- 내 작업 기록 `PROJECT_STATUS.md` 쓰기

## 따라 하기

### 1단계. GitHub 에 빈 저장소 만들기

1. github.com 로그인 → 오른쪽 위 **+** → **New repository**.
2. Repository name: **`math-ai-tutor-2022`** (폴더 이름과 똑같이).
3. 공개 범위: Public 또는 Private. 코드만 올라가므로 어느 쪽이든 됩니다. 8장에서 Hugging Face 에 배포할 때도 상관없습니다.
4. **Add a README file 등은 체크하지 않습니다.** 빈 저장소여야 첫 push 가 깔끔합니다.
5. **Create repository**.

### 2단계. git 처음 설정 (PC 에서 한 번만)

```powershell
git config --global user.name  "〈이름〉"
git config --global user.email "〈GitHub 에 등록한 이메일〉"
git config --global core.quotepath false      # 한글 파일 이름이 \354\240… 로 보이지 않게
```

### 3단계. 저장소 만들고 올리기

```powershell
git init
git add .
git commit -m "실습 시작"
git branch -M main
git remote add origin https://github.com/〈아이디〉/math-ai-tutor-2022.git
git push -u origin main
```

처음 `push` 할 때 GitHub 로그인 창이 뜨면 브라우저로 로그인합니다.

## 화면·결과

```
Initialized empty Git repository in D:/연수/math-ai-tutor-2022/.git/
warning: in the working copy of '.env.example', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'AGENTS.md', LF will be replaced by CRLF the next time Git touches it
…
[main (root-commit) 8ea2a55] 실습 시작
 110 files changed, …
```

- `LF will be replaced by CRLF` 경고는 Windows 와 다른 운영체제의 줄바꿈 표기 차이를 git 이 알아서 맞춘다는 안내입니다. **무시해도 됩니다.**
- 압축파일에는 파일이 170개 있었는데 **올라가는 것은 112개**입니다. 나머지는 `.gitignore` 가 막았습니다(아래 설명).
- 커밋 번호(`8ea2a55`)는 사람마다 다릅니다.

push 가 끝나면 브라우저에서 `https://github.com/〈아이디〉/math-ai-tutor-2022` 를 열어 파일이 보이는지 확인합니다.

## 핵심 코드: .gitignore

```gitignore
# ── 학생 개인정보·원본 데이터·비밀값은 절대 올리지 않습니다 ──
data/
#   실습 예시 데이터 (scripts/make_practice_data.py 로 다시 만듦. .gitignore 는 줄 끝 주석을 못 쓰므로 윗줄에 적음)
practice_data/
*.csv
!configs/*.csv
*.jsonl
load_failed.jsonl
.env
.env.*
!.env.example
!practice/.env.example
…
# ── 파이썬 ──
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
```

어느 줄이 어떤 파일을 막는지는 이 명령으로 확인합니다.

```powershell
git check-ignore -v practice_data\demo_school\db.json
```

```
.gitignore:4:practice_data/	practice_data/demo_school/db.json
```

## 핵심 설명

- **`practice_data/` 는 올리지 않습니다.** 예시 데이터와 가상 학교는 `python scripts\make_demo_school.py` 한 줄로 언제든 똑같이 다시 만들 수 있습니다(시드 고정). 다른 PC 에서 이어 할 때는 clone 한 뒤 이 명령을 실행하면 됩니다.
- **`*.csv` 와 `*.jsonl` 은 일단 모두 막습니다.** 8장에서 만드는 학생 명단(CSV)과, 7장에서 만드는 실제 AI Hub 문항(JSONL)이 실수로 올라가지 않게 하기 위해서입니다. 올려야 하는 단원 대응표(`configs/*.csv`)만 `!` 줄로 다시 엽니다. "기본은 막고 필요한 것만 연다"가 실수를 줄입니다.
- **`.env` 는 막고 `.env.example` 은 엽니다.** `.env.example` 에는 환경변수 **이름**만 있고 값이 없습니다(01-5). 이 앱은 키를 파일에 쓰지 않고 PowerShell 창이나 Hugging Face Secret 에만 둡니다.
- **`.venv/` 도 막습니다.** 가상환경은 PC 마다 새로 만드는 것이라 올릴 필요가 없습니다.

### 올리기 전 습관

```powershell
git status --short
```

목록에 `data\`, `*.csv`, `*.jsonl`, `.env` 가 보이면 **멈추고** 확인합니다. 아무것도 이상하지 않으면 올립니다.

### 내 작업 기록: PROJECT_STATUS.md

압축파일에는 빈 틀의 `PROJECT_STATUS.md` 가 들어 있습니다. 작업할 때마다 "무엇을 했고, 어떤 파일을 바꿨고, 다음에 무엇을 할지"를 적습니다.

```markdown
## 2. 한 일 (날짜 · 내용 · 바꾼 파일)
| 날짜 | 내용 | 파일 |
|---|---|---|
| | 체험 모드로 화면 둘러보기 | - |
```

며칠 뒤의 나, 함께 일하는 동료, AI 코딩 도우미가 이 파일 하나만 읽고 이어서 일할 수 있게 하는 것이 목적입니다. 1권의 앱도 이 방식으로 만들었습니다(1권 01-4).

### 다음부터 올리는 방법

```powershell
git add -A
git commit -m "〈무엇을 했는지 한 줄〉"
git push
```

## 직접 해 보기

1. `PROJECT_STATUS.md` 의 "1. 지금 상태"에 테스트 결과(`Ran 490 tests … OK`)와 오늘 날짜를 적고, 위의 세 줄로 올려 봅니다.
2. GitHub 저장소 화면에서 `practice_data` 폴더가 **없는** 것을 확인합니다.
3. 집 PC 에서 이어 하려면:

```powershell
git clone https://github.com/〈아이디〉/math-ai-tutor-2022.git
cd math-ai-tutor-2022
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip   # 옛 pip 는 한글 주석 때문에 설치가 멈춤 (01-3)
pip install -r requirements.txt
pip install pillow pdfplumber
python scripts\make_demo_school.py        # practice_data 다시 만들기
```

## 1권에서 더 보기

- 1권 01-4 저장소 받기와 폴더 구조(.gitignore, PROJECT_STATUS.md, AGENTS.md)
