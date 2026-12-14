## 06-2. 정규화 실습: 04_normalize_aihub.py

라벨 JSON은 "그림 위 어디에 무엇이 쓰여 있는지"를 상자 단위로 적은 것입니다(06-1). 앱이 쓰려면 이것을 **문항 한 줄**로 바꿔야 합니다. 지문, 보기 다섯 개, 정답, 해설, 단원, 난이도가 한 줄에 정리되어야 합니다. 이 작업을 **정규화**라고 하고, `scripts/04_normalize_aihub.py` 가 합니다. 정규화하면서 바로 쓸 수 있는 문항(A), 그림이 있어야 하는 문항(B), 사람이 봐야 하는 문항(C)으로 나눕니다.

### 이 장에서 배울 것

- 04 실행과 보고서 읽기 (A 114 · B 20 · C 26)
- 정규화된 문항 한 줄의 구조
- 고친 것(flags)과 C가 된 이유(reasons) 읽기, 결함과 짝짓기
- 정답 상자에 번호가 빠진 경우 정답을 추론하는 코드

### 따라 하기

```powershell
python scripts\04_normalize_aihub.py --root practice_data\aihub_sample --out practice_data\norm
```

- `--root`: 라벨 zip을 찾을 폴더. 이 아래를 모두 뒤져 `TL_*.zip`, `VL_*.zip` 을 찾습니다. **압축을 풀지 않고** zip 안의 JSON을 바로 읽습니다.
- `--out`: 결과를 둘 폴더.

### 화면·결과

```
AI Hub 정제 결과  (읽은 JSON 160개, 중복 source_ref 0개 제외, 출력 160개)
등급: A 114 | B 20 | C 26
  - A+B(사용 가능 후보) 134개 / 바로 쓸 수 있는 A 114개
C 가 된 이유(한 문항에 이유가 여러 개일 수 있음):
  - choices_incomplete: 16
  - broken_math_in_stem_or_choice:glued_digit: 10
고친 것 / 표시한 것 (문항 수):
  - solution_missing: 20
  - answer_marker_inferred: 16
  - html_cleaned: 16
  - table_rendered: 2
  - decimal_space_fixed: 2
표 변환: 찾은 표 2개 -> 마크다운 표 2, div 격자 0, 병합 칸이라 HTML 표 0, 실패 0
단원 매핑: 2022 기준 160개, 2015 코드로 보충 0개, 매핑 실패 0개, 신뢰도 낮음(검토 필요) 0개
[저장] practice_data\norm
```

