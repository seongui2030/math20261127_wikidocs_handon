이 쪽은 **고등학생도 혼자 따라 할 수 있게** 만든 실습입니다. 컴퓨터공학·인공지능 쪽으로 진로를 생각하는 학생이 실제 개발자가 일하는 순서를 손으로 겪어 보는 것이 목표입니다. 선생님은 이 쪽을 그대로 2~3차시 수업 교재로 쓸 수 있습니다(맨 아래 '선생님께').

만들 것은 **학교 급식에서 오늘 점심 메뉴·열량·알레르기를 받아 카드로 보여 주는 프로그램**입니다. 이 앱의 학생·교사·관리자 화면에 실제로 들어간 기능과 같은 코드입니다. 그 기능을 만든 실제 대화와 과정은 1권 15-7 에 장면별로 기록되어 있습니다.

![완성된 카드(예시 응답)](../assets/10-8-card-closed.png)

## 이 장에서 배울 것

- **TDD**: 테스트를 먼저 쓰고(🔴 빨강), 코드를 써서 통과시키고(🟢 초록), 다듬는(🔵) 순환
- **BDD**: 테스트를 "Given 이런 상황에서 – When 이렇게 하면 – Then 이렇게 된다" 문장으로 읽기
- 테스트 출력(`FAILED`, `ERROR`, `OK`)과 오류 메시지(Traceback) 읽는 법
- 인터넷 없이 테스트하는 법(가짜 응답, mock), 하루 한 번만 부르기(캐시)
- AI 코딩 도우미에게 **계획 → 승인 → 테스트 먼저** 순서로 일을 시키는 법
- (선생님) 고친 앱을 운영 Space 에 배포하고, 문제가 생기면 되돌리는 법

## 준비물

| 준비물 | 확인 방법 |
|---|---|
| Python 3.10 이상 | PowerShell 에서 `python --version` |
| VS Code | 이 책 01-2 |
| `meal-card-tdd.zip` | 이 책 저장소의 `downloads` 폴더 (아래 0단계) |
| (4단계만) 실습 압축파일 `math-ai-tutor-2022` | 이 책 01-2 |
| (5단계 선택) AI 코딩 도우미 | VS Code 의 Claude Code 등 |

추가로 설치할 패키지는 **없습니다.** 파이썬에 기본으로 들어 있는 것만 씁니다.


## 먼저 개념 세 가지

### ① 테스트 = 채점 기준표

수학 서술형 문제를 채점한다고 생각해 봅시다. 답안을 보기 전에 **채점 기준표**를 먼저 만듭니다. "`떡국m (1.5.6)` 을 넣으면 이름은 `떡국`, 알레르기는 `[1, 5, 6]` 이 나와야 한다." 이런 기준이 하나하나 **테스트**입니다. 파이썬에서는 이렇게 씁니다.

```python
self.assertEqual(M.parse_dish("떡국m (1.5.6.13.16)"), {"name": "떡국", "allergens": [1, 5, 6, 13, 16]})
```

`assertEqual(A, B)` 는 "A 와 B 가 **같아야 한다**" 는 뜻입니다. 다르면 테스트가 실패합니다.

### ② 빨강 → 초록 → 다듬기

| 순서 | 색 | 뜻 |
|---|---|---|
| 1 | 🔴 빨강 | 기준표(테스트)만 있고 답안(코드)이 없음 → **실패가 정상** |
| 2 | 🟢 초록 | 답안을 써서 기준표를 모두 통과 |
| 3 | 🔵 다듬기 | 답안을 더 읽기 좋게 고침 → 다시 초록인지 확인 |

**왜 일부러 실패를 먼저 보나요?** 코드가 없는데도 통과하는 테스트는 아무것도 채점하지 않는 기준표입니다. 실패를 한 번 봐야 "이 테스트가 진짜로 이 기능을 채점한다" 고 믿을 수 있습니다.

### ③ 바이브 코딩 = 말로 시키고, 사람이 판단하기

AI 코딩 도우미에게 말로 요구하면 도우미가 코드를 쓰고 실행합니다. 그래도 **무엇을 만들지 정하고, 결과가 맞는지 판단하는 것은 사람**입니다. 이 실습에서는 그 판단을 **테스트**로 합니다. 도우미가 "다 됐어요" 라고 해도, 우리는 `OK` 를 눈으로 보고서야 믿습니다.

