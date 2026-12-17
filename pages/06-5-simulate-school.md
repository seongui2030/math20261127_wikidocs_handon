문항 파일이 준비되면 학생에게 내기 전에 **가상 학생**에게 먼저 풀려 봅니다. 문항이 너무 적은 단원은 없는지, 학습 사다리가 예상대로 오르내리는지, DB도 서버도 없이 PC에서 바로 확인할 수 있습니다. 이 쪽에서는 가상 학생 한 명(`sim_session.py`)에서 시작해, 2~5장에서 쓴 **가상 학교 전체**(`make_demo_school.py`)를 직접 만들어 봅니다. 마지막으로 생성기가 넣은 멘토링 '효과'를 바꿔 가며, 5장의 통계가 그 효과를 얼마나 잘 찾아내는지 실험합니다.

## 이 장에서 배울 것

- `sim_session.py` 로 가상 학생 한 명의 풀이 과정 보기, 얇은 단원 확인
- `make_demo_school.py` 가 가상 학교를 만드는 방법
- 효과를 0 · 0.5 · 1.0으로 바꿔 가상 학교를 만들고 통계 결과 비교하기
- 효과가 있어도 못 찾는 경우, 효과가 없어도 찾았다고 나오는 경우가 얼마나 되는지

## 따라 하기 ①: 가상 학생 한 명

```powershell
python scripts\sim_session.py --file practice_data\norm\aihub_A_fixed.jsonl --unit M04
```

```
M04 문항 수  하 6 / 중 8 / 상 2  (한 칸이 10개 미만이면 얇은 칸)
  1번째 [사다리] 난이도 하 EX_중등_1_000011       정답 -> 다음 난이도 중
  2번째 [사다리] 난이도 중 EX_중등_1_000009       정답 -> 다음 난이도 상
  3번째 [사다리] 난이도 상 EX_중등_1_000015       오답 -> 다음 난이도 상
  4번째 [사다리] 난이도 상 EX_중등_1_000005       오답 -> 다음 난이도 중
  5번째 [사다리] 난이도 중 EX_중등_1_000018       정답 -> 다음 난이도 상
  6번째 [재도전] 난이도 상 EX_중등_1_000015       오답 -> 다음 난이도 상
  7번째 [재도전] 난이도 상 EX_중등_1_000005       오답 -> 다음 난이도 상
  8번째 [사다리] 난이도 중 EX_중등_1_000004       정답 -> 다음 난이도 상
끝: 8문제 중 4문제 정답 | 최종 난이도 상 | 재도전 해결 0 | 반복 오답 0 | 표시 ['level_fallback:high->mid', 'thin:high', 'thin:low', 'thin:mid']
```

- **[사다리]** 는 맞히면 한 단계 오르고 틀리면 내려가는 학습 사다리, **[재도전]** 은 틀린 문제를 다시 내는 차례입니다(2-2, 1권 08-4).
- 가상 학생은 난이도별 정답률(기본 하 0.8, 중 0.6, 상 0.4)대로 맞히고 틀립니다. `--acc 0.95 0.9 0.8` 처럼 바꿀 수 있습니다. 잘하는 학생으로 바꾸면 하 → 중 → 상을 연달아 맞히고 3문제 만에 끝납니다.
- **표시**: `thin:low` 등은 그 난이도 칸의 문항이 10개 미만이라는 경고입니다. 예시 데이터는 단원마다 16~20문항이라 모든 칸이 얇습니다. `level_fallback:high->mid` 는 상 문항이 바닥나서 중 문항을 냈다는 뜻입니다(8번째).

### 얇은 단원 확인

M17로 바꿔 봅니다.

```powershell
python scripts\sim_session.py --file practice_data\norm\aihub_A_fixed.jsonl --unit M17
```

```
M17 문항 수  하 2 / 중 4 / 상 2  (한 칸이 10개 미만이면 얇은 칸)
이 단원은 사용할 수 있는 난이도가 없습니다: ['no_usable_level', 'thin:high', 'thin:low', 'thin:mid']
```

A 문항만으로는 M17이 8문항이라, **단원 전체 10문항 미만이면 열지 않는** 규칙(`Rules.min_pool`, 1권 08-3)에 걸립니다. 06-4에서 만든 그림 문항을 합치면 어떻게 될까요?

```powershell
python -c "open('practice_data/norm/aihub_AB.jsonl','w',encoding='utf-8').write(open('practice_data/norm/aihub_A_fixed.jsonl',encoding='utf-8').read()+open('practice_data/norm/aihub_B_sel.jsonl',encoding='utf-8').read())"
python scripts\sim_session.py --file practice_data\norm\aihub_AB.jsonl --unit M17
```

