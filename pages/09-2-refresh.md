09-1 에서 "이 문항은 정말 틀렸다" 고 판정했다면 고쳐야 합니다. 고치는 곳은 **DB 가 아니라 내 PC 의 손 보정 파일**입니다. 보정 파일로 적재 파일을 다시 만들고, 그 파일로 DB 를 갱신한 뒤, Space 를 다시 시작합니다. 이 쪽에서는 그 한 바퀴를 예시 데이터로 따라 하고, 각 단계가 왜 필요한지 확인합니다.

```
신고 판정(09-1) → 손 보정 파일에 한 줄 → 21 다시 실행 → 06 --refresh (--dry-run 먼저)
               → (뺀 문항이 있으면) 07 퇴역 → Space Restart → 관리자: 다시 공개 + 수정 완료
```

## 이 장에서 배울 것

- 왜 DB 를 직접 고치지 않고 손 보정 파일을 고치는가
- `06 --refresh` 와 `--with-solution` 이 각각 무엇을 갱신하는가
- 문항을 뺄 때의 `07_retire_missing.py`
- 왜 Space 를 다시 시작해야 하는가

## 1. 왜 손 보정 파일인가

Supabase 의 Table Editor 에서 문항 글자를 바로 고칠 수도 있습니다. 그런데 그렇게 하면 다음에 21·06 을 다시 돌릴 때 내 PC 의 파일이 DB 를 **원래의 틀린 글자로 덮어씁니다.** 고친 기록도 남지 않습니다.

손 보정 파일(06-3)에 고치면 이렇게 됩니다.

- 21 을 몇 번 다시 돌려도 같은 결과가 나옵니다.
- 결과 문항의 `source_meta.fix` 와 `fix_note` 에 무엇을 왜 고쳤는지 남습니다.
- 학년도가 바뀌거나 새 데이터로 다시 만들어도 고친 내용이 이어집니다.

**원칙: 고치는 곳은 하나(손 보정 파일), DB 는 그 결과를 받기만 합니다.**

## 2. 따라 하기: 해설이 없다는 신고

예시 데이터의 `EX_중등_1_000029`(M10 일차방정식)는 해설이 없습니다. 학생이 "💬 기타 — 해설이 없어요" 라고 신고했다고 합시다.

### ① 문항 확인과 풀이

`report_lookup.py`(09-1) 로 찾은 문항입니다.

- 지문: 다음 일차방정식을 푸시오. $7x-2=26$
- 보기: ① $x=4$ ② $x=-4$ ③ $x=6$ ④ $x=5$ ⑤ $x=3$ / 정답 `1`
- 직접 풀이: $7x=28$, $x=4$ → ①. 저장된 정답과 맞습니다.

### ② 손 보정 파일에 한 줄