```
 (1) 요구사항을 말한다 → (2) 도우미가 계획·질문 → (3) 사람이 결정·승인
 → (4) 테스트 먼저 → (5) [빨강] 실패 확인 → (6) 코드 → (7) [초록] 통과
 → (8) 전체 테스트(회귀)
 → (9) 다듬기·기록 → (10) 사람이 확인하고 반영
```

> 흔한 오해: "테스트 → 통과 → 코드 수정" 이 아닙니다. **테스트 → 실패 확인 → 코드 → 통과** 입니다.


## 0단계. 압축 풀기

1. 이 책의 GitHub 저장소 `〈아이디〉/math20261127_wikidocs_handon` 에서 `downloads/meal-card-tdd.zip` 을 내려받습니다. 파일을 누르고 오른쪽 위 **Download raw file** 단추를 누르면 됩니다.
2. PowerShell 을 열고 아래를 실행합니다. 탐색기의 '압축 풀기' 대신 이 명령을 쓰면 폴더가 두 번 겹치지 않고 한글 이름도 깨지지 않습니다.

```powershell
Expand-Archive -Path "$HOME\Downloads\meal-card-tdd.zip" -DestinationPath D:\실습
Set-Location D:\실습\meal-card-tdd
$env:PYTHONIOENCODING = "utf-8"          # 출력의 한글이 깨지지 않게
code .                                   # VS Code 로 열기
```

폴더 구조는 이렇습니다.

```
meal-card-tdd/
├─ README.md            빠른 시작
├─ AGENTS.md            AI 도우미가 지킬 작업 규칙 (5단계에서 씀)
├─ PROMPTS.md           실제로 도우미에게 보낸 말 + 따라 쓸 틀
├─ 1_red/               [빨강] 테스트만 있고 코드는 빈 껍데기
├─ 2_green/             [초록] 완성 코드 + preview.py + samples/lunch_sample.json
├─ 3_practice/          연습: 새 요구 2개의 테스트가 먼저 있음
├─ 3_practice_solution/ 연습 풀이 예
├─ 4_app_integration/   실제 앱 화면에 붙이기
└─ 5_schedule_task/     수행평가 과제: 나이스 학사일정 분류 (10-9)
```

## 1단계. 🔴 빨강 보기

```powershell
Set-Location D:\실습\meal-card-tdd\1_red
python -m unittest
```

실제 출력(앞부분과 끝부분)입니다. 파이썬 3.11 이상에서는 `Traceback` 의 코드 줄 아래에 틀린 곳을 가리키는 `^^^^` 줄이 더 붙습니다.

```
EEEEEEEEEEEEEEEE
======================================================================
ERROR: test_failure_retried_after_wait (test_meal.TestCache.test_failure_retried_after_wait)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\실습\meal-card-tdd\1_red\test_meal.py", line 99, in test_failure_retried_after_wait
    self.assertIsNone(self.get(self.fetch_fail))
  File "D:\실습\meal-card-tdd\1_red\test_meal.py", line 84, in get
    return self.cache.get(("X00", "0000000"), day, "", fetch, now=self.t)
  File "D:\실습\meal-card-tdd\1_red\meal.py", line 36, in get
    raise NotImplementedError("2단계에서 채워요: 하루에 한 번만 받아 기억하기")
NotImplementedError: 2단계에서 채워요: 하루에 한 번만 받아 기억하기
…
----------------------------------------------------------------------
Ran 16 tests in 0.004s

FAILED (errors=16)
```

### 출력 읽는 법

| 보이는 것 | 뜻 |
|---|---|
| `EEEE…` 첫 줄 | 테스트 하나에 글자 하나. `.` 통과, `F` 실패(값이 다름), `E` 오류(실행 중 멈춤) |
| `ERROR: test_이름 (파일.클래스.함수)` | 어느 테스트인지 |
| `Traceback` | 오류가 난 길. **맨 아래 줄부터** 읽습니다 |
| 맨 아래 `NotImplementedError: …` | 진짜 까닭. 아직 만들지 않은 함수를 불렀음 |
| `Ran 16 tests` / `FAILED (errors=16)` | 16개 실행, 16개 오류 |

`1_red/meal.py` 를 열어 보면 함수 **이름과 받는 값**만 있고, 속은 모두 `raise NotImplementedError(…)` 입니다. 이렇게 이름만 먼저 정해 두는 것도 설계의 일부입니다.

> ✅ **확인**: `FAILED (errors=16)` 이 나왔다면 성공입니다. 지금은 실패가 정답입니다.

## 2단계. 🟢 초록 보기

```powershell
Set-Location ..\2_green
python -m unittest -v
```