```
M17 문항 수  하 6 / 중 6 / 상 4  (한 칸이 10개 미만이면 얇은 칸)
  1번째 [사다리] 난이도 하 EX_중등_1_000051       정답 -> 다음 난이도 중
  ...
끝: 8문제 중 4문제 정답 | 최종 난이도 상 | 재도전 해결 1 | 반복 오답 0 | 표시 ['thin:high', 'thin:low', 'thin:mid']
```

16문항이 되어 단원이 열립니다. 그림 문항을 살리는 일(06-4)이 왜 필요한지 숫자로 확인한 셈입니다.

> 두 파일을 합칠 때 PowerShell 5.1의 `Get-Content … | Set-Content` 를 쓰면 기본 인코딩 때문에 한글이 깨질 수 있습니다. 위처럼 파이썬으로 합치면 안전합니다.

## 따라 하기 ②: 가상 학교 만들기

```powershell
python scripts\make_demo_school.py
```

```
가상 학교: 학생 75·담임 3·관리자 1 | 풀이 기록 13507줄 | 멘토링 385번 -> D:\연수\math-ai-tutor-2022\practice_data\demo_school\db.json
체험 모드 실행:  $env:DEMO = "on"; python -m app.server   ->  http://localhost:7860
```

둘째 줄은 서버를 바로 켜는 방법을 알려 주는 안내입니다. 이 책에서는 운영 변수를 함께 정리해 주는 `scripts\demo.ps1` 로 켭니다(02-1).

이 명령은 세 가지를 차례로 합니다.

1. **문항 만들기**: 06-1~06-4의 명령(예시 데이터 → 04 → 21 → 22)을 그대로 실행합니다.
2. **가상 학교 꾸리기**: 관리자 1, 담임 3, 학생 75(1학년 1~3반 x 25명). 학생마다 실력(`theta`)과 공부하러 오는 확률(`p`)을 무작위로 정합니다. 반마다 실력 상위 8명이 멘토로 신청합니다.
3. **3개월 살아 보기**: 2026-09-01부터 11-30까지 학교 오는 날마다 학생 한 명 한 명이 실제 엔진(`app/engine.py`)으로 문제를 풀고, 그 기록을 `answer_log` 로 남깁니다. 1·2반에서 한 번에 2문제 이상 틀린 학생은 절반의 확률로 같은 반 멘토에게 도움을 받습니다.

결과 `db.json` 은 Supabase 표와 같은 이름·열을 가진 표 묶음입니다. 체험 모드가 이 파일을 읽어 가상 학교를 띄웁니다(02-5).

## 핵심 코드: 하루의 풀이와 멘토링 (scripts/make_demo_school.py)

```python
MENTEE_GAIN, MENTOR_GAIN = 0.5, 0.1                 # 도움 받은 학생·가르친 학생의 단원 실력 증가 (연습용 '효과')
...
    for d in school_days():
        for s in students:
            if rng.random() >= s["p"]:
                continue                                        # 오늘은 안 들어옴
            unit = rng.choice(FOCUS[d.month]) if rng.random() < 0.8 else rng.choice(UNITS)   # 진도 단원 80%
            ...
            while True:
                nq = next_question(sess, pool, rng=rng)         # 실제 앱과 같은 엔진이 문제를 고름
                if nq is None:
                    break
                q, _ = nq
                p = 1 / (1 + math.exp(-(s["skill"][unit] - LEVEL_OFFSET[q["difficulty"]])))   # 맞힐 확률
                ok = rng.random() < p
                res = record_answer(sess, pool, q["answer"] if ok else ("9" if q["qtype"] == "multiple_choice" else "__오답__"))
                ...
                s["skill"][unit] += 0.02                        # 풀수록 조금씩 는다(연습 효과)
                if not e["correct"]:
                    wrong_q.append(e["qid"])
                if res["done"]:
                    break
            if s["cls"] in (1, 2) and len(wrong_q) >= 2 and rng.random() < 0.5:
                mentors = [m for m in by_cls[s["cls"]] if m["id"] in optin and m["id"] != s["id"] and m["skill"][unit] >= 0.5]
                if mentors:
                    m = max(mentors, key=lambda m: (m["skill"][unit], m["id"]))
                    mentoring.append({"mentor_id": m["id"], "mentee_id": s["id"], "unit_id": unit, ...})
                    s["skill"][unit] += MENTEE_GAIN                     # 생성기가 넣은 '효과' (연습용)
                    m["skill"][unit] += MENTOR_GAIN
```

**핵심 설명**

