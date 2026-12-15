이 책에서 쓰는 명령을 실습 순서대로 모았습니다. **실행 위치**가 "저장소"인 명령은 `D:\연수\math-ai-tutor-2022` 폴더(VS Code 터미널)에서 실행합니다. 꺾쇠 `〈 〉` 는 자기 값으로 바꿉니다.

## 1. 시작하기 (1장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `Expand-Archive "$env:USERPROFILE\Downloads\math-ai-tutor-2022.zip" -DestinationPath D:\연수` | PowerShell | 압축파일 풀기 (폴더 하나: `D:\연수\math-ai-tutor-2022`) | 01-2 |
| `cd D:\연수\math-ai-tutor-2022` | PowerShell | 저장소 폴더로 이동 | 01-2 |
| `python -m venv .venv` | 저장소 | 이 실습 전용 가상환경 만들기 | 01-3 |
| `.\.venv\Scripts\Activate.ps1` | 저장소 | 가상환경 켜기 (줄 앞에 `(.venv)`) | 01-3 |
| `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` | PowerShell | 위 명령이 "스크립트를 실행할 수 없음"으로 막힐 때 | 01-3 |
| `python -m pip install --upgrade pip` | 저장소(가상환경 켠 뒤) | pip 를 최신으로(옛 pip 는 한글 주석에서 cp949 오류) | 01-3 |
| `pip install -r requirements.txt` | 저장소 | 앱 패키지 설치 | 01-3 |
| `pip install pillow pdfplumber` | 저장소 | 그림·PDF 도구 설치 | 01-3 |
| `python -m unittest discover -s tests` | 저장소 | 자체 테스트 (마지막 줄 `Ran 490 tests … OK`) | 01-3 |
| `git init` / `git add .` / `git commit -m "실습 시작"` | 저장소 | 내 저장소로 만들기 | 01-4 |
| `git branch -M main` | 저장소 | 기본 가지 이름을 main 으로 | 01-4 |
| `git remote add origin https://github.com/〈아이디〉/math-ai-tutor-2022.git` | 저장소 | GitHub 저장소 연결 | 01-4 |
| `git push -u origin main` | 저장소 | GitHub 에 올리기 | 01-4 |

## 2. 체험 모드 (2~5장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `powershell -ExecutionPolicy Bypass -File scripts\demo.ps1` | 저장소 | 체험 모드 실행 → http://localhost:7860 | 02-1 |
| `powershell -ExecutionPolicy Bypass -File scripts\demo.ps1 -Port 7861` | 저장소 | 다른 포트로 실행 | 02-1 |
| `python scripts\make_demo_school.py` | 저장소 | 가상 학교 다시 만들기 (예시 문항 + 3개월 기록) | 06-5 |
| `$env:DEMO = "on"` 다음 `python -m app.server` | 저장소 | demo.ps1 없이 체험 모드 실행 | 02-5 |
| `Ctrl+C` | 서버가 도는 창 | 서버 끄기 | 02-1 |

## 3. 데이터 실습: 예시 데이터 (6장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `python scripts\make_practice_data.py` | 저장소 | AI Hub 구조의 예시 데이터 160문항 만들기 | 06-1 |
| `python scripts\04_normalize_aihub.py --root practice_data\aihub_sample --out practice_data\norm` | 저장소 | 정규화 → A 114 · B 20 · C 26 | 06-2 |
| `python scripts\04_normalize_aihub.py --root 〈폴더〉 --inspect 〈문항 이름〉` | 저장소 | 문항 하나의 원본 상자 보기 | 06-2 |
| `python scripts\21_aihub_fix.py --src practice_data\norm\aihub_A.jsonl --out practice_data\norm\aihub_A_fixed.jsonl --ov practice_data\none.jsonl` | 저장소 | 규칙 보정 → R1 6 · R2 12 · R6 6 | 06-3 |
| `python scripts\21_aihub_fix.py … --list sub` | 저장소 | R1 이 고친 지문 목록 보기 | 06-3 |
| `python scripts\22_aihub_b_figures.py --src practice_data\norm\aihub_B.jsonl --out practice_data\norm\aihub_B_sel.jsonl --ov practice_data\none.jsonl --units M17,M22 --raw "practice_data\aihub_sample\3.개방데이터\1.데이터" --fig-dir practice_data\figures` | 저장소 | 그림 문항 고르기·그림 자르기 → 남김 16 · 뺌 4 | 06-4 |
| `python scripts\sim_session.py --file practice_data\norm\aihub_A_fixed.jsonl --unit M04` | 저장소 | 가상 학생 한 명의 풀이 세션 | 06-5 |
| `python scripts\sim_session.py … --acc 0.9 0.7 0.5` | 저장소 | 하·중·상 정답률을 바꿔 시뮬레이션 | 06-5 |

