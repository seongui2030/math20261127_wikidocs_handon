07-2 에서 중학교 문항 수천 개를 만들었습니다. 그러나 문항이 많다고 모든 단원 카드가 열리지는 않습니다. 이 쪽에서는 **어느 단원이 열리고 어느 단원이 열리지 않는지**를 학생에게 보여 주기 전에 확인합니다. 그다음 우리 학교 진도에 맞는 단원만 골라 Supabase 에 넣을 파일을 만듭니다.

## 이 장에서 배울 것

- 단원 카드가 열리는 조건(단원 전체 10문항)과 그 코드
- `coverage_after.csv` 로 문항이 모자란 단원 찾기, 21 뒤에 다시 세기
- 모자란 단원은 22 로 그림 문항을 더해 채우기, 그래도 안 되는 단원 알아보기
- 난이도 치우침(하가 대부분인 단원) 읽기
- `pick_units.py` 로 우리 학교 단원만 골라 적재 파일 만들기
- 초등을 넣는다면

## 1. 카드가 열리는 조건

학생 화면은 **풀 수 있는 문항이 있는 단원 카드만** 보여 줍니다(`app/main.py`).

```python
def card_visibility(c) -> dict:
    """이 사용자가 풀 수 있는 문제가 있는 영역·단원 카드만 보이게 한다. 보일 카드가 하나도 없으면 False 도 함께 돌려준다."""
    t = T(c)
    out, any_visible = {}, False
    usable = {u["id"]: bool(t.pool.usable_levels(u["id"], t.rules)) for u in _UNITS}
    for aid, b in area_btns.items():
        show = any(usable[u["id"]] for u in _UNITS if aid in u["areas"])
        out[b] = _vis(show)
    …
    for (aid, uid), b in unit_btns.items():
        out[b] = _vis(usable[uid])
```

"풀 수 있는 난이도"는 엔진이 정합니다(`app/engine.py`).

```python
    def usable_levels(self, unit_id: str, rules: Rules = Rules()) -> list[str]:
        """풀 수 있는 난이도. 단원 전체 문항이 min_pool 개 이상이면 문항이 1개 이상 있는 난이도를 모두 쓴다.
        단원 합계에는 오류 신고로 숨긴 문항도 센다(신고 몇 건으로 단원 카드가 사라지지 않게). 난이도는 숨기지 않은 문항이 있어야 쓴다."""
        total = sum(len(self._cell.get((unit_id, lv), [])) for lv in LEVELS)
        if total < rules.min_pool:
            return []
        c = self.counts(unit_id)
        return [lv for lv in LEVELS if c[lv] > 0]
```

코드 설명

- `rules.min_pool` 의 기본값은 **10** 입니다. 단원의 하·중·상 문항을 모두 합쳐 10개가 안 되면 빈 목록을 돌려주고, 그 단원 카드는 보이지 않습니다.
- 10개를 넘으면 문항이 **1개라도 있는 난이도는 모두** 고를 수 있습니다. 상 문항이 3개뿐이어도 '상'으로 시작할 수 있고, 그 칸이 떨어지면 가장 가까운 난이도로 이어집니다.
- 중학교 35개 단원은 모두 "중학교 복습" 영역 하나에 들어 있습니다(`configs/curriculum_units.yaml` 의 `areas: [middle]`). 그래서 영역 카드는 하나만 열려도 보이고, 그 안의 단원 카드가 하나씩 켜지거나 꺼집니다.

## 2. 단원과 학년 맞추기

`curriculum_units.yaml` 의 중학교 단원에는 학년이 적혀 있지 않습니다. 실제 데이터에서 단원마다 가장 많은 학년을 세어 보면 다음과 같습니다(필자 실행 결과, A+B 기준).

