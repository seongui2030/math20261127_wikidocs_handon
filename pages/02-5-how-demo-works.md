체험 모드의 화면은 운영 앱과 **똑같은 코드**로 그려집니다. 그런데 Supabase 도, 구글 로그인도 없이 어떻게 돌아갈까요? 이 쪽에서는 그 원리를 봅니다. 코드를 고치지 않을 연수생은 "핵심 설명"만 읽어도 됩니다.

## 이 장에서 배울 것

- 앱이 DB 와 이야기하는 단 하나의 통로(`Store` 의 `http`)와, 그 자리에 끼운 가짜 DB(`DemoDB`)
- 가상 학교 기록을 "이번 주"로 옮겨 보여 주는 방법
- 체험 모드를 켤 때 바뀌는 설정과, 운영 서버에서 켜지지 않게 막는 안전장치

## 1. 한 곳만 바꿔 끼우기

운영 앱에서 풀이 기록·명단·멘토 정보를 읽고 쓰는 곳은 `app/store.py` 의 `Store` 하나뿐입니다. 그리고 `Store` 는 Supabase 와 통신하는 함수를 **바꿔 끼울 수 있게** 받습니다.

```python
class Store:
    def __init__(self, cfg: auth.Config, http=auth.http_json):
        self.cfg, self.http = cfg, http
        self._warned = False
```

운영에서는 `http` 자리에 진짜 인터넷 요청 함수(`auth.http_json`)가 들어갑니다. 체험 모드는 이 자리에 **메모리 안에서 Supabase 흉내를 내는 `DemoDB`** 를 넣습니다.

```python
def store() -> Store:
    return Store(config(), http=db())
```

```
운영:   화면 ─▶ Store ─(http_json: 인터넷)─▶ Supabase (진짜 DB)
체험:   화면 ─▶ Store ─(DemoDB: 메모리)───▶ 가상 학교 (practice_data\demo_school\db.json)
```

화면 코드(`main.py`, `dashboards.py`)와 `Store` 는 **한 줄도 다르지 않습니다.** 그래서 체험 화면이 곧 운영 화면입니다.

### DemoDB: 작은 가짜 Supabase

`Store` 는 Supabase 에 `answer_log?student_id=eq.〈번호〉&day=gte.2026-12-01&order=answered_at.asc` 같은 주소로 요청합니다(Supabase 의 REST 규칙, PostgREST). `DemoDB` 는 이 주소를 읽어 메모리의 표에서 같은 결과를 돌려줍니다.

```python
class DemoDB:
    """Store 가 보내는 요청(GET·POST·PATCH·DELETE, rpc)을 메모리 표로 처리한다."""

    def __init__(self, tables: dict | None = None):
        self.tables = {k: [dict(r) for r in v] for k, v in (tables or {}).items() if not k.startswith("_")}
        self._n = 0

    def __call__(self, method: str, url: str, headers: dict, body=None, timeout: int = 30):
        path = url.split("/rest/v1/", 1)[1]
        name, _, qs = path.partition("?")
        params = urllib.parse.parse_qsl(qs, keep_blank_values=True)
        if name.startswith("rpc/"):
            return 200, {"sync_roster": 0, "rollover_archive": 0}.get(name[4:], {})
        opt = {k: v for k, v in params if k in SPECIAL}
        conds = [(k, v) for k, v in params if k not in SPECIAL]
        table = self.tables.setdefault(name, [])
        hit = [r for r in table if all(_match(r, k, v) for k, v in conds)]
        if method == "GET":
            return 200, self._read(hit, opt)
        if method == "PATCH":
            for r in hit:
                r.update(body or {})
            return 204, None
        ...
```

**핵심 설명**