`practice_data\my_overrides.jsonl`(실제 학교에서는 `tools\review\` 의 손 보정 묶음)에 한 줄을 더합니다. 06-3 에서 만든 이 파일에는 이미 두 줄(`EX_중등_1_000009` 해설, `EX_중등_1_000019` 제외)이 있으니 그 아래에 붙입니다. 06-3 직접 해 보기 1 에서 이 줄을 이미 넣었다면 더하지 않아도 됩니다(같은 줄이 두 번 있어도 결과는 같습니다).

```json
{"source_ref": "EX_중등_1_000029", "solution_md": "$7x-2=26$ 에서 $7x=28$ 이므로 $x=4$", "note": "신고(해설 없음) -> 직접 씀, 12-10"}
```

### ③ 21 다시 실행

```powershell
python scripts\21_aihub_fix.py --src practice_data\norm\aihub_A.jsonl --out practice_data\norm\aihub_A_fixed.jsonl --ov practice_data\my_overrides.jsonl
```

```
114 -> 113행 practice_data\norm\aihub_A_fixed.jsonl
보정: {'R2_answer_label': 12, 'ov_solution_md': 2, 'excluded:해설': 1, 'R1_sub_label': 6, 'R6_stem_number': 6} | 해설 없음 남은 수: 13
```

`ov_solution_md` 가 2(000009 와 000029)가 되고, 해설 없음이 14 → 13 으로 하나 줄었습니다. 줄을 더하기 전에는 `ov_solution_md: 1`, `해설 없음 남은 수: 14` 입니다. 113행인 것은 06-3 에서 `EX_중등_1_000019` 를 뺐기 때문입니다(`excluded:해설: 1`).

### ④ 06 으로 DB 갱신: 먼저 `--dry-run`

```powershell
python scripts\06_load_supabase.py --file practice_data\norm\aihub_A_fixed.jsonl --refresh --with-solution --dry-run
```

```
읽음: 적재 대상 113개 / 제외 0개 / 파일 안 중복 0개
  출처: ['aihub']  학년: {'e3': 16, 'e5': 16, 'm1': 47, 'h1': 34}  난이도: {'low': 40, 'mid': 55, 'high': 18}
[dry-run] 네트워크를 사용하지 않았습니다. 이상이 없으면 --dry-run 을 빼고 실행하세요.
```

개수가 예상과 같으면 `--dry-run` 을 빼고 실행합니다. Supabase 변수(08-5)가 이 창에 있어야 합니다. 없으면 이렇게 멈춥니다.

```
[중단] 환경변수 SUPABASE_URL, SUPABASE_SERVICE_KEY 를 먼저 설정하세요. (파일 맨 위 설명 참고)
```

## 3. `--refresh` 와 `--with-solution`

06 은 세 가지 방식으로 돌아갑니다.

| 명령 | 이미 DB 에 있는 문항 | 새 문항 |
|---|---|---|
| (기본) | **건드리지 않음** | 넣음 |
| `--refresh` | 내용(지문·보기·정답·단원·난이도 등)만 덮어씀 | 넣음 |
| `--refresh --with-solution` | 위 내용 + **해설**도 덮어씀 | 넣음 |

### 핵심 코드: 갱신할 때 보내는 열

`scripts/06_load_supabase.py`

```python
# --refresh 때 보내는 열: 내용만. 검수·게시 상태와 해설은 보내지 않아 기존 값이 유지됨
CONTENT_COLS = ("source", "source_ref", "source_meta", "grade_code", "unit_id", "difficulty", "qtype", "stem_md",
                "choices", "figure_description", "answer", "accepted_answers")
```

```python
    cols = (CONTENT_COLS + (("solution_md",) if a.with_solution else ())) if a.refresh else ALL_COLS
```

- `--refresh` 는 **`verified`·`status`·`rights_status` 를 보내지 않습니다.** 08-5 에서 공개(`published`)로 바꾼 문항이 갱신 때문에 다시 검수 전(draft)으로 돌아가지 않습니다.
- 해설(`solution_md`)도 기본으로는 보내지 않습니다. 해설을 고쳤을 때만 `--with-solution` 을 붙입니다. 그래서 위 따라 하기에는 `--with-solution` 이 필요합니다. 빼면 내용만 갱신되고 해설은 비어 있는 그대로 남습니다.
- 지문·보기·정답만 고쳤다면 `--refresh` 만으로 충분합니다. 붙여도 해롭지는 않지만, 다른 곳에서 해설을 고친 문항이 있다면 그것까지 파일 내용으로 덮어씁니다.
- 그림 문항(B) 파일은 따로 실행합니다(08-5, 06 은 한 번에 추가 열 구성이 같은 파일만).

## 4. 문항을 뺄 때: 07 퇴역

고칠 수 없는 문항은 손 보정에 `"exclude": "사유"` 를 적어 21 결과에서 뺍니다. 그런데 06 은 **파일에 없는 문항을 DB 에서 지우지 않습니다.** 뺀 문항이 DB 에 그대로 남아 계속 출제됩니다. 이때 `07_retire_missing.py` 를 씁니다.

```powershell
python scripts\07_retire_missing.py --file data\aihub_normalized\aihub_A_fixed.jsonl,data\aihub_normalized\aihub_B_sel.jsonl            # 미리보기
python scripts\07_retire_missing.py --file data\aihub_normalized\aihub_A_fixed.jsonl,data\aihub_normalized\aihub_B_sel.jsonl --apply    # 실제 반영
```

- 지우지 않고 `status='retired'` 로 표시만 합니다. 풀이 기록은 그대로 남고, 학생·교사 화면에는 나오지 않습니다.
- **DB 에 올린 파일을 모두 줘야 합니다.** A 파일만 주면 B(그림 문항)가 "파일에 없다" 로 보여 모두 퇴역합니다. 그래서 위 명령은 A·B 를 쉼표로 함께 줍니다.
- 주어진 파일에 들어 있는 학년의 문항만 대상입니다. 중·고등 파일만 주면 초등은 건드리지 않습니다.
- 07 은 DB 를 읽어 비교하므로 미리보기도 Supabase 변수가 필요합니다. 이 책의 예시는 DB 에 연결하지 않아 출력을 싣지 않았습니다(미확인). 미리보기에 나온 퇴역 수가 내가 뺀 수와 같은지 꼭 확인한 뒤 `--apply` 합니다.

## 5. Space 다시 시작

DB 를 고쳤는데 학생 화면이 그대로라면 정상입니다. 앱은 **시작할 때 한 번** 문항을 모두 읽어 메모리에 둡니다(`app/main.py` 가 처음 실행될 때 문항 풀을 만듦). 매 문제마다 DB 를 묻지 않으므로 학생이 많아도 빠르지만, DB 가 바뀐 것은 다시 시작해야 반영됩니다.

Space → **Settings → Restart**(08-6). Logs 에 `Uvicorn running` 이 다시 나오면 끝입니다.

| 바꾼 것 | 반영 방법 |
|---|---|
| 문항 내용·해설·퇴역(06·07) | **Space Restart** |
| 숨기기·다시 공개(관리자 화면) | 바로 반영(재시작 필요 없음, 재시작해도 유지) |
| 명단·학사 일정·교사 허락 | 바로 반영 |
| 앱 코드 | 커밋 → `deploy_hf.ps1`(08-6) |

재시작은 1~2분 걸리고, 그동안 접속한 학생은 잠깐 기다립니다. 수업 시간을 피해 쉬는 시간이나 방과 후에 합니다.

## 6. 마무리: 관리자 화면 정리

재시작한 뒤 관리자 **🚩 오류 신고** 에서 그 문항을 엽니다.

1. 교사 시험 풀이(✏️ 문제 풀기)에서 그 문항이 고쳐졌는지 눈으로 확인합니다.
2. 숨겨 두었다면 **다시 공개** 를 누릅니다.
3. 상태를 **수정 완료** 로 바꾸고 메모에 무엇을 고쳤는지 적습니다("해설 추가, 12-10").

순서가 중요합니다. 고치기 전에 다시 공개하면 틀린 문항이 학생에게 다시 나갑니다.

## 7. 실제 학교 파일에서는

예시 데이터와 실제 학교 데이터는 파일 위치만 다릅니다.

| | 예시 데이터 | 실제 학교 |
|---|---|---|
| 손 보정 | `practice_data\my_overrides.jsonl` | `tools\review\` 의 손 보정 묶음(→ `aihub_ov_all.py` 로 합침) |
| 21 결과(A) | `practice_data\norm\aihub_A_fixed.jsonl` | `data\aihub_normalized\aihub_A_fixed.jsonl` |
| 그림 문항(B) | `practice_data\norm\aihub_B_sel.jsonl` | `data\aihub_normalized\aihub_B_sel.jsonl`(22) |

`report_lookup.py` 가 만든 묶음의 '고치는 방법' 줄에 그 문항에 맞는 순서가 적혀 있습니다. 그대로 따라 하면 됩니다.

## 실습

1. 2절을 따라 한 뒤 `aihub_A_fixed.jsonl` 에서 `EX_중등_1_000029` 를 찾아 `solution_md` 와 `source_meta.fix` 를 확인하세요.
2. `my_overrides.jsonl` 에 다른 문항 하나를 `"exclude"` 로 더하고 21 을 다시 돌려, 줄 수(113 → 112)와 `aihub_excluded.jsonl` 을 확인하세요. 실제 DB 였다면 다음에 무엇을 해야 하는지(07) 말해 보세요.
3. 06 을 `--refresh` 만, `--refresh --with-solution` 으로 각각 `--dry-run` 해 보고, 화면 출력이 같은 까닭을 생각해 보세요. (`--dry-run` 은 형식과 개수만 확인합니다. 어떤 열을 보낼지는 실제 실행 때 정해집니다.)

## 1권에서 더 보기

- 1권 12-2 문항 적재와 퇴역: 06·07
- 1권 15-3 운영 DB 가 로컬 보정본보다 뒤처짐
