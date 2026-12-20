6장에서는 예시 데이터 160문항으로 정규화(04), 보정(21), 그림 문항(22), 시뮬레이션까지 모두 돌렸습니다. 이 장에서는 같은 명령을 **진짜 AI Hub 데이터**에 돌립니다. 바뀌는 것은 크게 세 가지입니다.

| | 예시 데이터(6장) | 실제 데이터(7장) |
|---|---|---|
| 읽는 폴더 `--root` | `practice_data\aihub_sample` | `D:\AIHub_Data\download\…\1.데이터` (`$D`) |
| 결과 폴더 `--out` | `practice_data\norm` | `data\aihub_m` (중학교) 같은 `data\` 아래 |
| 학교급 | 일부러 섞어 둠 | `--school 중학교` 로 골라서 |
| 문항 수 | 160 | 중학교만 9,157 (초3~고1 전체는 수만 개) |
| 하는 일 | 결함 찾기 연습 | **우리 학교 학생이 풀 문항** 만들기 |

## 이 장의 구성

- [07-1. 이용 신청과 내려받기](https://wikidocs.net/516672) — aihubshell 로 받고, 필요한 zip 만 풀어 보기
- [07-2. --root 만 바꿔 같은 명령으로](https://wikidocs.net/516673) — 04·21·22 를 실제 데이터에 돌리고 보고서 읽기
- [07-3. 우리 학교에 필요한 단원 고르기](https://wikidocs.net/516674) — 카드가 열리는 단원 확인, 진도에 맞는 단원만 골라 적재 파일 만들기

## 이 장에서 배울 것

- 6장 명령에서 `--root` 와 `--out` 만 바꾸면 실제 데이터가 처리된다는 것
- 실제 데이터의 보고서 숫자를 읽는 법(A·B·C, 고친 것, 보정 규칙)
- `coverage_after.csv` 와 `sim_session.py` 로 **카드가 열리지 않는 단원**을 미리 찾기
- 진도에 맞는 단원만 골라 Supabase 에 넣을 파일을 만들기(8장 배포로 이어짐)

## 흐름 한눈에

```
D:\AIHub_Data\download\…\1.데이터   (원본: 고치지 않음)
   │  04  --root $D --school 중학교 --out data\aihub_m
   ▼
data\aihub_m\ 아래
aihub_A.jsonl · aihub_B.jsonl · aihub_C.jsonl
coverage_after.csv · normalize_report.txt
   │                                      │
   │  21                                  │  22 --raw $D
   ▼                                      ▼
aihub_A_fixed.jsonl                    aihub_B_sel.jsonl + figures\*.png
   └──────────────┬───────────────────────┘
                  │  sim_session.py 로 단원 점검 → pick_units.py 로 단원 고르기
                  ▼
          load_A.jsonl · load_B.jsonl   →  8장: 06_load_supabase.py 로 적재

21 = A 보정, 22 = B 그림 문항 고르기 + 그림 자르기
```

## 먼저 알아 둘 약속

- **원본은 고치지 않습니다.** `D:\AIHub_Data\download` 는 읽기만 하고, 결과는 모두 프로젝트의 `data\` 아래에 새로 만듭니다. 잘못되면 지우고 다시 만들면 됩니다.
- **결과물은 공개 저장소에 올리지 않습니다.** `data\` 폴더와 `*.jsonl` 은 `.gitignore` 에 들어 있어 `git add .` 를 해도 올라가지 않습니다. AI Hub 이용 조건상 원문이 든 파일은 재배포할 수 없기 때문입니다. 이 책에도 실제 문항의 지문은 싣지 않고 **개수와 통계만** 씁니다.
- 이 장의 숫자는 필자가 2026년 12월에 받은 데이터로 실제 실행해 얻은 값입니다. AI Hub 데이터가 갱신되면 숫자가 조금 다를 수 있습니다.

## 1권에서 더 보기

- 1권 03장 AI Hub 데이터 받기와 구조, 04장 정규화, 05장 품질 보정과 그림 문항, 06장 단원·난이도 체계, 07장 초등 3~6학년 추가하기