| 학년 | 단원 |
|---|---|
| 중1 | M01 소인수분해, M02 최대공약수와 최소공배수, M03 정수와 유리수의 뜻과 대소, M04 정수와 유리수의 계산, M08 문자의 사용과 식의 값, M09 일차식의 계산, M10 일차방정식, M17 좌표평면과 그래프, M22 기본 도형과 위치 관계, M23 작도와 합동, M24 다각형과 부채꼴, M25 입체도형, M32 도수분포와 상대도수 |
| 중2 | M05 순환소수, M11 일차부등식, M12 연립일차방정식, M13 지수법칙, M14 다항식의 계산, M18 함수의 뜻과 정비례·반비례, M19 일차함수와 그래프, M20 일차함수와 일차방정식, M26 삼각형과 사각형의 성질, M27 도형의 닮음, M34 경우의 수, M35 확률 |
| 중3 | M06 제곱근과 실수, M07 근호를 포함한 식의 계산, M15 곱셈공식과 인수분해, M16 이차방정식, M21 이차함수, M28 피타고라스 정리, M29 삼각비, M30 원의 성질, M31 대푯값과 산포도, M33 상관관계 |

- AI Hub 문항은 2015 교육과정 교과서에서 왔고, 앱의 단원은 2022 교육과정 기준입니다. 그래서 M18(중1 59·중2 77), M28(중2 77·중3 199)처럼 두 학년에 걸친 단원이 있습니다.
- 같은 표는 아래 명령으로 직접 만들 수 있습니다. 프로젝트 폴더에 `unit_grade.py` 로 저장해 실행합니다.

```python
# unit_grade.py : 단원마다 어느 학년 문항이 몇 개인지
import json, sys
from collections import Counter, defaultdict
g = defaultdict(Counter)
for f in sys.argv[1:]:
    for line in open(f, encoding="utf-8"):
        r = json.loads(line)
        g[r["unit_id"]][r["grade_code"]] += 1
for u in sorted(g):
    print(u, dict(g[u].most_common()))
```

```powershell
python unit_grade.py data\aihub_m\aihub_A.jsonl data\aihub_m\aihub_B.jsonl
```

## 3. coverage_after.csv 로 모자란 단원 찾기

04 는 `data\aihub_m\coverage_after.csv` 를 함께 만듭니다. 엑셀로 열 수 있습니다.

```
unit_id,unit_name,A_low,A_mid,A_high,usable_low,usable_mid,usable_high
M04,정수와 유리수의 계산,402,31,3,403,35,8
M17,좌표평면과 그래프,2,2,2,17,22,10
M22,기본 도형과 위치 관계,5,5,0,107,133,14
M26,삼각형과 사각형의 성질,5,4,0,210,331,31
M30,원의 성질,1,3,0,242,287,46
M33,상관관계,2,0,0,10,2,0
…
```

| 열 | 뜻 |
|---|---|
| `A_low/mid/high` | 바로 쓸 수 있는 A 문항 수 (21 보정 **전**) |
| `usable_*` | A + B (그림 문항까지 **모두 살린다면**) |

A 만 합쳐 10개가 안 되는 중학교 단원은 M17(6), M26(9), M30(4), M33(2) 넷입니다. 도형·그래프·통계 단원, 곧 **그림이 있어야 풀 수 있는 단원**입니다.

### 21 뒤에 다시 세기

`coverage_after.csv` 는 21 보정 전의 수입니다. 21 이 R4 로 문항을 빼므로, 10개 근처인 단원은 다시 세어야 합니다. 아래 `pick_units.py`(5절)를 쓰면 바로 셀 수 있습니다.

| 단원 | csv 의 A | 21 뒤 A | 카드 |
|---|---|---|---|
| M22 기본 도형과 위치 관계 | 10 | **9** | 안 열림 |
| M25 입체도형 | 10 | **9** | 안 열림 |
| M23 작도와 합동 | 10 | 10 | 겨우 열림 |
| M24 다각형과 부채꼴 | 12 | 11 | 열림 |
| M34 경우의 수 | 12 | 12 | 열림 |

csv 만 보고 "10개니까 열린다"고 판단하면 틀립니다. 한 개 차이로 카드가 사라지므로, **적재할 파일 그대로** 세는 습관을 들입니다.

## 4. 그림 문항으로 채우기, 그래도 안 되는 단원

07-2 에서 22 를 `--units M17,M22,M23,M24,M25,M26,M30,M33,M34` 로 돌렸습니다. A(21 뒤)와 B(22 뒤)를 합친 수는 다음과 같습니다.

