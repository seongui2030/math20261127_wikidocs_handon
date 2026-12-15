연수 진행자에게 받은 `math-ai-tutor-2022.zip` 을 풀고 VS Code 로 엽니다. 이 단계에서 폴더 위치를 잘못 잡으면 뒤에서 계속 헷갈리므로, 이 책은 **PowerShell 의 `Expand-Archive` 명령으로 푸는 방법**을 씁니다.

## 이 장에서 배울 것

- `Expand-Archive` 로 압축 풀기 (반드시 이 명령으로)
- 탐색기 '압축 풀기'를 쓰면 생기는 폴더 겹침, 다른 git 저장소 안에 풀지 않기
- VS Code 로 폴더 열기와 터미널 열기
- 압축파일 안에 무엇이 들어 있나

## 따라 하기 (압축 풀기부터 체험 모드까지)

이 장과 다음 장, 02장 첫 쪽에서 할 일을 한 상자에 모았습니다. 처음에는 한 줄씩 실행하며 결과를 확인하고, 두 번째부터는 상자를 통째로 붙여 넣어도 됩니다.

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

이 쪽에서는 앞의 두 줄만 합니다.

### 1단계. PowerShell 열기

시작 메뉴에서 **Windows PowerShell** 을 엽니다. 압축파일이 `내려받기(Downloads)` 폴더에 있다고 가정합니다. 다른 곳에 있다면 첫 줄의 경로를 바꿉니다.

### 2단계. 압축 풀기

```powershell
Expand-Archive "$env:USERPROFILE\Downloads\math-ai-tutor-2022.zip" -DestinationPath D:\연수
```

- `$env:USERPROFILE` 은 `C:\Users\〈내 사용자 이름〉` 을 뜻합니다. 그래서 첫 경로는 내 내려받기 폴더의 zip 입니다.
- `-DestinationPath D:\연수` 는 풀 곳입니다. `D:\연수` 폴더가 없으면 새로 만듭니다. D 드라이브가 없는 PC 는 `C:\연수` 로 바꿉니다.
- 아무 메시지 없이 다음 줄로 넘어가면 성공입니다.

### 3단계. 폴더 확인

```powershell
cd D:\연수\math-ai-tutor-2022
Get-ChildItem -Force | Select-Object Mode, Name
```

## 화면·결과

```
Mode   Name
----   ----
d----- .claude
d----- app
d----- assets
d----- configs
d----- db
d----- docs
d----- practice_data
d----- scripts
d----- tests
d----- tools
-a---- .dockerignore
-a---- .env.example
-a---- .gitignore
-a---- AGENTS.md
-a---- Dockerfile
-a---- PROJECT_STATUS.md
-a---- README.md
-a---- requirements.txt
```

`D:\연수` 안에는 `math-ai-tutor-2022` 폴더 **하나만** 생깁니다. 그 안에 파일 156개, 약 7 MB 가 들어 있습니다.

| 폴더·파일 | 무엇 | 나오는 장 |
|---|---|---|
| `app\` | 앱 코드: 서버·풀이 화면·채점 엔진·대시보드·통계·체험 모드 | 2~5장 |
| `scripts\` | 데이터 처리(04·21·22·06…), 예시 데이터·가상 학교 생성, `demo.ps1` | 2·6장 |
| `practice_data\` | 예시 데이터, 정규화 결과, 그림, 가상 학교 | 2·6장 |
| `db\` | Supabase SQL 001~011 | 8장 |
| `configs\` | 영역·단원, 성취기준 → 단원 대응표 | 6·7장 |
| `tests\` | 자체 테스트 | 01-3 |
| `docs\` | 각자 Supabase·구글 설정 따라 하기 | 8장 |
| `README.md` | 이 실습 저장소 안내 | 이 쪽 |
| `.env.example` | 환경변수 이름 목록(값 없음) | 01-5 |
| `PROJECT_STATUS.md` | 내 작업 기록을 적을 빈 틀 | 01-4 |

### 같은 곳에 다시 풀면

```
Expand-Archive : '…\math-ai-tutor-2022\.claude\skills\report-triage\SKILL.md' 파일이 이미 있으므로 …
… 기존 디렉터리 … 콘텐츠를 덮어쓰려는 경우 -Force 매개 변수를 사용하십시오.
```

이미 풀어 둔 곳에 다시 풀면 이 오류가 납니다. 처음부터 다시 시작하려면 둘 중 하나를 합니다.

```powershell
Remove-Item -Recurse -Force D:\연수\math-ai-tutor-2022              # 지우고 다시 풀기
Expand-Archive "$env:USERPROFILE\Downloads\math-ai-tutor-2022.zip" -DestinationPath D:\연수 -Force   # 덮어쓰기
```

`-Force` 로 덮어쓰면 압축파일에 있던 파일만 원래대로 돌아가고, 내가 새로 만든 파일은 남습니다. 깨끗하게 다시 하려면 지우고 푸는 쪽이 확실합니다.

## 4단계. VS Code 로 열기

1. VS Code → **파일 → 폴더 열기** → `D:\연수\math-ai-tutor-2022` 를 고릅니다.
2. "이 폴더의 작성자를 신뢰합니까?" 창이 뜨면 **예, 작성자를 신뢰합니다** 를 누릅니다.
3. 메뉴 **터미널 → 새 터미널**(또는 `` Ctrl+` ``)로 터미널을 엽니다. 아래쪽에 `PS D:\연수\math-ai-tutor-2022>` 가 보이면 준비가 끝났습니다.