- 주소를 **표 이름**(`answer_log`)과 **조건**(`student_id=eq.…`)으로 나누고, 조건에 맞는 행만 골라 돌려줍니다. `eq`(같음), `in`(목록 중 하나), `gte`(이상) 같은 조건과, 정렬(`order`)·개수(`limit`)·건너뛰기(`offset`)를 이해합니다.
- **쓰기도 메모리에** 합니다. 학생이 답을 내면 `POST answer_log` 가 와서 표에 한 줄이 늘고, 담임 화면이 그 줄을 읽습니다. 서버를 끄면 사라지는 이유입니다.
- 이 흉내가 맞는지는 테스트가 지킵니다(`tests/test_demo.py`). 예를 들어 "`Store` 로 답을 기록하면 `answers_of` 로 다시 읽힌다", "같은 학생이 같은 날 같은 문항을 두 번 신고하면 거절된다(409)" 같은 운영 DB 의 규칙을 그대로 시험합니다.

## 2. 가상 기록을 "이번 주"로 옮기기

가상 학교의 기록은 2026년 9~11월로 만들어져 있습니다. 그대로 보여 주면 언제 열어도 "몇 주째 안 함"만 가득합니다. 그래서 불러올 때 날짜를 옮깁니다.

```python
def shift_dates(tables: dict, today: date) -> dict:
    """마지막 기록일이 이번 주(today 포함 7일 안)가 되도록 날짜를 7일 단위로 옮긴다. 요일은 그대로."""
    ...
    gap = ((today - last).days // 7) * 7
```

**핵심 설명**

- **7일 단위로** 옮기므로 **요일이 그대로** 입니다. 평일에만 공부한 기록이 주말로 밀려 가지 않습니다.
- 마지막 기록이 "오늘을 포함한 최근 7일 안"에 들어오도록 옮깁니다. 그래서 담임 화면의 "최근 14일 달성"이나 관리자 화면의 "최근 7일 참여" 같은 숫자가 언제 열어도 의미 있게 나옵니다.
- 그래서 책의 화면과 여러분 화면의 **날짜**는 다를 수 있습니다. 숫자의 흐름은 같습니다.

## 3. 체험 모드를 켤 때 바뀌는 것

`DEMO=on` 이면 서버가 시작할 때 `setup()` 을 먼저 부릅니다.

```python
def setup() -> auth.Config:
    """server.create_app 이 체험 모드일 때 부른다: 문항·그림 위치와 로그인 설정을 체험용으로."""
    refuse_on_production()
    cfg = config()
    os.environ["TUTOR_AUTH"] = "on"
    os.environ["APP_SECRET"] = cfg.secret
    os.environ.setdefault("DATA_SOURCE", "local")
    os.environ.setdefault("STUDENT_POOL", "draft")      # 예시 문항은 모두 검수 전(draft) -> 학생 화면에도 보이게 (빈 값을 직접 주면 존중)
    if os.environ.get("DATA_SOURCE") == "local" and not os.environ.get("LOCAL_QUESTIONS"):
        ...
        os.environ["LOCAL_QUESTIONS"] = ",".join(str(p) for p in QUESTION_FILES)
    from app import images
    images.LOCAL_MAP["aihub/b/"] = FIGURES
    db()
```

| 설정 | 체험 모드 값 | 운영 값 | 쓰임 (01-5) |
|---|---|---|---|
| `TUTOR_AUTH` | on | on | 로그인 모드로 화면 만들기 |
| `APP_SECRET` | 실행할 때마다 새 무작위 값 | Space Secret | 로그인 쿠키 서명 |
| `DATA_SOURCE` | local (내 PC 파일) | supabase | 문항을 어디서 읽나 |
| `LOCAL_QUESTIONS` | `practice_data\norm` 의 예시 문항 | — | 읽을 문항 파일 |
| `STUDENT_POOL` | draft | 학교가 정함 | 학생에게 검수 전 문항도 보이기 |
| 그림 폴더 | `practice_data\figures` | Supabase Storage | 그림 문항의 그림 |

**`STUDENT_POOL=draft` 가 들어간 사연**: 처음 만든 체험 모드에서 학생으로 들어가면 "아직 학생에게 공개된 문제가 없어요"만 나왔습니다. 예시 문항이 모두 검수 전(`draft`)인데, 학생 화면은 **교사가 공개하고 이용 권리를 확인한 문항만** 보여 주기 때문입니다(1권 01-1 의 이중 잠금). 담임·관리자로 시험할 때는 문제가 보여서 놓쳤다가, 이 책의 화면을 캡처하며 학생 화면을 직접 열어 보고서야 알았습니다. 응답 코드(200 OK)만 확인하는 시험으로는 잡히지 않는 문제였습니다. 지금은 테스트가 이 설정을 지킵니다.