`-v` 를 붙이면 테스트 이름이 하나씩 나옵니다.

```
test_failure_retried_after_wait (test_meal.TestCache.test_failure_retried_after_wait) ... [급식 실패] OSError timeout
ok
test_no_meal_day_cached (test_meal.TestCache.test_no_meal_day_cached) ... ok
test_one_call_per_day (test_meal.TestCache.test_one_call_per_day) ... ok
test_card_escapes_html (test_meal.TestCard.test_card_escapes_html) ... ok
test_card_html (test_meal.TestCard.test_card_html) ... ok
…
test_parse_meal (test_meal.TestParse.test_parse_meal) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.003s

OK
```

`[급식 실패] OSError timeout` 같은 줄은 **일부러 실패를 흉내 내는 테스트**가 찍은 로그입니다. 끝에 `ok` 가 붙어 있으면 괜찮습니다.

### 2-1. 테스트를 BDD 문장으로 읽기

| 테스트 | Given (상황) | When (행동) | Then (결과) |
|---|---|---|---|
| `test_dish_markers_and_allergy_numbers` | 메뉴가 `떡국m (1.5.6.13.16)` 처럼 올 때 | 메뉴 하나를 정리하면 | 이름 `떡국`, 알레르기 `[1,5,6,13,16]` |
| `test_no_meal_day_is_none` | 일요일이라 급식이 없을 때 | 응답을 정리하면 | `None`(카드 없음) |
| `test_api_error_raises` | 인증키가 틀렸을 때 | 응답을 정리하면 | 오류로 알림 |
| `test_one_call_per_day` | 같은 날 다섯 번 열면 | 캐시를 거치면 | 실제 호출은 1번 |
| `test_failure_retried_after_wait` | 인터넷이 끊겼을 때 | 바로 다시 열면 | 다시 부르지 않고, 10분 뒤에 재시도 |
| `test_card_escapes_html` | 메뉴 이름에 `<script>` 가 들어오면 | 카드를 만들면 | 글자로만 보이고 실행되지 않음 |
| `test_today_card_off_without_setting` | 학교 코드 설정이 없으면 | 카드를 만들면 | 인터넷에 접속하지 않고 빈 카드 |

### 2-2. 코드 한 군데 읽기: 메뉴 하나 정리

`2_green/meal.py` 의 `parse_dish` 입니다.

```python
def parse_dish(raw: str) -> dict:
    """'떡국m (1.5.6.13.16)' -> {'name': '떡국', 'allergens': [1, 5, 6, 13, 16]}"""
    s = html.unescape(raw or "").strip()
    nums = ""
    m = _PAREN_NUMS.search(s)
    if m and (m.group(1).strip() == "" or re.fullmatch(r"[\d.\s]+", m.group(1))):
        nums, s = m.group(1), s[:m.start()].strip()
    else:
        m = _BARE_NUMS.search(s)
        if m:
            nums, s = m.group(1), s[:m.start()].strip()
    for _ in range(2):                                   # 'm*' 처럼 두 개 붙은 경우까지
        s = _MARK.sub("", s).strip()
    allergens = []
    for n in re.findall(r"\d+", nums):
        k = int(n)
        if k in ALLERGENS and k not in allergens:
            allergens.append(k)
    return {"name": s, "allergens": allergens}
```

한 줄씩 무슨 일을 하는지 봅니다.

1. `html.unescape` — 응답 속 `&amp;` 같은 HTML 글자를 `&` 로 되돌립니다.
2. `_PAREN_NUMS` — **끝에 붙은, 숫자와 점만 든 괄호**를 찾습니다. `(1.5.6.13.16)` 은 걸리고, 메뉴 이름의 일부인 `(완)` 은 안 걸립니다.
3. 괄호가 없으면 `_BARE_NUMS` 로 옛 형식 `돈까스*5.6.10.` 을 찾습니다.
4. `_MARK` — 학교가 이름 끝에 붙인 표시 `m`, `s`, `*` 를 지웁니다.
5. 숫자를 하나씩 꺼내 1~19(식약처 고시 알레르기 번호)만 남깁니다.

**정규식(regex)** 은 "글자의 모양" 을 찾는 작은 언어입니다. `\d` 는 숫자, `\s` 는 공백, `$` 는 "글 끝", `[가-힣]` 은 한글 한 글자입니다.

### 2-3. 일부러 망가뜨려 보기 (꼭 해 보세요)

테스트가 정말 채점을 하는지 직접 확인하는 놀이입니다.