## 4. 실제 AI Hub 데이터 (7장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `cd /d/AIHub_Data` 다음 `chmod +x aihubshell` | Git Bash | aihubshell 실행 준비 | 07-1 |
| `./aihubshell -help` | Git Bash | 사용법 보기 | 07-1 |
| `./aihubshell -mode l \| grep "수학 교과"` | Git Bash | 데이터셋 키 찾기 | 07-1 |
| `./aihubshell -mode l 71859` | Git Bash | 파일 목록과 파일키 보기 | 07-1 |
| `export AIHUB_APIKEY='〈API 키〉'` | Git Bash | API 키 넣기 (그 창에서만) | 07-1 |
| `../aihubshell -mode d -datasetkey 71859` | Git Bash (`/d/AIHub_Data/download`) | 전체 내려받기·풀기·조각 합치기 | 07-1 |
| `../aihubshell -mode d -datasetkey 71859 -filekey 〈파일키,파일키〉` | Git Bash | 고른 파일만 내려받기 | 07-1 |
| `cmd /c copy /b "〈이름〉.zip.part0"+"〈이름〉.zip.part1" "〈이름〉.zip"` | PowerShell | 합쳐지지 않은 조각 이어 붙이기 | 07-1 |
| `Expand-Archive 〈zip〉 -DestinationPath D:\AIHub_Data\unzipped\〈폴더〉` | PowerShell | zip 하나만 풀어 보기 | 07-1 |
| `python scripts\04_normalize_aihub.py --root 〈1.데이터 폴더〉 --limit 500 --school 중학교` | 저장소 | 실제 데이터로 맛보기 정규화 | 07-2 |

## 5. 배포 (8장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `$env:SUPABASE_URL = "https://〈프로젝트〉.supabase.co"` | 운영용 새 PowerShell 창 | Supabase 주소 넣기 (그 창에서만) | 08-2 |
| `$env:SUPABASE_SERVICE_KEY = "〈secret 키〉"` | 운영용 창 | secret 키 넣기 | 08-2 |
| `python -c "import secrets; print(secrets.token_urlsafe(40))"` | 어디서나 | `APP_SECRET` 용 무작위 문자열 | 08-4 |
| `python scripts\08_import_roster.py --students 〈학생.csv〉 --teachers 〈교사.csv〉 --dry-run` | 저장소 (운영용 창) | 명단 형식 검사 | 08-2 |
| `python scripts\08_import_roster.py --students 〈학생.csv〉 --teachers 〈교사.csv〉` | 저장소 (운영용 창) | 허용 명단 올리기 | 08-2 |
| `python -m app.server` | 저장소 (운영용 창, 환경변수 넣은 뒤) | 내 PC 에서 구글 로그인 시험 | 08-4 |
| `python scripts\06_load_supabase.py --file 〈A 파일〉 --dry-run` 다음 `--file 〈B 파일〉 --dry-run` | 저장소 (운영용 창) | 적재 형식 검사 (네트워크 안 씀). **A·B 는 파일마다 따로** (한 번에 주면 그림 문항이 모두 빠짐) | 08-5 |
| `python scripts\06_load_supabase.py --file 〈A 파일〉` 다음 `--file 〈B 파일〉` | 저장소 (운영용 창) | 문항 적재 (새 문항만 추가) | 08-5 |
| `python check_figs.py 〈B 파일〉` | 저장소 (`FIGURE_BASE_URL` 넣은 창) | 08-5 에서 만든 확인 스크립트: Storage 그림이 모두 열리는지 | 08-5 |
| `git remote add space https://huggingface.co/spaces/〈아이디〉/〈space이름〉` | 저장소 | Space 원격 연결 | 08-6 |
| `powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1` | 저장소 (커밋한 뒤) | Space 에 배포 (그림 파일 없이) | 08-6 |

## 6. 운영 (9장)