| 단원 | A | B 남김 | 합 | 카드 |
|---|---|---|---|---|
| M17 좌표평면과 그래프 | 6 | 20 | 26 | 열림 |
| M22 기본 도형과 위치 관계 | 9 | 181 | 190 | 열림 |
| M26 삼각형과 사각형의 성질 | 9 | 495 | 504 | 열림 |
| M30 원의 성질 | 4 | 463 | 467 | 열림 |
| **M33 상관관계** | 2 | 5 | **7** | **안 열림** |

M33 은 csv 의 `usable` 이 12(10+2+0)였는데 22 를 거치니 5개만 남았습니다. 산점도를 읽는 문항이라 그림 문항이 대부분이고, 그중 해설이 없거나 답이 여러 개인 문항이 빠졌기 때문입니다. 시뮬레이션으로 확인합니다(A·B 합친 파일 만드는 법은 06-5).

```powershell
python scripts\sim_session.py --file data\aihub_m\aihub_AB.jsonl --unit M33
```

```
M33 문항 수  하 6 / 중 1 / 상 0  (한 칸이 10개 미만이면 얇은 칸)
이 단원은 사용할 수 있는 난이도가 없습니다: ['no_usable_level', 'thin:high', 'thin:low', 'thin:mid']
```

A 2개(하 2)와 B 5개(하 4, 중 1)를 합친 7개입니다. 단원 전체가 10개 미만이라 어느 난이도도 쓸 수 없습니다(`no_usable_level`).

> **필자 학교 앱과 숫자가 다른 까닭**
> 이 책의 숫자는 실습 압축파일에서 **손 보정 없이 새로 실행한 값**입니다. 필자 학교에서 운영 중인 앱은 손 보정(1권 05-2)과 오류 신고 처리(1권 13-1)를 거친 문항이 들어 있어, 2026년 12월 확인 때 M33 이 하 6 · 중 4 · 상 1 = **11문항으로 열려** 있었습니다(지문에 그래프가 빠진 오류도 신고 처리로 수정 완료).
> 반대로 운영 앱의 M25(16문항)·M30(12문항)은 이 책보다 훨씬 적습니다. 22 를 기본 단원 목록으로 돌려 이 두 단원의 그림 문항이 들어가지 않았기 때문입니다(아래 "기본 단원 목록에 기대지 않기").
> 여러분이 같은 명령을 돌리면 이 책과 같은 숫자가, 손 보정과 신고 처리를 더해 갈수록 여러분 학교만의 숫자가 나옵니다.

M33 을 꼭 쓰려면 두 가지 길이 있습니다.

1. 교사가 문항을 직접 만들어 넣는다(1권 12-2 의 적재 방식과 같은 JSONL 로).
2. 22 에서 빠진 문항(`aihub_B_sel_excluded.jsonl`) 가운데 해설만 없는 것을 골라 손 보정한다. 다만 지금 코드는 해설 없음을 손 보정보다 먼저 빼므로 **이 길은 막혀 있습니다**(06-4).

### 기본 단원 목록에 기대지 않기

22 의 `--units` 기본값은 `M17,M22,M23,M24,M26,M33,U11,U19` 입니다. 필자 학교의 진도에 맞춘 값이라 **M25 입체도형, M30 원의 성질이 없습니다.** 기본값으로 돌리면 이 두 단원은 그림 문항이 하나도 들어오지 않습니다. 손 보정 없이 새로 만들면 A 만 9개, 4개라 카드가 열리지 않습니다. 필자 학교 앱은 손 보정으로 A 를 늘려 16개, 12개로 열려 있지만, 그림 문항 수백 개는 여전히 빠져 있습니다. 그래서 이 책은 22 를 쓸 때마다 `--units` 를 적습니다.

## 5. 난이도 치우침 읽기

카드가 열려도 난이도가 고르지는 않습니다. 중1 단원 몇 개를 A+B 로 세면 다음과 같습니다.