1. `2_green/meal.py` 에서 `16: "쇠고기"` 를 `16: "소고기"` 로 바꾸고 저장합니다.
2. `python -m unittest` 를 실행합니다.

```
FAIL: test_card_html (test_meal.TestCard.test_card_html)
AssertionError: '떡국 — 난류·대두·밀·아황산류·쇠고기' not found in '<div class="card meal">…떡국 — 난류·대두·밀·아황산류·소고기…'
FAIL: test_allergen_names (test_meal.TestParse.test_allergen_names)
AssertionError: '난류·대두·밀·아황산류·소고기' != '난류·대두·밀·아황산류·쇠고기'
Ran 16 tests in 0.004s
FAILED (failures=2)
```

이번에는 `E` 가 아니라 `F` 입니다. 실행은 됐지만 **값이 기준과 달라서** 실패한 것입니다. 무엇이 달랐는지 `!=` 양쪽을 비교해 보여 줍니다. 글자 하나를 바꿨는데 **두 테스트**가 잡아냈습니다. 알레르기 이름을 직접 보는 테스트와, 카드 전체를 보는 테스트입니다. 테스트가 여러 겹이면 실수가 빠져나가기 어렵습니다. 확인했으면 **원래대로 되돌리고** 다시 `OK` 를 봅니다.

> ✅ **확인**: `Ran 16 tests … OK`. 망가뜨렸다가 되돌린 뒤에도 `OK`.

## 3단계. 카드 눈으로 보기

```powershell
python preview.py --offline
```

```
만들었어요: D:\실습\meal-card-tdd\2_green\preview.html
```

브라우저가 열리고 카드가 보입니다. `--offline` 은 인터넷 대신 `samples/lunch_sample.json`(나이스 API 의 실제 응답 모양을 그대로 본뜬 예시)을 씁니다. '알레르기 정보' 를 눌러 펼쳐 보세요.

![알레르기 정보를 펼친 카드](../assets/10-8-card-open.png)

### 우리 학교 오늘 점심 보기

1. 나이스 교육정보 개방포털(open.neis.go.kr) → 데이터셋 **학교기본정보** → 학교 이름으로 검색합니다.
2. **시도교육청코드**(영문 1자 + 숫자 2자)와 **행정표준코드**(숫자 7자)를 적습니다.
3. 두 값을 `:` 로 이어서 실행합니다.

```powershell
python preview.py --school 교육청코드:학교코드
python preview.py --school 교육청코드:학교코드 --date 2026-12-01     # 다른 날
```

주말·방학처럼 급식이 없는 날이면 이렇게 나옵니다. 오류가 아니라 정상입니다.

```
카드가 비었어요: 급식이 없는 날이거나, 학교 코드가 틀렸거나, 인터넷 연결 문제예요. ([급식 실패] 줄을 보세요)
```

인증키가 없어도 하루 한 끼는 받을 수 있습니다. 개방포털에서 무료로 받은 키가 있다면 `$env:NEIS_KEY = "키"` 로 줍니다. **키는 코드·책·대화창·스크린샷에 넣지 않습니다.**

## 4단계. 새 요구를 TDD 로 더하기 (연습)

이제 여러분이 개발자입니다. 새 요구가 두 개 들어왔습니다.

| 과제 | 요구 | BDD 문장 |
|---|---|---|
| 1 | 저녁(석식)도 보고 싶어요 | Given 점심·저녁이 모두 있는 날 / When `meal_code="3"` 으로 고르면 / Then 저녁 메뉴와 '🌙 오늘 저녁' 제목 |
| 2 | 내 알레르기가 든 메뉴를 알려 주세요 | Given 우유(2) 알레르기가 있는 학생 / When `mine={2}` 로 카드를 만들면 / Then 우유가 든 메뉴 앞에 ⚠️ 와 안내 줄 |

테스트는 **이미 써 두었습니다**(`3_practice/test_practice.py`). 먼저 빨강을 봅니다.

```powershell
Set-Location ..\3_practice
python -m unittest
```

