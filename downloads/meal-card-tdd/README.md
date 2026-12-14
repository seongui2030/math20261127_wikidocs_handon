# meal-card-tdd — 오늘 점심 카드로 배우는 TDD·바이브 코딩

학교 급식(나이스 공식 API)에서 **오늘 점심 메뉴·열량·알레르기**를 받아 카드로 보여 주는 작은 프로그램입니다.
이 프로그램을 **테스트 먼저(TDD)** 방식으로 만드는 과정을 단계별 폴더로 따라 합니다.

- 필요한 것: Python 3.10 이상(추가 설치 패키지 없음), VS Code, PowerShell
- 책: 「수학 비서 1권」 15-7(실제 개발 기록), 「수학 비서 2권」 10-8(따라 하기 실습)

## 폴더

| 폴더 | 단계 | 해 볼 것 | 기대하는 결과 |
|---|---|---|---|
| `1_red` | 빨강 | 테스트는 다 있고, 코드는 함수 이름만 있음 | `FAILED (errors=16)` |
| `2_green` | 초록 | 테스트를 통과하는 코드 + 미리 보기 | `OK` (16개), `preview.py` 로 카드 보기 |
| `3_practice` | 연습 | 새 요구 2개(석식·내 알레르기 경고)의 테스트가 먼저 있음 | 처음 `FAILED (errors=6)` → 내가 고쳐서 `OK` (23개) |
| `3_practice_solution` | 풀이 | 연습 과제를 푼 한 가지 예 | `OK` (23개) |
| `4_app_integration` | 앱에 붙이기 | 실습 압축파일(math-ai-tutor-2022)의 세 화면에 카드 붙이기 | 앱 테스트 424 → 443 `OK` |
| `5_schedule_task` | 평가 과제 | 학교 연간 일정(나이스 학사일정)을 규칙표대로 정리 — 정답 없음, 혼자 TDD | 처음 `FAILED (errors=8)` → 내 테스트 5개 이상 더해 `OK` |

## 빠른 시작 (PowerShell)

```powershell
# 1) 압축 풀기 (탐색기 '압축 풀기'보다 이 명령이 안전: 한글 파일 이름이 깨지지 않음)
Expand-Archive -Path "$HOME\Downloads\meal-card-tdd.zip" -DestinationPath D:\실습
Set-Location D:\실습\meal-card-tdd

# 2) 빨강: 테스트가 실패하는 것을 눈으로 확인
Set-Location 1_red;  python -m unittest;  Set-Location ..

# 3) 초록: 같은 테스트가 통과
Set-Location 2_green;  python -m unittest -v

# 4) 카드 미리 보기 (인터넷 없이 예시 응답으로)
python preview.py --offline

# 5) 우리 학교 오늘 점심 (학교 코드는 아래 '학교 코드 찾기')
python preview.py --school X00:0000000
Set-Location ..
```

한글이 깨져 보이면 먼저 `$env:PYTHONIOENCODING = "utf-8"` 을 실행합니다.

## 학교 코드 찾기

나이스 교육정보 개방포털(open.neis.go.kr) → 데이터셋 '학교기본정보' → 학교 이름으로 검색하면 두 값이 나옵니다.

- 시도교육청코드 `ATPT_OFCDC_SC_CODE`: 영문 1자 + 숫자 2자
- 행정표준코드 `SD_SCHUL_CODE`: 숫자 7자

둘을 `:` 로 이어 `--school 교육청코드:학교코드` 로 줍니다. 인증키(무료)는 없어도 하루 한 끼 정도는 받을 수 있고, 받았다면 `$env:NEIS_KEY = "키"` 로 줍니다. **키는 코드·책·대화창에 붙여 넣지 않습니다.**

## TDD 한 바퀴

```
  ① 요구사항을 말로 정리   "오늘 점심을 카드로, 열량과 알레르기도"
  ② 계획을 보고 승인       어디에, 무엇을, 어떤 테스트로
  ③ 테스트를 먼저 쓴다     test_meal.py
  ④ 실행 → 빨강(실패)      "아직 없으니 실패해야 정상"   ← 1_red
  ⑤ 코드를 쓴다            meal.py
  ⑥ 실행 → 초록(통과)                                     ← 2_green
  ⑦ 전체 테스트(회귀)      예전 기능이 안 깨졌는지
  ⑧ 다듬기(리팩터) → 다시 초록
  ⑨ 반영(커밋·배포)        사람이 확인하고 직접
```

AI 코딩 도우미와 이 순서로 일하는 방법은 `PROMPTS.md`, 도우미가 지킬 규칙은 `AGENTS.md` 에 있습니다.