## 4. 안전장치: 운영 서버에서는 켜지지 않는다

체험 로그인은 **아무 계정이나 골라 들어가는** 화면입니다. 학생들이 쓰는 운영 주소에서 이 화면이 열리면 큰일입니다. 그래서 운영 키가 하나라도 있으면 체험 모드를 거부합니다.

```python
PRODUCTION_KEYS = ("SUPABASE_URL", "SUPABASE_SERVICE_KEY", "SUPABASE_PUBLISHABLE_KEY")


def refuse_on_production() -> None:
    """안전장치: 운영 Supabase 키가 설정된 서버(예: 학교 운영 Space)에서는 체험 모드를 켜지 않는다.
    체험 로그인은 아무 계정이나 골라 들어가는 화면이라, 운영 주소에서 열리면 안 되기 때문."""
    found = [k for k in PRODUCTION_KEYS if os.environ.get(k, "").strip()]
    if found:
        raise SystemExit("[중단] 운영 설정(" + ", ".join(found) + ")이 있는 서버에서는 체험 모드(DEMO=on)를 켤 수 없습니다. "
                         "운영 서버라면 DEMO 변수를 지우세요. 체험용이라면 Supabase 변수가 없는 PowerShell 창이나 별도 Space 에서 실행하세요.")
```

실제로 운영 키를 넣은 창에서 체험 모드를 켜면 이렇게 멈춥니다.

```
[중단] 운영 설정(SUPABASE_URL, SUPABASE_SERVICE_KEY, SUPABASE_PUBLISHABLE_KEY)이 있는 서버에서는 체험 모드(DEMO=on)를 켤 수 없습니다. …
```

**핵심 설명**

- 학교 운영 Space 에는 항상 Supabase 키가 있습니다. 그래서 누가 실수로 Space 설정에 `DEMO=on` 을 넣어도 체험 로그인이 열리지 않고 서버가 멈춥니다. 멈추면 Logs 에 이유가 남으므로 바로 알아챌 수 있습니다.
- 8장에서 운영 작업(명단 올리기, 문항 적재)을 하느라 PowerShell 창에 키를 넣었다면, 그 창에서는 체험 모드가 켜지지 않습니다. `scripts\demo.ps1` 이 그 창에서만 키를 빼고 시작하는 이유입니다(02-1). 운영 작업 창과 체험 창을 나눠 쓰는 습관을 들입니다.

## 직접 해 보기

1. 체험 모드가 켜지지 않는 상황을 일부러 만들어 봅니다(가짜 값이라 아무 데도 연결되지 않습니다).

```powershell
$env:SUPABASE_URL = "https://example.invalid"
$env:DEMO = "on"
python -m app.server
Remove-Item Env:SUPABASE_URL, Env:DEMO
```

괄호 안에는 실제로 들어 있는 변수만 나옵니다. 위처럼 하나만 넣었으면 서버가 켜지지 않고 이렇게 끝납니다.

```
[중단] 운영 설정(SUPABASE_URL)이 있는 서버에서는 체험 모드(DEMO=on)를 켤 수 없습니다. 운영 서버라면 DEMO 변수를 지우세요. 체험용이라면 Supabase 변수가 없는 PowerShell 창이나 별도 Space 에서 실행하세요.
```

2. `tests\test_demo.py` 를 열어 `DemoDBTest` 의 테스트 이름들을 읽어 봅니다. 가짜 DB 가 지켜야 할 규칙이 한 줄씩 적혀 있습니다.

```powershell
python -m unittest tests.test_demo -v
```

## 1권에서 더 보기

- 1권 02-2 앱 구조(서버·화면·엔진·저장소), 02-3 test 환경과 production 환경, 01-1 학생에게 보일 문항 고르기