```
ERROR: test_dinner_card_title (test_practice.Task1Dinner.test_dinner_card_title)
TypeError: today_card() got an unexpected keyword argument 'meal_code'
ERROR: test_lunch_and_dinner_cached_separately (test_practice.Task1Dinner.test_lunch_and_dinner_cached_separately)
TypeError: MealCache.get() got an unexpected keyword argument 'meal_code'
ERROR: test_parse_picks_dinner_row (test_practice.Task1Dinner.test_parse_picks_dinner_row)
TypeError: parse_meal() got an unexpected keyword argument 'meal_code'
ERROR: test_url_asks_for_dinner (test_practice.Task1Dinner.test_url_asks_for_dinner)
TypeError: api_url() got an unexpected keyword argument 'meal_code'
ERROR: test_today_card_passes_mine (test_practice.Task2MyAllergy.test_today_card_passes_mine)
TypeError: today_card() got an unexpected keyword argument 'mine'
ERROR: test_warning_mark (test_practice.Task2MyAllergy.test_warning_mark)
TypeError: card_html() got an unexpected keyword argument 'mine'
Ran 23 tests in 0.006s
FAILED (errors=6)
```

- 23개 = 원래 기능 16개 + 새 과제 7개. 원래 16개는 **계속 통과해야** 합니다(회귀).
- 새 7개 중 6개만 실패합니다. `test_no_warning_without_mine`("내 알레르기를 안 주면 ⚠️ 가 없다")은 지금 코드로도 이미 맞기 때문입니다. 이런 테스트는 **나중에 고치다 망가뜨리지 않게 지키는 울타리**입니다.
- 오류 메시지가 할 일을 알려 줍니다. `api_url() got an unexpected keyword argument 'meal_code'` → `api_url` 이 `meal_code` 를 받게 하라는 뜻입니다.

### 힌트 (막히면 하나씩 보세요)

1. `api_url(school, day, key="", meal_code=LUNCH)` 처럼 **기본값이 있는 매개변수**를 더하면, 예전처럼 부르는 곳은 그대로 점심을 받습니다.
2. `parse_meal(data, meal_code=LUNCH)` 에서 `row` 를 고를 때 `LUNCH` 대신 `meal_code` 와 비교합니다.
3. 캐시 열쇠를 `(school, 날짜)` 에서 `(school, 날짜, meal_code)` 로 바꾸면 점심과 저녁을 따로 기억합니다.
4. `card_html(meal, day, mine=(), title="\U0001F371 오늘 점심")` 에서 `set(d["allergens"]) & set(mine)` 이 비어 있지 않으면 ⚠️ 를 붙입니다.

다 고쳤으면 `python -m unittest` → `Ran 23 tests … OK`. 풀이 예는 `3_practice_solution/meal.py` 에 있습니다. **먼저 혼자 해 보고** 비교하세요. 풀이가 하나뿐인 것은 아닙니다. 테스트를 통과하면 모두 정답입니다.

![과제 2를 풀면: 우유 알레르기 경고](../assets/10-8-card-warn.png)

## 5단계. AI 코딩 도우미와 같은 과제 해 보기

4단계를 이번에는 도우미에게 시켜 봅니다. 목표는 코드를 얻는 것이 아니라 **일을 시키는 순서**를 익히는 것입니다. `3_practice` 를 새로 복사해서 시작합니다.

```powershell
Set-Location D:\실습\meal-card-tdd
Copy-Item -Recurse 3_practice 5_with_ai
code 5_with_ai
```

VS Code 에서 도우미 창을 열고, 아래 순서대로 **한 번에 하나씩** 보냅니다. `AGENTS.md` 를 `5_with_ai` 폴더에도 복사해 두면, 도우미가 대화를 시작할 때 이 규칙을 읽습니다.

**① 요구 + 계획 요청**

```
점심 말고 저녁도 보고 싶어. 기본은 지금처럼 점심이고, meal_code="3" 이면 저녁이야.
먼저 meal.py 와 test_practice.py 를 읽고 계획만 설명해 줘. 승인하면 시작해.
계획에는 바꿀 함수, 실패할 때 처리, 통과시킬 테스트, 내가 정해야 할 것을 넣어 줘.
```

**② 계획을 읽고 판단하기** — 이것이 사람의 일입니다.

- 바꿀 함수가 `api_url`, `parse_meal`, `MealCache.get`, `card_html`, `today_card` 인가?
- **기본값을 점심으로 두어** 예전 테스트 16개가 그대로 통과하게 하는가?
- 계획에 없는 엉뚱한 파일을 고치려 하지 않는가?

**③ 승인 + 테스트 먼저**

```
좋아. 테스트는 이미 test_practice.py 에 있으니, 먼저 실행해서 실패 출력을 그대로 보여 줘.
그다음 구현하고, 전체 테스트 결과(Ran … / OK)를 그대로 보여 줘.
```

**④ 확인**