- **맞힐 확률은 실력과 난이도의 차이로 정합니다.** `1 / (1 + e^-(실력 - 난이도))` 는 실력이 난이도와 같으면 50%, 실력이 1 높으면 약 73%, 1 낮으면 약 27%가 되는 S자 곡선(로지스틱 함수)입니다. 난이도는 하 -1, 중 0, 상 +1입니다(`LEVEL_OFFSET`).
- **세 가지 '느는 힘'이 들어 있습니다.** 풀 때마다 +0.02(연습 효과, 모든 반), 도움 받으면 그 단원 +0.5(`MENTEE_GAIN`), 가르치면 +0.1(`MENTOR_GAIN`). 연습 효과는 3반에도 똑같이 있으므로, 5장에서 꺼진 반도 정답률이 오른 것(+8.8%p 등)이 이 때문입니다.
- **문제를 고르고 채점하는 것은 앱의 실제 엔진입니다.** 가상 기록이 실제 앱에서 생길 수 있는 모양(사다리, 재도전, 반복 오답)을 그대로 따릅니다.
- **시드 2026 고정**: 몇 번을 만들어도 같은 학교가 나옵니다(`--seed` 로 바꿀 수 있음). 그래서 책의 숫자(13,507줄, 385번, p = 0.032)를 누구나 똑같이 확인할 수 있습니다.

## 따라 하기 ③: 효과를 바꿔 보기

생성기의 효과를 바꾸면 통계가 어떻게 달라지는지 실험합니다. 체험 모드가 쓰는 `practice_data\demo_school\` 을 덮어쓰지 않도록 **`--out` 으로 다른 폴더**에 만듭니다.

먼저 결과를 출력할 `school_stats.py` 를 프로젝트 폴더에 만듭니다(05-4의 `try_stats.py` 와 비슷합니다).

```python
# school_stats.py : 가상 학교 db.json 하나를 읽어 (1)·(2) 효과를 출력 (python school_stats.py <db.json>)
import json, sys
from app import stats as S

db = json.load(open(sys.argv[1], encoding="utf-8"))
people = {r["email"]: r for r in db["allowed_users"]}
students = [{"id": p["id"], "class_id": f"{people[p['email']]['grade']}-{people[p['email']]['class_no']}"}
            for p in db["profiles"] if people[p["email"]]["role"] == "student"]
on = {c["class_id"] for c in db["class_settings"] if c["mentoring_on"]}
eff = S.mentoring_effect(db["answer_log"], db["mentoring_log"], students, on)
chg = S.class_change(db["answer_log"], students, on)
print(f"풀이 {len(db['answer_log'])}줄, 멘토링 {len(db['mentoring_log'])}번")
for name, e, a, b in (("(1) 도움 vs 비교", eff, "mentored", "comparison"), ("(2) 켜진 반 vs 꺼진 반", chg, "on", "off")):
    print(f"{name}: {e[a]['n']}건 {e[a]['gain'] * 100:+.1f}%p / {e[b]['n']}건 {e[b]['gain'] * 100:+.1f}%p"
          f"  차이 {e['diff'] * 100:+.1f}%p  p = {e['p']:.3f}  d = {e['d']:.2f}")