| 단원 | 하 | 중 | 상 |
|---|---|---|---|
| M04 정수와 유리수의 계산 | 396 | 33 | 7 |
| M08 문자의 사용과 식의 값 | 167 | 22 | 7 |
| M09 일차식의 계산 | 337 | 41 | 3 |
| M02 최대공약수와 최소공배수 | 45 | 79 | 27 |

- AI Hub 의 난이도(`difficulty`)는 원본 라벨을 그대로 옮긴 것입니다. 계산 단원은 '하' 라벨이 대부분입니다.
- 상 문항이 몇 개뿐인 단원에서 '상'을 고른 학생은 금방 그 칸을 다 풀고 가까운 난이도로 넘어갑니다.
- 엔진은 풀이를 시작할 때 난이도 칸마다 문항 수를 보고, 10개 미만인 칸에 `thin:〈난이도〉` 표시를 붙입니다(`start_session` 의 `if n < rules.min_pool: flags.add(f"thin:{lv}")`). 이 표시는 풀이를 마친 뒤의 요약에서 **교사 계정에만** `교사용 표시: 문항 부족(상)` 으로 보입니다(`format_summary_md(…, teacher=is_teacher(c))`). 학생에게는 보이지 않습니다.

시뮬레이션은 A·B 를 합친 파일로 합니다(06-5 와 같은 방법으로 합칩니다).

```powershell
python -c "open('data/aihub_m/load_m1_AB.jsonl','w',encoding='utf-8').write(open('data/aihub_m/load_m1/aihub_A_fixed.jsonl',encoding='utf-8').read()+open('data/aihub_m/load_m1/aihub_B_m1.jsonl',encoding='utf-8').read())"
python scripts\sim_session.py --file data\aihub_m\load_m1_AB.jsonl --unit M04 --level high
```

`load_m1` 폴더는 6절에서 만듭니다. 6절을 마친 뒤 실행하세요. 필자 PC 의 결과입니다.

```
M04 문항 수  하 396 / 중 33 / 상 7  (한 칸이 10개 미만이면 얇은 칸)
  1번째 [사다리] 난이도 상 …       오답 -> 다음 난이도 상
  2번째 [사다리] 난이도 상 …       정답 -> 다음 난이도 상
  3번째 [사다리] 난이도 상 …       오답 -> 다음 난이도 상
  4번째 [재도전] 난이도 상 …       오답 -> 다음 난이도 상
  5번째 [사다리] 난이도 상 …       오답 -> 다음 난이도 중
  6번째 [재도전] 난이도 중 …       정답 -> 다음 난이도 중
  …
끝: 8문제 중 3문제 정답 | 최종 난이도 중 | 재도전 해결 2 | 반복 오답 0 | 표시 ['thin:high']
```

- 출력의 `…` 자리에는 문항 id(`source_ref`)가 나옵니다.
- 상 칸이 7개라 시작부터 `thin:high` 가 붙었습니다. 이 시뮬레이션의 가상 학생은 상에서 연달아 틀려 중으로 내려갔습니다.
- 담임이 이 표시를 보면 "이 단원은 상 문항이 모자라다"고 이해하면 됩니다.

## 6. 우리 학교 단원만 골라 적재 파일 만들기

필요한 단원만 넣으면 학생 화면에 진도와 상관없는 카드가 뜨지 않습니다. `06_load_supabase.py` 에는 단원을 고르는 옵션이 없으므로, 적재 **전에** 파일을 거릅니다. 프로젝트 폴더에 `pick_units.py` 로 저장합니다.

