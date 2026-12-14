## 07-2. --root 만 바꿔 같은 명령으로

6장에서 예시 데이터에 돌린 04·21·22 는 **실제 AI Hub 데이터에도 그대로** 돌아갑니다. 예시 데이터를 AI Hub 와 같은 폴더 구조·파일 이름·JSON 구조로 만들어 두었기 때문입니다(06-1). 이 쪽에서는 중학교 데이터로 세 명령을 돌리고, 보고서 숫자를 6장과 비교해 읽습니다.

### 이 장에서 배울 것

- 6장 명령과 실제 명령의 차이: `--root`, `--out`, `--school`, `--raw`
- `.zip.part0` 파일을 풀지 않고 그대로 읽는 방법
- 실제 데이터 보고서(04·21·22) 읽기
- 결과물이 공개 저장소에 올라가지 않는지 확인하기

### 1. 명령 나란히 놓기

먼저 07-1 에서 받은 폴더를 변수 `$D` 에 담습니다. 이 PowerShell 창을 닫으면 사라지므로 새 창에서는 다시 입력합니다.

```powershell
cd D:\연수\math-ai-tutor-2022
.venv\Scripts\Activate.ps1
$D = "D:\AIHub_Data\download\〈데이터 이름 폴더〉\3.개방데이터\1.데이터"
Test-Path "$D\Training\02.라벨링데이터"      # True 가 나와야 합니다
```

필자 PC 에서 `〈데이터 이름 폴더〉` 는 `30.수학_교과_문제_풀이과정_데이터` 였습니다. 받는 방법에 따라 다를 수 있으니 탐색기에서 확인해 넣습니다.

| 단계 | 6장 (예시 데이터) | 7장 (실제 데이터, 중학교) |
|---|---|---|
| 04 정규화 | `--root practice_data\aihub_sample --out practice_data\norm` | `--root $D --out data\aihub_m --school 중학교` |
| 21 보정 | `--src practice_data\norm\aihub_A.jsonl --out …\aihub_A_fixed.jsonl` | `--src data\aihub_m\aihub_A.jsonl --out data\aihub_m\aihub_A_fixed.jsonl` |
| 22 그림 | `--raw "practice_data\aihub_sample\3.개방데이터\1.데이터" --fig-dir practice_data\figures` | `--raw $D --fig-dir data\aihub_m\figures` |

실제로 입력할 명령은 다음과 같습니다.

```powershell
# ① 정규화: 중학교 라벨 zip 만 읽는다
python scripts\04_normalize_aihub.py --root $D --out data\aihub_m --school 중학교

# ② A 문항 보정 (손 보정 파일이 아직 없으면 없는 파일 이름을 주면 됩니다)
python scripts\21_aihub_fix.py --src data\aihub_m\aihub_A.jsonl --out data\aihub_m\aihub_A_fixed.jsonl --ov data\aihub_m\none.jsonl

# ③ B 그림 문항: 고를 단원을 꼭 적는다 (07-3 에서 단원을 고르는 법)
python scripts\22_aihub_b_figures.py --src data\aihub_m\aihub_B.jsonl --out data\aihub_m\aihub_B_sel.jsonl --ov data\aihub_m\none.jsonl --units M17,M22,M23,M24,M25,M26,M30,M33,M34 --raw $D --fig-dir data\aihub_m\figures
```

- 04 는 `--out` 폴더가 없으면 만들어 줍니다. 21 은 만들어 주지 않으므로(06-3), 04 결과와 같은 폴더(`data\aihub_m`)에 저장하면 걱정이 없습니다.
- 필자 PC 에서 걸린 시간: 04 약 3초(9,157문항), 21 몇 초, 22 약 7초(그림 1,572장). 원본 zip 을 풀지 않고 바로 읽기 때문에 빠릅니다.
- 22 의 `--raw` 를 빼면 스크립트 안에 적힌 필자 PC 경로를 씁니다. 여러분 PC 와 다를 수 있으니 **항상 적어 줍니다**.

### 2. --school 을 꼭 주는 이유

`$D` 에는 초3부터 고1까지 8개 학년이 모두 들어 있습니다. 라벨 zip 은 학년마다 4개(Training·Validation × 객관식·주관식)입니다.