- 도우미가 보여 준 `Ran 23 tests … OK` 를 믿기 전에, **내 PowerShell 에서 직접** `python -m unittest` 를 실행합니다.
- 바뀐 곳을 VS Code 의 소스 제어(또는 비교) 화면으로 한 줄씩 봅니다. 이해 안 되는 줄은 "이 줄이 왜 필요한지 설명해 줘" 라고 묻습니다.

**⑤ 과제 2 도 같은 순서로.** 끝나면 이렇게 부탁해 봅니다.

```
오늘 한 일을 정리해 줘: 바꾼 파일(U/M), 통과한 테스트 수, 내가 확인할 것.
```

### 이렇게 말하면 좋아요 / 조심할 것

| 좋은 말 | 왜 |
|---|---|
| "계획만 먼저 설명해 줘" | 오해한 채로 코드가 생기는 것을 막음 |
| "실패 출력을 먼저 보여 줘" | 테스트가 진짜 채점을 하는지 확인 |
| "실행한 출력 그대로" | 그럴듯하게 지어낸 결과를 막음 |
| "모르면 추측하지 말고 물어봐" | 잘못된 가정으로 멀리 가지 않음 |
| "한 번에 하나씩" | 확인할 것이 한꺼번에 늘어나는 것을 막음 |

- 인증키, 친구 이름·번호 같은 **개인정보는 대화창에 넣지 않습니다.**
- 도우미가 명령을 실행해도 되는지 물으면 **읽고** 누릅니다. 지우기(`Remove-Item`)·덮어쓰기는 특히 무엇을 지우는지 봅니다.

## 6단계. (선택) 진짜 앱에 붙이기

> **압축파일 판을 먼저 확인합니다.** 2026-12-14 판(테스트 473개)과 그 뒤의 판(12-15 판 491개)에는 압축파일에 점심 카드가 **이미 들어 있습니다**(`app/meal.py`, `tests/test_meal.py`). 이 판에서는 아래 `Copy-Item` 을 하지 마세요. 키트의 `meal.py` 가 압축파일의 더 새 `meal.py` 를 덮어씁니다. 체험 모드로 카드를 확인하는 마지막 명령만 실행하고, 7단계는 ③ 커밋 없이 ④ 배포와 7-2 만 합니다. 아래 순서는 점심 카드가 없는 예전 판(테스트 424개)을 위한 것입니다.

실습 압축파일 `math-ai-tutor-2022`(이 책 01장)가 예전 판이라면, 학생·교사·관리자 화면에 카드를 실제로 붙일 수 있습니다. 자세한 순서는 `4_app_integration/README.md` 에 있고, 흐름은 같습니다.

```powershell
$app = "D:\연수\math-ai-tutor-2022"
$kit = "D:\실습\meal-card-tdd\4_app_integration"
Copy-Item "$kit\app\meal.py" "$app\app\"
Copy-Item "$kit\tests\test_meal.py", "$kit\tests\test_meal_card.py" "$app\tests\"
Set-Location $app
python -m unittest tests.test_meal tests.test_meal_card      # [빨강] FAILED (errors=3)
```

```
AttributeError: module 'app.dashboards' has no attribute 'MEAL'
Ran 19 tests in 0.008s
FAILED (errors=3)
```

`app/dashboards.py` 를 README 의 다섯 군데대로 고친 뒤 다시 실행합니다.

```
python -m unittest tests.test_meal tests.test_meal_card      # [초록] Ran 19 tests … OK
python -m unittest discover -s tests                         # [초록] Ran 443 tests … OK (원래 424 + 19)
```

체험 모드에서 학교 코드를 주고 띄우면 '내 기록' 제목 아래에 카드가 나옵니다.

```powershell
$env:MEAL_SCHOOL = "교육청코드:학교코드"
powershell -ExecutionPolicy Bypass -File scripts\demo.ps1
```

![체험 모드 학생 화면의 점심 카드 (예시 응답)](../assets/10-8-demo-me.png)

## 7단계. (선생님) 우리 학교 운영 앱에 배포하기

6단계까지 마친 앱을 08-6 에서 만든 Hugging Face Space 에 올리는 순서입니다. **학생이 쓰는 운영 앱이 바뀌는 일이라 선생님이 직접** 합니다. AI 도우미에게는 "명령만 준비해 줘. 실행은 내가 할게." 라고 말해 둡니다(10-5 의 5절).

먼저 알아 둘 것: `scripts\deploy_hf.ps1` 은 **커밋하지 않은 변경이 있으면 멈추고**, `main` 이 아닌 가지에서도 멈춥니다. 그리고 Space 에만 올리고 GitHub(`origin`)는 건드리지 않습니다.

