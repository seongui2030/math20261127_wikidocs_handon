2~5장에서는 이미 만들어진 문항과 가상 학교로 앱을 둘러보았습니다. 이 장부터는 **문항을 직접 만드는 쪽**으로 넘어갑니다. AI Hub에서 내려받은 라벨 JSON을 앱이 읽는 문항 파일로 바꾸고, 깨진 문항을 고치거나 빼고, 그림이 필요한 문항은 그림을 잘라 붙입니다. 이 과정을 **예시 데이터**로 끝까지 해 봅니다.

실제 AI Hub 데이터는 이용 신청과 승인이 필요하고, 내려받는 데 시간이 걸리며, 원문을 다른 사람에게 나누어 줄 수 없습니다. 그래서 압축파일에는 AI Hub와 **폴더·파일 이름·JSON 구조가 같은** 예시 데이터를 넣었습니다. 문항은 직접 만든 것이고, 실제 데이터에서 자주 보이는 결함을 일부러 심어 두었습니다. 이 장의 명령은 7장에서 `--root` 하나만 바꾸면 실제 데이터에 그대로 쓸 수 있습니다.

```
(06-1) make_practice_data.py  예시 데이터 160문항 (AI Hub 구조, 결함 심음)
        │  practice_data\aihub_sample\3.개방데이터\1.데이터\...\*.zip
        ▼
(06-2) 04_normalize_aihub.py  라벨 JSON → 문항 JSONL, A·B·C 등급
        │  practice_data\norm\ 아래
        │  aihub_A.jsonl (114) · aihub_B.jsonl (20) · aihub_C.jsonl (26)
        ├──────────────────────────────┐
        ▼                              ▼
(06-3) 21_aihub_fix.py           (06-4) 22_aihub_b_figures.py
       A 보정                           B 그림 자르기
        │  aihub_A_fixed.jsonl          │  aihub_B_sel.jsonl (16)
        │                               │  + figures\*.png
        └──────────────┬───────────────┘
                       ▼
(06-5) sim_session.py  가상 학생 한 명이 풀어 보기
       make_demo_school.py  가상 학교 전체
                       ▼
(8장)  06_load_supabase.py  내 학교 DB 에 적재
```

## 이 장에서 배울 것

- AI Hub 데이터의 폴더·zip·라벨 JSON 구조를 예시 데이터로 익히기
- 정규화(04) 보고서를 읽고, 문항이 C 등급이 된 이유 찾기
- 보정(21)이 어떤 결함을 어떤 규칙으로 고치는지 확인하고, 손 보정 파일 만들기
- 그림 문항(22)에서 정답이 찍힌 아래쪽을 빼고 그림만 자르기
- 엔진 시뮬레이션과 가상 학교 생성기로, 통계가 효과를 얼마나 잘 찾는지 직접 실험하기

## 이 장의 구성

- [06-1. AI Hub 구조의 예시 데이터](https://wikidocs.net/516666)
- [06-2. 정규화 실습: 04_normalize_aihub.py](https://wikidocs.net/516667)
- [06-3. 보정 실습: 심어 둔 결함 찾기](https://wikidocs.net/516668)
- [06-4. 그림 문항 실습: 22_aihub_b_figures.py](https://wikidocs.net/516669)
- [06-5. 시뮬레이션과 가상 학교 만들기](https://wikidocs.net/516670)

## 준비

VS Code에서 `D:\연수\math-ai-tutor-2022` 폴더를 열고 터미널(`` Ctrl+` ``)에서 가상환경을 켭니다(01-3). 예시 그림을 만들고 자르는 데 Pillow가 필요합니다.

```powershell
cd D:\연수\math-ai-tutor-2022
.\.venv\Scripts\Activate.ps1
pip install pillow                     # 01-3 에서 이미 설치했다면 건너뜀
```

이 장의 명령은 모두 `practice_data\` 폴더 안에만 파일을 만듭니다. 이 폴더는 `.gitignore` 에 들어 있어 GitHub에 올라가지 않고, 지워도 명령을 다시 실행하면 똑같이 만들어집니다. 마음 놓고 실험해도 됩니다.

> 체험 모드(`scripts\demo.ps1`)를 처음 켤 때 이 장의 명령이 자동으로 한 번 실행됩니다(06-5의 `make_demo_school.py`). 그래서 `practice_data\norm\` 에 이미 결과 파일이 있을 수 있습니다. 이 장에서는 같은 명령을 한 단계씩 직접 실행하며 결과를 읽어 봅니다.

## 1권에서 더 보기

- 1권 02-1 데이터 파이프라인: 받기에서 적재까지
- 1권 03~05장: 실제 AI Hub 데이터에서 같은 단계를 거친 개발 기록