```
01~04 초등학교: 4개씩      05~07 중학교: 4개씩      08 고등학교: 4개
TL_05.중학교_1학년_01.객관식.zip.part0
TL_05.중학교_1학년_02.주관식.zip.part0
TL_06.중학교_2학년_01.객관식.zip.part0 …
```

`--school` 은 zip **이름에 그 글자가 든 것만** 읽게 합니다. 04 의 해당 코드입니다.

```python
PATTERNS = ("TL_*.zip", "VL_*.zip", "TL_*.zip.part0", "VL_*.zip.part0")   # AI Hub 다운로드는 .zip.part0 이름(통째 zip)

def iter_label_files(root: Path, limit: int | None, school: str | None = None):
    """root 아래 라벨 zip 안의 JSON 을 하나씩. school(예: '초등학교')을 주면 zip 이름에 그 글자가 든 것만 읽는다."""
    n = 0
    zips = sorted({p for pat in PATTERNS for p in root.rglob(pat)})
    if school:
        zips = [z for z in zips if school in z.name]
    for zpath in zips:
        split = "training" if zpath.name.upper().startswith("TL_") else "validation"
        with zipfile.ZipFile(zpath) as zf:
            for info in zf.infolist():
                if info.is_dir() or not info.filename.lower().endswith(".json"):
                    continue
                data = read_json(zf.read(info))
                yield data, {"split": split, "zip": zpath.name, "json": info.filename}
```

코드 설명

- `PATTERNS` 에 `.zip` 과 `.zip.part0` 이 함께 들어 있습니다. AI Hub 웹에서 받으면 파일 이름이 `….zip.part0` 인데, 조각이 하나뿐이면 그 자체로 완전한 zip 입니다. 그래서 이름을 바꾸거나 풀지 않고 `zipfile.ZipFile` 로 바로 엽니다(1권 03-2).
- `root.rglob(pat)` 은 하위 폴더까지 찾습니다. 그래서 `--root` 에 `Training`·`Validation` 의 위 폴더(`1.데이터`)를 주면 됩니다.
- `if school:` 한 줄이 학교급을 고릅니다. `"중학교" in "TL_05.중학교_1학년_01.객관식.zip.part0"` 가 참이면 남깁니다.
- `split` 은 파일 이름 앞글자(`TL_`/`VL_`)로 정합니다. 결과 JSONL 의 출처 기록에 남습니다.

#### --school 없이 돌리면

필자가 학교급 없이 전체를 돌려 보았을 때 학년별 A 문항은 다음과 같았습니다.

| 학년 | 초3 | 초4 | 초5 | 초6 | 중1 | 중2 | 중3 | 고1 |
|---|---|---|---|---|---|---|---|---|
| A 문항 | 557 | 438 | 683 | 884 | 1,849 | 1,563 | 1,408 | 854 |

초등 문항이 함께 들어오면 문제가 생깁니다. 6장에서 보았듯 초등 데이터에는 `--strict` 로만 잡히는 결함이 있고, `--strict` 를 중·고등에 쓰면 멀쩡한 문항이 빠집니다(06-3). 그래서 학교급별로 **폴더를 나누어** 처리합니다.

| 학교급 | 04 | 21 | 22 |
|---|---|---|---|
| 중학교 | `--school 중학교 --out data\aihub_m` | 기본 | `--units 〈고른 단원〉` |
| 고등학교 | `--school 고등학교 --out data\aihub_h` | 기본 | `--units 〈고른 단원〉` |
| 초등학교 | `--school 초등학교 --out data\aihub_elementary` | `--strict` | `--strict --units all` |

초등은 1권 07장의 흐름을 따릅니다. 1권에서는 초등 결과가 A 2,562 / B 3,449 / C 2,041 이었습니다(1권 07-3).

> 1권 04-1 의 명령에는 `--school` 이 없습니다. 1권을 쓸 때는 중·고등만 받아 두었기 때문입니다. 지금 코드로 전체를 받은 폴더에 그 명령을 그대로 쓰면 초등이 섞이므로, 이 책에서는 항상 `--school` 을 붙입니다.

### 3. 04 보고서 읽기

`data\aihub_m\normalize_report.txt` 를 엽니다(화면에도 같은 내용이 나옵니다).

