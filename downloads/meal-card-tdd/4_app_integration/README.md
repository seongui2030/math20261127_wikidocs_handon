# 4단계 — 실습 압축파일(math-ai-tutor-2022) 앱의 세 화면에 점심 카드 붙이기

학생 `/me`, 교사 `/teacher`, 관리자 `/admin` 화면 제목 바로 아래에 카드를 붙입니다.
여기서도 순서는 같습니다: **테스트 복사 → 빨강 확인 → 코드 고치기 → 초록 → 전체 테스트**.

> 앱 폴더에 이미 `app/meal.py` 가 있다면(새 판 압축파일) 이 기능이 들어 있는 것입니다. 그때는 1~3단계 폴더로 연습하고, 이 단계는 읽기만 하세요.

## 1. 파일 복사 (PowerShell)

```powershell
$app = "D:\연수\math-ai-tutor-2022"          # 내 앱 폴더
$kit = "D:\실습\meal-card-tdd\4_app_integration"
Copy-Item "$kit\app\meal.py"               "$app\app\"
Copy-Item "$kit\tests\test_meal.py"        "$app\tests\"
Copy-Item "$kit\tests\test_meal_card.py"   "$app\tests\"
Set-Location $app
```

## 2. 빨강 확인

```powershell
python -m unittest tests.test_meal tests.test_meal_card
```

기대 출력(끝부분):

```
AttributeError: module 'app.dashboards' has no attribute 'MEAL'
Ran 19 tests in 0.008s
FAILED (errors=3)
```

`test_meal` 16개는 이미 통과하고(meal.py 를 복사했으니), 화면 테스트 3개만 실패합니다. 아직 화면에 붙이지 않았기 때문입니다.

## 3. `app/dashboards.py` 고치기 — 다섯 군데

**(1) 맨 위 import 에 한 줄 더하기**

```python
from app import belts as B
from app import meal as MEAL          # ← 추가
```

**(2) `def wrong_class(` 바로 위에 함수 하나 더하기**

```python
def with_meal(body: str) -> str:
    """오늘 점심 카드(app.meal)를 첫 제목(h1) 바로 아래에 넣는다. 급식이 없거나 설정이 없으면 그대로."""
    card = MEAL.today_card(today_kst())
    if not card:
        return body
    i = body.find("</h1>")
    return body[:i + 5] + card + body[i + 5:] if i >= 0 else card + body
```

**(3)~(5) 세 화면 함수에서 `body = (...)` 를 다 만든 다음, `flash = ...` 줄 바로 위에 `body = with_meal(body)` 한 줄씩**

| 화면 | 찾을 줄(끝부분) | 그 아래에 더할 줄 |
|---|---|---|
| 학생 `me()` | `mentor_card(rows, ready, opted, taught, learned))` | `        body = with_meal(body)` |
| 교사 `teacher()` | `class_mentor_card(cls, mine, rows, optins, taught, class_on, ready))` | `        body = with_meal(body)` |
| 관리자 `admin()` | `"".join(trs) + "</table></div></div>")` | `        body = with_meal(body)` |

**(덤) 카드 색 — `CSS = """` 안, `details.report{` 로 시작하는 줄 바로 위에 한 줄**

```
.meal{background:#fff8ed}.meal h2{margin:0 0 6px}.meal p{margin:4px 0}.meal summary{cursor:pointer;color:#6b7280;font-size:14px}.meal ul{margin:6px 0;padding-left:20px;font-size:14px}
```

## 4. 초록 + 회귀

```powershell
python -m unittest tests.test_meal tests.test_meal_card     # Ran 19 tests … OK
python -m unittest discover -s tests                         # Ran 443 tests … OK (원래 424 + 19)
```

## 5. 체험 모드에서 눈으로 보기

```powershell
$env:MEAL_SCHOOL = "교육청코드:학교코드"     # 예: X00:0000000 형식. 비우면 카드가 안 나옴
powershell -ExecutionPolicy Bypass -File scripts\demo.ps1
```

브라우저에서 학생 계정으로 들어가 `내 기록` 제목 아래 카드를 확인합니다. 주말·방학처럼 급식이 없는 날은 카드가 나오지 않는 것이 정상입니다.

## 6. 운영(Hugging Face Space)에 반영할 때 — 사람이 직접

자세한 설명은 「수학 비서 2권」 10-8 의 7단계에 있습니다. `deploy_hf.ps1` 은 커밋하지 않은 변경이 있으면 멈춥니다.

```powershell
Set-Location D:\연수\math-ai-tutor-2022
python -m unittest discover -s tests                 # Ran 443 tests … OK
git status --short                                   # M app/dashboards.py, ?? app/meal.py, ?? tests/test_meal.py, ?? tests/test_meal_card.py
git add app/meal.py app/dashboards.py tests/test_meal.py tests/test_meal_card.py
git commit -m "오늘 점심 카드: 내 기록·교사·관리자 (열량·알레르기)"
powershell -ExecutionPolicy Bypass -File scripts\deploy_hf.ps1      # Space 에만 올림 (GitHub 는 그대로)
```

1. Space → **Logs** 에서 `Uvicorn running on http://0.0.0.0:7860` 확인
2. Space → Settings → **Variables** → `MEAL_SCHOOL` = `교육청코드:학교코드` → Restart (학교 코드는 비밀이 아니라 Variable)
3. (선택) **Secrets** → `NEIS_KEY`
4. 학생 `/me` · 교사 `/teacher` · 관리자 `/admin` 제목 아래 카드 확인. 안 보이면 Logs 의 `[급식 실패]` 줄, 없으면 `MEAL_SCHOOL` 오타 확인
5. 되돌리기: 카드만 끄려면 `MEAL_SCHOOL` 을 지우고 Restart. 코드까지는 `git revert --no-edit HEAD` → `deploy_hf.ps1`
6. (원할 때) GitHub 에도: `git push origin main`