`practice_data\norm\` 에 생긴 파일:

| 파일 | 내용 |
|---|---|
| `aihub_A.jsonl` | **A 등급 114문항**: 지문·보기·정답이 글자로 완비 |
| `aihub_B.jsonl` | **B 등급 20문항**: A 조건은 갖췄지만 그림이 있어야 풀림 (06-4) |
| `aihub_C.jsonl` | **C 등급 26문항**: 보기가 모자라거나 글자가 깨짐. 이유가 함께 기록됨 |
| `normalize_report.txt` | 위 화면 내용과 같은 보고서 |
| `coverage_after.csv` | 단원 x 난이도별 문항 수(A만, A+B). 어느 단원 카드가 열릴지 미리 보는 표 |

#### 보고서와 결함 짝짓기

보고서의 숫자는 06-1의 결함 표와 정확히 맞습니다. 결함마다 몇 문항에 들어갔는지 세어 보면 이렇습니다.

| 보고서 줄 | 문항 수 | 짝이 되는 결함 | 왜 그 수인가 |
|---|---|---|---|
| C `choices_incomplete` | 16 | 6 오답 상자 빠짐 | 단원 8개 x 결함 6 자리 2개(순서 6·16), 모두 객관식 |
| C `glued_digit` | 10 | 9 수식 밖 숫자 | 수식이 있는 단원 5개(E01·E25·M04·M10·U04) x 2 |
| `answer_marker_inferred` | 16 | 2 정답 번호 빠짐 | 8 x 2, 모두 객관식 → 04가 **고쳐서** A로 |
| `html_cleaned` | 16 | 5 HTML 껍데기 | 8 x 2 (U12 2개는 HTML 표) → 고쳐서 A로 |
| `table_rendered` | 2 | 5 (U12의 표) | 표를 마크다운 표로 바꿈 |
| `decimal_space_fixed` | 2 | 4 소수점 띄어쓰기 | M04 x 2 |
| `solution_missing` | 20 | 8 해설 없음 (+ 그림 문항의 3 자리) | 8 x 2 = 16, 그림 문항 4개 더함 |
| B 등급 | 20 | (결함 아님) 그림 문항 | M17·M22 x 10 |

결함 1(소문항 번호)·3(주관식 정답 앞 번호)·7(원본 문항 번호)은 **보고서에 나오지 않습니다.** 04는 이 결함을 알아채지 못하고 A 등급으로 통과시킵니다. 이것을 잡는 것이 다음 단계 21번입니다(06-3).

#### 정규화된 문항 한 줄

`aihub_A.jsonl` 의 한 줄(결함 4가 있던 문항)을 보기 좋게 펼치면 이렇습니다.

```json
{
 "source": "aihub", "source_ref": "EX_중등_1_000005", "grade_code": "m1", "unit_id": "M04",
 "difficulty": "high", "qtype": "multiple_choice",
 "stem_md": "다음을 계산하시오. $(-2.7)+0.9$",
 "choices": ["① $-1.8$", "② $1.8$", "③ $-0.8$", "④ $-2.8$", "⑤ $3.6$"],
 "answer": "1", "accepted_answers": [],
 "solution_md": "$(-2.7)+0.9=-1.8$",
 "figure_description": null, "figure_path": null,
 "verified": false, "status": "draft",
 "source_meta": { "tier": "A", "reasons": [], "flags": ["decimal_space_fixed"],
                  "zip": "VL_05.중학교_1학년_01.객관식.zip", "json": "EX_중등_1_000005.json",
                  "standard_2022": "[9수01-05] …", "unit_confidence": "high", ... }
}
```

- 라벨의 `$(-2. 7)+0. 9$` 가 `$(-2.7)+0.9$` 로 고쳐졌고, `flags` 에 `decimal_space_fixed` 가 남았습니다.
- 객관식 `answer` 는 보기 번호(`"1"`)입니다. 주관식은 정답 글자(`"-6"`)이고, 채점할 때 함께 인정할 답이 `accepted_answers` 에 들어갑니다.
- `unit_id` 는 2022 성취기준 코드 `[9수01-05]` 로 찾은 단원입니다(대응표 `configs/standard_unit_map.csv`).
- `status: "draft"` 는 아직 사람이 검수하지 않았다는 뜻입니다. 운영에서 학생에게는 기본적으로 이용 허락을 확인한 `published` 문항만 나갑니다. 체험 모드는 예시 문항이 모두 `draft` 라서 `STUDENT_POOL=draft` 로 검수 전 문항도 보이게 켭니다(02-5).
- `source_meta` 에는 원본 zip·JSON 이름이 남습니다. 나중에 문제가 생겼을 때 원본을 거꾸로 찾아가는 단서입니다.

#### 고친 문항, C로 보낸 문항: 전후 비교

| 결함 | 라벨의 글자 | 정규화 결과 | 등급 |
|---|---|---|---|
| 2 정답 번호 빠짐 | 정답 `$16$`, 오답 `② $-16$ ③ $18$` / `④ $26$ ⑤ $14$` | 보기 `① $16$ … ⑤ $14$`, 정답 `1` | A |
| 5 HTML 껍데기 | `<div>다음을 계산하시오. $(-5)+8$</div>` | `다음을 계산하시오. $(-5)+8$` | A |
| 5 HTML 표 (U12) | `…것이다.<table><tr><td>$x$</td><td>1</td>…</table> $f(2)+f(3)$ …` | 아래 마크다운 표 | A |
| 6 오답 상자 빠짐 | 정답 `① $6$`, 오답 `② $4$ ③ $-6$` / `④ $16$` | 보기 비움, 이유 `choices_incomplete` | **C** |
| 9 수식 밖 숫자 | `… $(-10) \times 4+12 \div 4$4` | 그대로, 이유 `glued_digit` | **C** |

표 문항은 이렇게 바뀝니다.

```
다음 표는 함수 $f$ 의 대응을 나타낸 것이다.

| $x$ | 1 | 2 | 3 |
| --- | --- | --- | --- |
| $f(x)$ | 14 | 19 | 24 |