| 명령 | 실행 위치 | 하는 일 | 쪽 |
|---|---|---|---|
| `python tools\review\report_lookup.py 〈신고 CSV〉` | 저장소 | 신고 문항을 내 PC 의 적재 파일에서 찾아 한 문서로 묶기 (DB 접속 안 함) | 09-1 |
| `python tools\review\report_lookup.py data\review\reports.csv --files practice_data\norm\aihub_A.jsonl` | 저장소 | 예시 데이터로 연습 (`신고 문항 1개 · 찾음 1개`) | 09-1 |
| `python scripts\21_aihub_fix.py --src practice_data\norm\aihub_A.jsonl --out practice_data\norm\aihub_A_fixed.jsonl --ov practice_data\my_overrides.jsonl` | 저장소 | 손 보정 파일을 넣어 다시 보정 (`ov_solution_md: 2`, 113행) | 09-2 |
| `python scripts\06_load_supabase.py --file 〈파일〉 --refresh --with-solution --dry-run` | 저장소 (운영용 창) | 갱신 전 형식·개수 확인 | 09-2 |
| `python scripts\06_load_supabase.py --file 〈파일〉 --refresh` | 저장소 (운영용 창) | 고친 문항 내용만 갱신 (검수·게시 상태와 해설은 유지) | 09-2 |
| `python scripts\06_load_supabase.py --file 〈파일〉 --refresh --with-solution` | 저장소 (운영용 창) | 내용 + 해설까지 갱신 | 09-2 |
| `python scripts\07_retire_missing.py --file 〈A 파일〉,〈B 파일〉` | 저장소 (운영용 창) | 파일에서 빠진 문항 퇴역 미리보기 | 09-2 |
| `python scripts\07_retire_missing.py --file 〈A 파일〉,〈B 파일〉 --apply` | 저장소 (운영용 창) | 퇴역 실제 반영 | 09-2 |
| Space → **Settings → Restart** | Hugging Face 화면 | 06·07 로 바꾼 문항을 앱에 반영 (명령 아님) | 09-2 |
| `git add -A` / `git commit -m "〈요약〉"` / `git push origin main` | 저장소 | 바꾼 코드를 GitHub 에 (앱은 안 바뀜) | 09-2 |
| `powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1` | 저장소 (커밋한 뒤) | 바꾼 코드를 앱에 반영 | 08-6 |
| `$env:ALLOWED_NETWORKS = "203.0.113.0/24"` 다음 `scripts\demo.ps1` | 저장소 | 체험 모드에서 와이파이 제한 켜 보기 (끝나면 `Remove-Item Env:ALLOWED_NETWORKS`) | 09-5 |
| `python -m unittest tests.test_reports tests.test_report_lookup` | 저장소 | 오류 신고 기능 시험 (16 + 10개) | 09-1 |
| `python -m unittest tests.test_admin_year` | 저장소 | 학년도 전환 시험 (24개) | 09-3 |
| `python -m unittest tests.test_school_calendar tests.test_network` | 저장소 | 학사 일정·와이파이 제한 시험 (23 + 25개) | 09-4·09-5 |

학사 일정 올리기(09-4), 교사 외부 접속 허락(09-5), 신고 처리(09-1), 학년도 전환(09-3)은 명령 없이 **관리자 화면**에서 합니다. SQL 001~011 은 Supabase 의 SQL Editor 에 붙여 넣어 실행합니다(08-1).

## 7. 환경변수 다루기 (01-5)

| 명령 | 실행 위치 | 하는 일 |
|---|---|---|
| `Get-ChildItem Env:SUPABASE*` | PowerShell | 이 창의 Supabase 변수 확인 (값이 보이므로 화면 공유 중 금지) |
| `Remove-Item Env:SUPABASE_URL, Env:SUPABASE_SERVICE_KEY, Env:SUPABASE_PUBLISHABLE_KEY` | PowerShell | 이 창에서 운영 변수 지우기 (체험 모드 전에) |
| `$env:LOCAL_QUESTIONS = "〈파일1〉,〈파일2〉"` | PowerShell | 내 PC 에서 읽을 문항 파일 바꾸기 |

## 8. 네트워크 확인: 학교 공인 IP 찾기 (09-5)

와이파이 제한(09-5)을 켜기 전에 `ALLOWED_NETWORKS` 에 넣을 **학교 공인 IP** 를 찾는 명령입니다. 아래 주소는 모두 예시입니다(`203.0.113.x` 는 문서용 예시 주소).