```

그다음 `scripts\make_demo_school.py` 를 VS Code로 열어 42번째 줄의 `0.5` 를 `0.0` 으로 바꾸고 저장한 뒤 실행합니다.

```python
MENTEE_GAIN, MENTOR_GAIN = 0.0, 0.1
```

```powershell
python scripts\make_demo_school.py --out practice_data\school_0.0
python school_stats.py practice_data\school_0.0\demo_school\db.json
```

같은 방법으로 `1.0` 도 만들어 봅니다. **실험이 끝나면 반드시 `0.5` 로 되돌려 저장합니다.**

### 결과

| 효과 (`MENTEE_GAIN`) | 풀이·멘토링 | ① 도움 vs 비교 | ② 켜진 반 vs 꺼진 반 |
|---|---|---|---|
| **0.0** (효과 없음) | 14,308줄 · 507번 | +0.4 vs -0.9, 차이 +1.3%p, **p = 0.745**, d = 0.05 | 차이 +0.6%p, **p = 0.830**, d = 0.05 |
| **0.5** (기본) | 13,507줄 · 385번 | +6.8 vs -1.1, 차이 +7.9%p, **p = 0.032**, d = 0.33 | 차이 +4.9%p, **p = 0.081**, d = 0.44 |
| **1.0** (큰 효과) | 12,940줄 · 326번 | +16.7 vs +1.9, 차이 +14.9%p, **p = 0.001**, d = 0.57 | 차이 +6.1%p, **p = 0.035**, d = 0.52 |

- 효과가 없으면 통계도 "차이 없음"에 가깝게 나오고, 효과가 클수록 차이·d가 커지고 p가 작아집니다. 통계가 생성기가 넣은 것을 제대로 따라갑니다.
- ②는 ①보다 늘 둔합니다. 05-5에서 본 이유(학생 수가 적고 효과가 묽어짐) 때문입니다. 효과를 두 배(1.0)로 넣어야 ②도 p < 0.05가 됩니다.
- **풀이·멘토링 수도 바뀝니다.** 효과가 없으면 도움을 받아도 실력이 안 늘어 계속 틀리므로 멘토링이 더 많이 생깁니다(507번). 같은 시드라도 효과를 바꾸면 그 뒤의 무작위 흐름이 달라져 학교 전체가 조금씩 달라집니다.
- 이 스크립트는 `db.json` 의 날짜를 옮기지 않고 읽으므로 ②가 9월과 **11월**을 비교합니다. 그래서 0.5의 ② 결과가 체험 화면(9월과 12월 비교, 05-5)과 다릅니다.

## 실험 ④: 효과를 찾아낼 확률

위 표의 0.5 줄(p = 0.032)은 **시드 2026으로 만든 학교 하나**의 결과입니다. 시드를 바꿔 학교를 여러 개 만들면 어떨까요? 이 책을 쓰면서 직접 돌려 본 결과입니다.

| 효과 | 만든 학교 | ① p < 0.05 | ② p < 0.05 |
|---|---|---|---|
| 0.5 (시드 1~10) | 10개 | **4개** | 3개 |
| 0.0 (시드 6~25) | 20개 | 1개 | 2개 |

- **효과를 분명히 넣었는데도 ①은 10번 중 4번만 찾아냈습니다.** 6번은 "효과가 있다고 말하기 어렵다"가 나왔습니다. 학생 75명, 3개월, 효과 +0.5 정도의 규모에서는 찾을 때보다 놓칠 때가 더 많다는 뜻입니다. 기본 가상 학교(시드 2026)가 p = 0.032로 효과를 찾아낸 것은 운이 좋은 쪽이었습니다.
- **효과가 없는데도 20번 중 1~2번은 "우연으로 보기 어렵다"가 나왔습니다.** p < 0.05 기준은 원래 "효과가 없을 때 20번에 1번쯤은 잘못 찾는다"는 뜻이므로 예상대로입니다. ②가 조금 더 잦은 것은 같은 반 학생들이 서로 독립이 아니기 때문일 수 있습니다(05-5).
- 학교 현장에 주는 의미: **한 학기 한 학년의 기록으로 "효과 없음"이 나와도 실망하거나 결론 내리지 말고**, 기록을 더 모으거나(여러 학기), 교대 설계(05-5)로 비교를 단단하게 만드는 것이 좋습니다.

> 이 표는 시드마다 학교를 만들고 지우기를 되풀이하는 반복문으로 만들었습니다. 한 학교에 몇 초씩 걸리므로, 직접 해 볼 때는 시드 몇 개만 골라 `--seed` 와 `--out` 을 바꿔 가며 실행해 보세요.

## 직접 해 보기

1. `--acc 0.5 0.3 0.1`(어려워하는 학생)로 `sim_session.py` 를 실행해, 재도전과 반복 오답이 어떻게 생기는지 봅니다.
2. 효과 0.5 그대로 `--seed 3 --out practice_data\school_s3` 로 학교를 만들고 `school_stats.py` 로 결과를 봅니다. (① p = 0.458 로 효과를 찾지 못한 학교입니다.)
3. 만든 학교를 체험 모드로 열어 보고 싶다면, `DEMO_DB` 환경변수로 파일을 지정합니다. 이 창에서만 적용됩니다.

   ```powershell
   $env:DEMO_DB = "practice_data\school_1.0\demo_school\db.json"
   powershell -ExecutionPolicy Bypass -File scripts\demo.ps1
   ```

   관리자 → 📊 통계에서 효과 1.0 학교의 그래프와 판단 문장을 확인합니다. ①은 위 표와 같게(+16.7 vs +1.9, p = 0.001) 나옵니다. 그런데 ②는 9월과 **12월**(진행 중인 달)을 비교하므로, 2026-12-10 에 켰을 때 p = 0.150 으로 위 표(9월과 11월, p = 0.035)와 결론이 달라졌습니다. 체험 모드는 켠 주에 따라 달 경계가 옮겨지므로(05 장 첫머리) ②의 숫자는 여러분이 켠 날에 따라 또 달라집니다. 예를 들어 2026-12-15 에 켜면 +17.8%p 대 +7.4%p, p = 0.010 으로 다시 "우연만으로 이 정도 차이가 날 가능성은 낮습니다"가 나옵니다. 어느 두 달을 비교하느냐만으로도 ②의 판단이 뒤집힐 수 있다는 것을 보여 주는 예입니다. 끝나면 `Remove-Item Env:DEMO_DB` 로 지웁니다.

## 1권에서 더 보기

- 1권 05-4 엔진으로 시뮬레이션: sim_session.py
- 1권 08-3 문항 묶음 Pool 과 얇은 단원 규칙, 08-4 학습 사다리와 오답 재도전