$f(2)+f(3)$ 의 값을 구하시오.
```

**C로 보내는 기준**은 "억지로 고치면 틀릴 수 있는가"입니다. 보기 ⑤가 아예 없는 문항은 ⑤가 무엇이었는지 알 수 없습니다. `$…$4` 의 `4` 는 수식 안에 있어야 했는지(`÷ 44`?), 뒤 문장의 일부인지 알 수 없습니다. 이런 문항을 추측으로 고쳐 학생에게 내면 정답이 틀린 문제가 됩니다. 그래서 04는 **고칠 수 있는 것만 고치고, 나머지는 C로 빼서 사람에게 넘깁니다.**

### 핵심 코드: 정답 번호 추론과 등급 (scripts/04_normalize_aihub.py)

```python
        # 정답 상자에만 번호가 빠진 경우: 번호가 붙은 선택지가 4개이고 번호 없는 정답 상자가 1개면, 빠진 번호가 정답이다
        inferred = None
        plain = [it for it in ans_items if it.kind != "figure"]
        if (not conflict and len(plain) == 1 and not any(c in CIRCLED for c in plain[0].text)
                and len([d for d in CIRCLED if d not in merged]) == 1 and plain[0].text.strip()):
            inferred = next(d for d in CIRCLED if d not in merged)
            merged[inferred] = plain[0].text.strip()
            flags.add("answer_marker_inferred")
        if conflict:
            reasons.append("choice_conflict")
        if all(d in merged and merged[d] for d in CIRCLED):
            choices = [f"{d} {merged[d]}" for d in CIRCLED]
        else:
            reasons.append("choices_incomplete")
```

```python
    # ---- 등급
    if reasons:
        tier = "C"
    elif stem_figs or choice_figs:
        tier = "B"
    else:
        tier = "A"
```

**핵심 설명**

- **`merged`** 는 오답 상자들을 쪼개 모은 `{번호: 보기}` 사전입니다. `② $-16$ ③ $18$` 처럼 상자 하나에 보기 두 개가 들어 있어도 번호를 기준으로 나눕니다.
- **추론은 조건이 아주 좁습니다.** 번호 붙은 보기가 정확히 4개이고, 빠진 번호가 딱 하나이고, 번호 없는 정답 상자가 딱 하나일 때만 "빠진 번호 = 정답"으로 봅니다. 조건 하나라도 어긋나면 추론하지 않습니다. 결함 6(오답 상자가 빠짐)은 정답 상자에 번호가 있어 이 조건에 걸리지 않으므로, 보기가 넷뿐인 채로 `choices_incomplete` 가 됩니다.
- **등급은 세 줄로 정해집니다.** C의 이유(`reasons`)가 하나라도 있으면 C, 지문이나 보기에 그림 상자가 있으면 B, 나머지는 A. 해설은 등급과 별개입니다. 해설이 없으면 `solution_md` 를 비우고 `solution_missing` 표시만 남깁니다. 해설은 나중에 채우거나(06-3 손 보정), 해설이 꼭 있어야 하는 경우에는 그 문항을 뺍니다(21 `--strict`, 22).
- **글자 깨짐 탐지**는 정규식 세 개(`DAMAGE_CHECKS`)입니다. 그중 `GLUED_DIGIT = (?<=[A-Za-z0-9)\]}])\$\d` 는 "글자나 닫는 괄호 바로 뒤에서 `$` 가 끝나고 숫자가 이어지는" 모양을 찾습니다. `$…4$4` 같은 것입니다. 실제 AI Hub 데이터 조사(1권 03-4)에서 검증한 규칙을 그대로 씁니다.

### 직접 해 보기

1. `practice_data\norm\aihub_C.jsonl` 을 VS Code로 열고 `Ctrl+F` 로 `choices_incomplete` 를 찾아봅니다. 그 문항의 `source_meta.zip` 과 `json` 을 보고 06-1의 방법으로 원본 라벨을 열어, 오답 상자가 정말 하나 빠졌는지 확인합니다.
2. `coverage_after.csv` 를 엑셀로 열어 M17·M22 줄을 봅니다. A만 세면 하 2 · 중 4 · 상 2 이지만, B(그림 문항)를 더한 `usable` 은 하 6 · 중 8 · 상 4 입니다. 단원 카드는 그 단원 문항이 10개 이상이어야 열리는데(1권 08-3 얇은 단원 규칙), A만으로는 8개뿐이라 그림 문항을 살리지 않으면 이 두 단원 카드가 열리지 않습니다. 06-4에서 그림 문항을 살리는 이유입니다.
3. 아래 명령으로 A 등급 문항 중 해설이 없는 문항이 몇 개인지 세어 봅니다. (16개. 그림 문항 4개는 B에 있습니다.)

   ```powershell
   python -c "import json; print(sum(1 for l in open('practice_data/norm/aihub_A.jsonl', encoding='utf-8') if json.loads(l)['solution_md'] is None))"
   ```

### 1권에서 더 보기

- 1권 04-1 04_normalize_aihub.py 실행하기
- 1권 04-2 표 HTML 을 표 글자로
- 1권 04-3 문항 하나 정규화하기: normalize_one
- 1권 04-4 A·B·C 등급과 보고서