### 7-1. 테스트 → 커밋 → 배포 (PowerShell)

```powershell
Set-Location D:\연수\math-ai-tutor-2022

# (1) 마지막 확인: 전체 테스트 (끝에 "Ran 443 tests … OK" 가 나와야 함)
python -m unittest discover -s tests

# (2) 바뀐 파일 확인 (아래 4개만 나와야 함)
git status --short
#  M app/dashboards.py
# ?? app/meal.py
# ?? tests/test_meal.py
# ?? tests/test_meal_card.py

# (3) 커밋
git add app/meal.py app/dashboards.py tests/test_meal.py tests/test_meal_card.py
git commit -m "오늘 점심 카드: 내 기록·교사·관리자 (열량·알레르기)"

# (4) Hugging Face Space 에 배포 (GitHub 에는 올라가지 않음)
powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1
```

④가 끝나면 `Done. Watch the build in the Space > Logs tab.` 이 나옵니다. `There are uncommitted changes` 가 나오면 ③이 빠진 것이니, 그 아래 나온 파일을 확인하고 다시 커밋합니다.

- `git add .` 대신 **파일 이름을 하나씩** 적습니다. 실습하다 생긴 `preview.html` 같은 파일이나 비밀 값 파일이 함께 올라가는 것을 막기 위해서입니다.
- 테스트 수(443)는 예전 판의 424 에 이 실습의 19개를 더한 수입니다. 점심 카드가 이미 들어 있는 새 판(473개)이라면 ②에서 바뀐 파일이 없고 ③은 건너뜁니다. 어느 판이든 **`OK` 인지**를 먼저 봅니다.

### 7-2. Space 설정 (브라우저)

1. Space → **Logs** 에서 빌드가 끝나고 `Uvicorn running on http://0.0.0.0:7860` 이 나올 때까지 기다립니다.
2. Space → **Settings** → **Variables and secrets** → **New variable**
   - Name: `MEAL_SCHOOL`
   - Value: `교육청코드:학교코드` (3단계에서 찾은 값, 형식 예: `X00:0000000`)
   - 학교 코드는 비밀이 아니라서 Secret 이 아닌 **Variable** 로 넣습니다.
3. 저장하면 Space 가 다시 시작됩니다. 안 되면 **Restart this Space** 를 누릅니다.
4. (선택) 나이스 인증키를 받았다면 **New secret** → `NEIS_KEY`. 인증키는 비밀이라 **Secret** 입니다.

학교 와이파이 제한(09-5)의 `ALLOWED_NETWORKS` 를 함께 정할 때라면, 같은 화면에서 넣고 Restart 한 번으로 둘 다 반영합니다.

### 7-3. 반영 확인

| 계정 | 주소 | 확인할 것 |
|---|---|---|
| 학생 | `/me` | '내 기록' 제목 바로 아래 🍱 오늘 점심 카드, 열량, '알레르기 정보' 펼침 |
| 교사 | `/teacher` | 학급 현황 제목 아래 같은 카드 |
| 관리자 | `/admin` | 관리자 제목 아래 같은 카드 |

- 3단계 `preview.py --school …` 로 본 오늘 메뉴와 같은지 봅니다.
- 카드가 안 보이면 Space → Logs 에서 `[급식 실패]` 줄을 찾습니다. 그 줄이 없으면 `MEAL_SCHOOL` 값의 오타(가운데 `:` 포함)를 의심합니다.
- 주말·방학처럼 급식이 없는 날은 카드가 없는 것이 정상입니다.

### 7-4. 문제가 생기면 되돌리기

- **카드만 끄기**(가장 빠름): Space Variables 에서 `MEAL_SCHOOL` 을 지우고 Restart. 코드는 그대로 두고 카드만 사라집니다. 설정이 없으면 인터넷에 접속조차 하지 않는다는 것은 2단계 표의 `test_today_card_off_without_setting` 이 지켜 줍니다.
- **코드까지 되돌리기**:

```powershell
git revert --no-edit HEAD
powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1
```

`git revert` 는 지난 커밋을 지우지 않고, **반대로 되돌리는 새 커밋**을 만듭니다. 기록이 남아 나중에 다시 살리기도 쉽습니다.

### 7-5. (원할 때) GitHub 에도 올리기

배포 스크립트는 Space 에만 올립니다. 01-4 에서 만든 내 GitHub 저장소도 맞추고 싶을 때 직접 실행합니다.

```powershell
git push origin main
```