| 명령 | 실행 위치 | 하는 일 |
|---|---|---|
| `ipconfig` | 명령 프롬프트·PowerShell | 이 PC 의 **사설 IP**(내부 주소)와 기본 게이트웨이 보기 |
| `curl https://ipinfo.io/ip` | 명령 프롬프트(cmd) | 이 PC 가 인터넷에 나갈 때 쓰는 **공인 IP** 한 줄 |
| `curl.exe https://ipinfo.io/ip` | PowerShell | 위와 같음. PowerShell 5.1 에서 `curl` 은 다른 명령(`Invoke-WebRequest`)의 별명이라 `.exe` 를 붙임 |
| `curl.exe https://ipinfo.io/json` | PowerShell | 공인 IP 와 함께 `org`(회선 이름)까지 보기 |
| 브라우저로 `https://ipinfo.io/json` | 휴대폰(데이터 끄고 학교 와이파이) | 학생이 쓰는 와이파이의 공인 IP 확인 |
| 관리자 → 🏫 접속 제한 → **내 접속 IP** | 배포한 앱 | 앱이 실제로 보는 주소. 위 공인 IP 와 같아야 함 |

### 사설 IP 와 공인 IP

`ipconfig` 의 결과는 이런 모양입니다.

```
IPv4 주소 . . . . . . . . . : 10.0.0.25(기본 설정)
서브넷 마스크 . . . . . . . : 255.255.255.0
기본 게이트웨이 . . . . . . : 10.0.0.254
```

이 주소는 **그 망 안에서만 쓰는 사설 IP** 입니다. 인터넷으로 나갈 때 학교의 출구 장비가 공인 IP 로 바꿉니다(NAT). 그래서 학교 안의 모든 PC·태블릿이 바깥에서는 같은 주소로 보입니다.

```
PC (10.0.0.25) → 게이트웨이 (10.0.0.254) → 출구 장비가 주소를 바꿈 → 인터넷 (203.0.113.10) → 앱
```

| | 사설 IP | 공인 IP |
|---|---|---|
| 범위 | `10.x.x.x`, `172.16.x.x`~`172.31.x.x`, `192.168.x.x` | 그 밖의 주소 |
| 보는 명령 | `ipconfig` | `curl https://ipinfo.io/ip`, 앱의 '내 접속 IP' |
| 앱이 보나 | 못 봄 | 봄 |
| `ALLOWED_NETWORKS` 에 | **넣지 않음** | 넣음 |

### 확인 순서

1. 휴대폰의 **모바일 데이터를 끄고** 학생이 쓰는 학교 와이파이에 연결합니다.
2. 브라우저로 `https://ipinfo.io/json` 을 열어 `ip` 와 `org` 를 봅니다. `org` 가 통신사의 이동통신망이면 아직 LTE·5G 입니다. 그 주소는 넣지 않습니다.
3. 교무실 PC(유선)에서도 `curl https://ipinfo.io/ip` 로 확인합니다. 유선망과 와이파이의 공인 IP 가 다르면 둘 다 쉼표로 넣습니다(예: `203.0.113.10, 203.0.113.20`).
4. Space 의 Secret `ALLOWED_NETWORKS` 에 넣고 다시 시작한 뒤, 학교 안에서 관리자 화면의 **내 접속 IP** 가 같은 주소이고 '학교 안' 으로 나오는지 봅니다. 다르면 화면의 경로 목록을 보고 `TRUSTED_PROXY_HOPS` 를 정합니다(09-5 의 4절).

### 쓰지 않는 명령: ping

`ping 〈공인 IP〉` 는 대부분 "요청 시간이 만료되었습니다" 로 끝납니다. 학교·가정의 공유기는 바깥에서 오는 ping 에 답하지 않도록 막아 두기 때문입니다. 주소가 틀렸다는 뜻이 아니므로, 공인 IP 확인에는 쓰지 않습니다.

## 자주 쓰는 확인 명령

| 명령 | 하는 일 |
|---|---|
| `python --version`, `git --version`, `code --version` | 설치 확인 |
| `git status --short` | 바뀐 파일 보기 (`data\`, `*.csv`, `.env` 가 보이면 멈춤) |
| `Get-ChildItem 〈폴더〉 -Recurse -File \| Measure-Object Length -Sum` | 파일 수·크기 확인 |
| `start http://localhost:7860` | 브라우저로 앱 열기 |