```python
# pick_units.py : 문항 파일에서 고른 단원만 남겨 적재용 파일을 만든다
#   python pick_units.py --units M01,M02 --out-dir data\aihub_m\load data\aihub_m\aihub_A_fixed.jsonl data\aihub_m\aihub_B_m1.jsonl
#   입력 파일마다 같은 이름으로 --out-dir 에 따로 저장한다(A·B 는 열 구성이 달라 06 을 파일별로 돌려야 함).
#   화면의 개수는 모든 입력을 합친 값 = 학생 화면의 단원 카드가 보게 될 문항 수.
import argparse, json
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+", type=Path, help="읽을 문항 파일들 (21·22 결과)")
ap.add_argument("--units", required=True, help="남길 단원 id, 쉼표로")
ap.add_argument("--out-dir", required=True, type=Path, help="결과를 저장할 폴더 (없으면 만듦)")
a = ap.parse_args()
keep = set(a.units.split(","))
a.out_dir.mkdir(parents=True, exist_ok=True)
n = Counter()
for f in a.files:
    out = a.out_dir / f.name
    k = 0
    with open(out, "w", encoding="utf-8") as fo:
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if r["unit_id"] in keep:
                fo.write(line)
                n[(r["unit_id"], r["difficulty"])] += 1
                k += 1
    print(f"저장: {out}  ({k}문항)")
for u in sorted(keep):
    lo, mi, hi = n[(u, "low")], n[(u, "mid")], n[(u, "high")]
    tot = lo + mi + hi
    print(f"{u}: 하 {lo} 중 {mi} 상 {hi}  합 {tot}" + ("  <- 10개 미만: 카드 안 열림" if tot < 10 else ""))
```

코드 설명

- 원본 줄(`line`)을 **그대로** 옮겨 씁니다. 다시 JSON 으로 만들지 않으므로 21·22 가 만든 내용이 한 글자도 바뀌지 않습니다.
- 입력 파일마다 **따로** 저장합니다. B 문항에는 그림 경로 열(`figure_paths`)이 있고 A 에는 없습니다. 06 은 한 번 실행에서 모든 행의 열 구성이 같아야 하므로(PostgREST 요구), 두 종류를 한 번에 주면 뒤쪽 종류를 "추가 열 구성이 다른 행과 다름" 으로 뺍니다. 필자가 시험했을 때 한 파일에 섞어도, `--file` 에 두 파일을 함께 주어도 B 문항이 빠졌습니다.
- 개수는 모든 입력을 **합쳐서** 셉니다. 학생 화면의 카드도 A·B 를 합친 수로 열리기 때문입니다.

### 실습: 중1 단원만

중1 13개 단원을 고르고, 그림 문항도 같은 단원으로 다시 뽑습니다.

```powershell
$U = "M01,M02,M03,M04,M08,M09,M10,M17,M22,M23,M24,M25,M32"
python scripts\22_aihub_b_figures.py --src data\aihub_m\aihub_B.jsonl --out data\aihub_m\aihub_B_m1.jsonl --ov data\aihub_m\none.jsonl --units $U --raw $D --fig-dir data\aihub_m\figures_m1
python pick_units.py --units $U --out-dir data\aihub_m\load_m1 data\aihub_m\aihub_A_fixed.jsonl data\aihub_m\aihub_B_m1.jsonl
```

필자 PC 의 결과입니다.

```
남김 753 / 뺌 250 -> data\aihub_m\aihub_B_m1.jsonl
…   (22 의 보정·제외, 빠진 사유, 단원별 그림 문항 수 줄은 07-2 5절과 같은 모양이라 줄임)
저장: data\aihub_m\load_m1\aihub_A_fixed.jsonl  (1774문항)
저장: data\aihub_m\load_m1\aihub_B_m1.jsonl  (753문항)
M01: 하 99 중 17 상 2  합 118
M02: 하 45 중 79 상 27  합 151
M03: 하 27 중 17 상 3  합 47
M04: 하 396 중 33 상 7  합 436
M08: 하 167 중 22 상 7  합 196
M09: 하 337 중 41 상 3  합 381
M10: 하 161 중 39 상 6  합 206
M17: 하 10 중 10 상 6  합 26
M22: 하 81 중 104 상 5  합 190
M23: 하 27 중 41 상 8  합 76
M24: 하 73 중 89 상 8  합 170
M25: 하 38 중 95 상 16  합 149
M32: 하 125 중 247 상 9  합 381
```