```
AI Hub 정제 결과  (읽은 JSON 9157개, 중복 source_ref 0개 제외, 출력 9157개)
등급: A 4820 | B 3819 | C 518
  - A+B(사용 가능 후보) 8639개 / 바로 쓸 수 있는 A 4820개
C 가 된 이유(한 문항에 이유가 여러 개일 수 있음):
  - choices_incomplete: 284
  - answer_unparsed: 138
  - broken_math_in_stem_or_choice:glued_digit: 93
  - choice_conflict: 84
  - no_stem_text: 42
  - answer_is_figure: 34
  …
고친 것 / 표시한 것 (문항 수):
  - solution_needs_figure: 785
  - decimal_space_fixed: 725
  - html_cleaned: 511
  - table_rendered: 500
  - answer_marker_inferred: 376
  - solution_missing: 335
  - unit_medium_confidence: 183
  …
표 변환: 찾은 표 547개 -> 마크다운 표 481, div 격자 0, 병합 칸이라 HTML 표 66, 실패 0
단원 매핑: 2022 기준 9157개, 2015 코드로 보충 0개, 매핑 실패 0개, 신뢰도 낮음(검토 필요) 183개
```

6장 예시 데이터(160문항)의 보고서와 비교해 봅니다.

| 항목 | 6장 예시 | 7장 중학교 | 읽는 법 |
|---|---|---|---|
| A / B / C | 114 / 20 / 26 | 4,820 / 3,819 / 518 | 실제 데이터는 B(그림 문항)가 훨씬 많다 → 22 가 중요 |
| C 첫째 이유 | 심어 둔 결함 9종 | `choices_incomplete` 284 | 객관식 보기 5개를 다 못 찾은 문항 |
| 고친 것 | 몇 개씩 | 소수점 띄어쓰기 725, HTML 정리 511, 표 500 | 04 가 고친 뒤 A 로 남긴 문항 |
| 단원 신뢰도 낮음 | 0 | 183 | 성취기준이 두 단원에 걸친 문항. 쓰기 전에 몇 개 열어 보기 |

- **A 가 절반 남짓**이라는 점이 중요합니다. B 3,819개는 대부분 "그림이 있어야 풀 수 있는 문항"입니다. 도형·그래프 단원은 B 를 살려야 문항이 찹니다(07-3).
- "고친 것 / 표시한 것" 의 숫자는 **A·B·C 전체 9,157문항**에서 센 것입니다. 예를 들어 `solution_missing` 335 가운데 A 에 들어 있는 것은 218개입니다. 해설 없음은 A 에서 빼는 이유가 아니라 **표시만** 하는 항목이라서, 학생에게 나가더라도 틀렸을 때 해설이 보이지 않습니다.

### 4. 21 보정 결과 읽기

```
4820 -> 4752행 data\aihub_m\aihub_A_fixed.jsonl
보정: {'R5_choices': 18, 'R1_sub_label': 472, 'R6_stem_number': 87, 'excluded:R4': 68, 'R3_sa_to_mc': 7, 'R2_answer_label': 270, 'R2b_solution_label': 316} | 해설 없음 남은 수: 421
```

| 규칙 | 6장 | 7장 | 뜻(06-3) |
|---|---|---|---|
| R1 소문항 표시 | 6 | 472 | 지문 앞 `(1)` 같은 소문항 번호 정리 |
| R2 / R2b | 12 / – | 270 / 316 | 정답·해설 앞의 표시 글자 정리 |
| R6 문항 번호 | 6 | 87 | 지문 앞에 남은 원본 번호 지우기 |
| R5 보기 | – | 18 | 보기 다듬기 |
| R3 단답→객관식 | – | 7 | 보기가 있는 단답형을 객관식으로 |
| **R4 제외** | – | **68** | 소문항 여러 개의 답이 한 칸에 있어 채점할 수 없음 → 뺌 |