이후 이 책의 명령은 **이 터미널**에서 실행합니다.

## 핵심 설명

### 왜 탐색기 '압축 풀기'를 쓰지 않나

탐색기에서 zip 을 오른쪽 클릭 → **압축 풀기** 를 하면, 압축파일 이름으로 폴더를 하나 더 만들고 그 안에 풉니다. 압축파일 안에 이미 `math-ai-tutor-2022` 폴더가 들어 있으므로 결과가 이렇게 됩니다.

```
math-ai-tutor-2022\               ← 탐색기가 만든 폴더
└─ math-ai-tutor-2022\            ← 진짜 저장소 폴더
    ├─ app\ …
```

이 상태에서 바깥 폴더를 VS Code 로 열면 명령이 파일을 찾지 못합니다(`scripts\demo.ps1` 이 없다는 오류 등). `Expand-Archive` 는 폴더를 한 겹만 만들어 이런 혼동이 없습니다. 이미 탐색기로 풀었다면 **안쪽 폴더**를 열면 됩니다.

### 다른 git 저장소 안에 풀지 않기

이미 git 저장소인 폴더(예: 다른 프로젝트 폴더) **안**에 풀면, 그 안에서 실행하는 `git` 명령이 바깥 저장소에 대해 동작합니다. 01-4 에서 내 저장소를 만들 때 엉뚱한 저장소에 파일이 올라갈 수 있습니다. `D:\연수` 처럼 아무것도 없는 폴더에 풀기를 권합니다.

### 압축파일은 어떻게 만들어졌나

압축파일은 원본 저장소의 `scripts/make_practice_zip.py` 가 만듭니다. 만들 때 두 가지를 지킵니다.

```python
    넣는 것
        앱 코드 app/ · scripts/ · db/ · configs/ · tests/ · assets/, Dockerfile, requirements.txt, AGENTS.md, .gitignore 등
        practice/ 의 연수생용 파일(README.md, PROJECT_STATUS.md, .env.example, docs/연수_Supabase_구글_설정.md)을 맨 위 위치로
        practice_data/ : 예시 데이터(AI Hub 와 같은 구조)·정규화·보정 결과·그림·가상 학교(make_demo_school.py 로 새로 만듦)
    빼는 것
        data/(실제 문항), 손 보정 묶음(tools/review 의 문항 글이 든 파일), 학교 운영 문서(docs/, PROJECT_STATUS.md, DEPLOY.md),
        사진·안내물, 이 스크립트와 그 테스트(만드는 사람용 도구)
    검사 (하나라도 걸리면 압축파일을 만들지 않음)
        Supabase secret·publishable 키, JWT, Hugging Face 토큰, 실제 Supabase 프로젝트 주소 모양,
        이 PC 의 git 이름·이메일, GitHub·Space 원격 주소의 아이디 (스크립트에 적지 않고 실행할 때 읽음)
```

- 앱 코드는 실제 학교에서 쓰는 것과 **같은 코드**입니다. 그래서 8장에서 그대로 배포할 수 있습니다.
- 실제 문항, 학생 명단, 키, 만든 사람의 개인정보는 들어 있지 않습니다. 압축파일을 만들 때마다 자동으로 검사하고, 걸리면 압축파일을 만들지 않습니다.

## 직접 해 보기

1. 일부러 탐색기의 '압축 풀기'로 다른 곳(예: 바탕 화면)에 풀어 보고, 폴더가 두 겹이 되는 것을 확인합니다. 확인한 뒤 그 폴더는 지웁니다.
2. `README.md` 를 VS Code 에서 열고 `Ctrl+Shift+V` 로 미리 보기를 엽니다. 이 책의 1~4장 요약이 들어 있습니다.

## 1권에서 더 보기

- 1권 01-2 개발 도구 설치, 01-4 저장소 받기와 폴더 구조