13개 단원이 모두 10개를 넘어 카드가 열립니다. 그림은 `data\aihub_m\figures_m1\` 에 763장이 생겼습니다.

### 적재 전 점검(dry-run)

06 을 **파일마다 한 번씩** `--dry-run` 으로 돌립니다. 네트워크를 쓰지 않으므로 Supabase 설정 없이도 됩니다.

```powershell
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_A_fixed.jsonl --dry-run
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_B_m1.jsonl --dry-run
```

```
읽음: 적재 대상 1774개 / 제외 0개 / 파일 안 중복 0개
  출처: ['aihub']  학년: {'m1': 1774}  난이도: {'mid': 411, 'low': 1314, 'high': 49}
[dry-run] 네트워크를 사용하지 않았습니다. 이상이 없으면 --dry-run 을 빼고 실행하세요.
읽음: 적재 대상 753개 / 제외 0개 / 파일 안 중복 0개
  출처: ['aihub']  학년: {'m1': 753}  난이도: {'high': 58, 'mid': 423, 'low': 272}
  추가 열(005/006 SQL 필요): figure_paths
[dry-run] 네트워크를 사용하지 않았습니다. 이상이 없으면 --dry-run 을 빼고 실행하세요.
```

- 두 줄 모두 **제외 0개** 여야 합니다. 제외가 있으면 `load_failed.jsonl` 에 이유가 적힙니다.
- B 파일의 `추가 열(005/006 SQL 필요): figure_paths` 는 Supabase 에 SQL 005·006 을 먼저 실행해야 한다는 뜻입니다(8장 08-1).
- 적재된 문항은 `status` 가 `draft`(검수 전)입니다. 학생에게는 검수해 `published` 로 바꾼 문항만 나갑니다(체험 모드는 예외로 `STUDENT_POOL=draft`). 실제 적재·그림 올리기·공개는 8장에서 합니다.
- 나중에 다른 단원을 더 넣었다면, 퇴역 스크립트 `07_retire_missing.py` 에는 **지금까지 적재한 파일을 모두** 줍니다. 일부만 주면 나머지 문항이 퇴역(학생 화면에서 사라짐) 처리됩니다(1권 12-2).

## 7. 초등을 넣는다면

초등은 중·고등과 따로 처리합니다. 1권 07장에서 실제로 돌린 흐름입니다.

```powershell
python scripts\04_normalize_aihub.py --root $D --out data\aihub_elementary --school 초등학교
# 21·22 는 --strict 로 (초등 원본의 번호 찌꺼기·$ 짝 깨짐·해설이 답을 말하지 않음 등 S1~S9 점검)
```

- 초등 A 2,562 문항은 `--strict` 를 거쳐 1,571 문항이 남았습니다(1권 07-3). 가장 많이 빠진 이유는 해설이 정답을 말하지 않는 문항(S3)이었습니다.
- 22 는 초등에 `--strict --units all` 을 줍니다. 초등 단원은 E01~E48 이고 영역은 학년별(e3~e6)입니다.
- 초등 문항의 정확한 명령·파일 이름은 1권 07-3, 07-5 를 그대로 따릅니다. 이 책의 `pick_units.py` 는 초등 파일에도 그대로 쓸 수 있습니다.

## 실습

1. `pick_units.py` 로 우리 학교 이번 학기 진도 단원만 골라 보세요. 10개 미만 경고가 나오는 단원이 있다면, 22 의 `--units` 에 그 단원을 넣어 다시 돌리면 해결되는지 확인하세요.
2. `--units` 에 M33 을 더해 `pick_units.py` 를 돌리고 경고 줄을 확인하세요. 그다음 `sim_session.py --unit M33` 결과와 비교해 보세요.
3. M04 를 `--seed` 값을 바꿔 가며(`--seed 1`, `--seed 2` …) 다시 시뮬레이션하고, 몇 번째 문제에서 난이도가 바뀌는지 비교해 보세요. 상 문항이 27개인 M02 와도 비교해 보세요.

## 1권에서 더 보기

- 1권 06-1 curriculum_units.yaml: 영역과 단원, 06-2 성취기준 → 단원 매핑
- 1권 05-4 엔진으로 시뮬레이션: sim_session.py
- 1권 07장 초등 3~6학년 추가하기(07-3 정규화와 엄격 점검, 07-5 그림 문항·앱 연결·DB 반영)
- 1권 12-2 문항 적재와 퇴역: 06·07