- 4,820 − 68 = 4,752 행이 남았습니다.
- **해설 없음 남은 수 421** 은 결과 파일에서 `solution_md` 가 빈 행을 센 값입니다(`nosol = sum(not (r.get("solution_md") or "").strip() for r in out)`). 21 에 넣기 전 A 에는 해설이 빈 문항이 442개 있었습니다. 해설이 아예 없던 것(`solution_missing`) 218개, 수식이 깨져 04 가 해설을 비워 두고 원문을 `solution_raw_broken` 에 옮겨 둔 것(`solution_broken`) 59개, 그 밖의 것 165개입니다. 21 이 R4 등으로 몇 개를 빼면서 421 이 되었습니다.
- 이런 문항은 정답 확인만 되고 해설은 나오지 않습니다. 손 보정 파일(06-3)에 `solution_md` 를 적거나, 깨진 해설은 `solution_from_raw` 로 되살릴 수 있습니다(1권 05-2).

### 5. 22 그림 문항 결과 읽기

```
남김 1555 / 뺌 391 -> data\aihub_m\aihub_B_sel.jsonl
보정·제외: {'R2_answer_label': 132, 'kept': 1555, 'excluded': 391, 'R5_choices': 5, 'R6_stem_number': 23, 'R1_sub_label': 60}
빠진 사유: {'보기가 그림': 18, '해설 없음': 208, '해설 깨짐': 28, '객관식인데 보기 없음': 10, '답 여러 개': 17, '그림 상자 좌표 오류': 7, 'R4 소문항 여러 개의 답이 한 칸에 있음': 103}
  M17: 하 8 중 8 상 4
  M22: 하 77 중 99 상 5
  …
  M30: 하 207 중 228 상 28
  M33: 하 4 중 1 상 0
  M34: 하 9 중 16 상 1
```

- 고른 9개 단원의 B 1,946개 가운데 1,555개를 남기고, 그림 1,572장을 `data\aihub_m\figures\` 에 잘라 저장했습니다. 그림이 두 개인 문항이 있어 그림 수가 문항 수보다 많습니다.
- 빠진 이유 1위는 **해설 없음 208** 입니다. 22 는 해설이 없는 그림 문항을 손 보정보다 먼저 빼므로, 손 보정 파일에 해설을 적어도 살아나지 않습니다(06-4 에서 확인한 한계).
- 단원별 줄을 보면 `M33`(상관관계)는 5개만 남았습니다. 07-3 에서 이 단원이 왜 열리지 않는지 확인합니다.

### 6. 결과물이 저장소에 올라가지 않는지 확인

```powershell
git status --short data
git check-ignore -v data\aihub_m\aihub_A.jsonl
```

- 첫 줄은 아무것도 나오지 않아야 합니다.
- 두 번째 줄은 `.gitignore:2:data/	"data\\aihub_m\\aihub_A.jsonl"` 처럼 **어느 파일의 몇째 줄 규칙이 막고 있는지** 보여 줍니다(필자 사본에서는 2째 줄 `data/`). 아무것도 나오지 않으면 그 파일은 올라갈 수 있다는 뜻이니 `.gitignore` 를 확인합니다.
- `data\aihub_m\figures\*.png` 도 `data/` 규칙에 함께 막힙니다. 잘라 낸 그림도 원본의 일부이므로 GitHub 에 올리지 않습니다. 앱에서 쓸 그림은 8장에서 Supabase Storage 에 올립니다.

### 실습

1. `--school 고등학교 --out data\aihub_h` 로 04 를 돌려 고1 문항 수를 확인하세요. 필자 PC 에서는 읽은 JSON 1,071개, 그중 A 854개였습니다.
2. `normalize_report.txt` 에서 `unit_medium_confidence` 수를 찾고, `aihub_A.jsonl` 에서 그 표시가 붙은 문항 하나의 `unit_id` 와 지문을 열어 단원이 맞는지 판단해 보세요(지문은 화면에서만 보고 어디에도 옮겨 적지 않습니다).
3. 22 를 `--units` 없이 돌려 보고, 기본 단원 목록에 `M30`(원의 성질)이 **없다**는 것을 확인하세요. 기본값은 필자 학교 진도에 맞춘 것이라, 여러분 학교에 맞게 항상 적어 주어야 합니다.

### 1권에서 더 보기

- 1권 03-2 원천데이터와 라벨링데이터, zip.part0
- 1권 04-1 04_normalize_aihub.py 실행하기, 04-4 A·B·C 등급과 보고서
- 1권 05-1 보정 규칙 R1~R6, 05-3 그림 문항(B) 고르기와 그림 자르기