> 💡 배포는 **스위치(설정)와 코드를 나눠** 두면 안전합니다. 코드는 먼저 올려 두고, 설정 한 줄로 켜고 끕니다. 문제가 생기면 설정만 지워 바로 끌 수 있습니다.

## 자주 막히는 곳

| 증상 | 까닭 | 해결 |
|---|---|---|
| `python` 을 찾을 수 없음 | 설치할 때 PATH 를 안 켬 | 01-2 다시 보기, 또는 `py -m unittest` |
| 한글이 `?` 나 깨진 글자 | 터미널 인코딩 | `$env:PYTHONIOENCODING = "utf-8"` |
| `ModuleNotFoundError: No module named 'meal'` | 다른 폴더에서 실행 | `Set-Location` 으로 그 단계 폴더에 들어가서 실행 |
| `Ran 0 tests` | 폴더가 틀렸거나 파일 이름이 `test_` 로 시작하지 않음 | `ls` 로 `test_meal.py` 가 있는지 |
| preview 에서 "카드가 비었어요" | 주말·방학, 학교 코드 오타, 인터넷 | `--offline` 은 되는지, `--date` 로 평일 날짜 |
| 2단계에서 `FAIL` | 2-3 의 망가뜨리기를 되돌리지 않음 | `16: "쇠고기"` 로 되돌리기 |


## 선생님께: 수업으로 쓰기

### 차시 계획 (50분 × 3)

| 차시 | 활동 | 이 쪽 | 결과물 |
|---|---|---|---|
| 1 | 개념(채점 기준표 비유), 0~2단계, 망가뜨리기 놀이 | 개념 · 0~2 | 빨강·초록 화면 캡처 |
| 2 | 3단계 우리 학교 카드, 4단계 과제 1 | 3 · 4 | 과제 1 `OK` |
| 3 | 과제 2 를 AI 도우미와(5단계), 발표: "도우미의 계획에서 내가 고친 것" | 5 | 대화 기록 + `Ran 23 tests … OK` |
| (교사 준비) | 수업 전 학교 앱에 카드 배포, 학생들이 화면으로 결과 보기 | 7 | 운영 앱의 점심 카드 |

### 평가 기준 예

| 항목 | 상 | 중 | 하 |
|---|---|---|---|
| TDD 순서 | 실패를 먼저 확인하고, 까닭을 설명함 | 순서는 지켰으나 실패 까닭 설명이 부족 | 코드부터 씀 |
| 테스트 읽기 | Traceback 맨 아래 줄로 원인을 찾음 | 도움을 받아 찾음 | 찾지 못함 |
| 회귀 | 원래 16개가 계속 통과하는지 스스로 확인 | 안내를 받고 확인 | 확인하지 않음 |
| 도우미와 협업 | 계획을 검토해 고칠 점을 말하고, 결과를 직접 실행해 확인 | 결과를 직접 실행해 확인 | 도우미의 말만 믿음 |
| 안전 | 키·개인정보를 넣지 않음, 권한 창을 읽음 | — | 키를 붙여 넣음 |

### 진로와 연결

이 실습에서 쓴 말은 대학 소프트웨어공학 수업과 회사 개발 현장에서 그대로 씁니다.

| 이 쪽에서 | 현장에서 부르는 이름 |
|---|---|
| 채점 기준표 | 단위 테스트(unit test) |
| 예전 기능이 안 깨졌나 | 회귀 테스트(regression test) |
| 가짜 응답·대역 | 목(mock), 스텁(stub) |
| `fetch`·`now` 를 바깥에서 넣기 | 의존성 주입(dependency injection) |
| 하루 한 번 기억 | 캐시(cache) |
| 실패해도 화면은 열리게 | 우아한 실패(graceful degradation) |
| `<script>` 를 글자로 | XSS 방어, 출력 이스케이프 |
| 바꾼 뒤 다시 초록 | 리팩터링(refactoring) |
| 올릴 때마다 테스트 자동 실행 | 지속적 통합(CI) |

AI 도우미가 코드를 빠르게 써 주는 시대에 사람에게 남는 일은 **무엇을 만들지 정하고(요구사항), 맞는지 판단하는(테스트) 것**입니다. 이 실습은 그 두 가지를 연습합니다.

## 1권에서 더 보기

- 1권 15-7 바이브 코딩 실제 기록: 오늘 점심 카드를 TDD 로 — 이 기능을 만든 실제 대화와 장면
- 1권 11-3 unittest 로 자체 테스트 — 이 앱 전체의 테스트
- 이 책 10-5 AI 코딩 도우미와 일할 때 알아 둘 것
