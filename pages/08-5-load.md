## 08-5. 문항과 그림 올리기

지금까지 문항은 내 PC 의 파일에만 있었습니다. 이 쪽에서는 7장에서 고른 중1 단원 문항을 Supabase 의 `questions` 표에 넣고, 그림을 Storage 에 올립니다. 마지막으로 **어떤 문항을 학생에게 보여 줄지** 정합니다.

### 이 장에서 배울 것

- 그림을 먼저 올리는 이유와 Storage `figures` 버킷 만들기
- 올린 그림이 열리는지 확인하기(`check_figs.py`)
- 06 으로 문항 적재: A 와 B 를 **따로**
- 학생에게 보일 문항 정하기: `STUDENT_POOL=draft` 와 공개 SQL

### 1. 그림 먼저

문항이 먼저 들어가고 그림이 없으면, 학생 화면에 그림 자리가 빈 채로 문제가 나옵니다. 그래서 그림부터 올립니다.

| 순서 | 누를 곳 |
|---|---|
| 1 | Supabase → **Storage → New bucket** |
| 2 | 이름 `figures`, **Public bucket** 켜기 → Create |
| 3 | `figures` 안에 폴더 `aihub` → 그 안에 폴더 `b` |
| 4 | `b` 폴더를 연 채로 `data\aihub_m\figures_m1\` 의 PNG 를 모두 끌어다 놓기(763장, 약 6 MB) |

- 경로가 `figures/aihub/b/m1_000091_1.png` 모양이어야 합니다. 문항의 그림 경로가 `aihub/b/m1_000091_1.png` 처럼 저장되어 있기 때문입니다.
- **Public bucket** 이어야 학생 화면이 키 없이 그림을 받습니다. 그림은 문제 일부를 자른 것이라 학생 정보가 없습니다. 그렇다고 이 주소를 다른 곳에 퍼뜨리지는 않습니다(AI Hub 이용 조건).
- 한 번에 너무 많이 끌어다 놓으면 브라우저가 멈출 수 있습니다. 수백 장씩 나누어 올립니다.

#### 그림 주소

앱은 `FIGURE_BASE_URL` + `/` + 그림 경로로 그림을 받습니다(`app/images.py`).

```python
def _base_url() -> str:
    """FIGURE_BASE_URL (Space 변수에 붙여 넣을 때 섞이는 앞뒤 공백·줄바꿈·끝의 / 는 지움. 공백이 남으면 Storage 가 400)"""
    return os.environ.get("FIGURE_BASE_URL", "").strip().rstrip("/")


@lru_cache(maxsize=512)
def _fetch(path: str):
    from PIL import Image
    base = _base_url()
    if base:
        req = urllib.request.Request(f"{base}/{path}", headers=UA)
        with urllib.request.urlopen(req, timeout=15) as r:
            return Image.open(io.BytesIO(r.read())).convert("RGB")
    for prefix, folder in LOCAL_MAP.items():
        …
```

코드 설명

- `FIGURE_BASE_URL` 은 `https://〈프로젝트〉.supabase.co/storage/v1/object/public/figures` 입니다. 끝이 **버킷 이름 `figures`** 이고, `/` 로 끝나지 않습니다(붙여도 코드가 지워 줌).
- 값을 넣지 않으면 내 PC 폴더(`LOCAL_MAP`)에서 찾습니다(08-4). Space 에는 그 폴더가 없으므로 꼭 넣어야 합니다.
- 실패한 그림은 기억하지 않고(`lru_cache` 는 예외를 저장하지 않음) 다음에 다시 시도합니다. 그래서 그림을 나중에 올려도 앱을 다시 시작하지 않고 보입니다. 필자 학교에서 "그림을 올렸는데 재시작 전까지 안 보인다"는 문제를 겪고 고친 부분입니다.

#### 올린 그림이 열리는지 확인

끌어다 놓다가 몇 장 빠뜨리기 쉽습니다. 문항 파일에 적힌 그림이 모두 공개 주소로 열리는지 확인하는 스크립트를 프로젝트 폴더에 `check_figs.py` 로 저장합니다. 아무것도 쓰지 않고 읽기만 합니다.

```python
# check_figs.py : 문항 파일의 그림이 공개 주소(FIGURE_BASE_URL)에서 열리는지 확인 (읽기만 함)
import json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

base = os.environ.get("FIGURE_BASE_URL", "").strip().rstrip("/")
if not base:
    sys.exit("FIGURE_BASE_URL 환경변수가 필요합니다.")
paths = sorted({p for f in sys.argv[1:] for line in open(f, encoding="utf-8")
                for p in (json.loads(line).get("figure_paths") or [])})


def status(path):
    req = urllib.request.Request(f"{base}/{path}", method="HEAD", headers={"User-Agent": "math-tutor/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code          # Supabase 는 파일이 없을 때 400 을 돌려준다
    except Exception:
        return -1


with ThreadPoolExecutor(8) as ex:
    codes = list(ex.map(status, paths))
bad = [p for p, c in zip(paths, codes) if c != 200]
print(f"그림 {len(paths)}장 중 열림 {len(paths) - len(bad)}장, 안 열림 {len(bad)}장")
for p in bad[:10]:
    print("  안 열림:", p)
```

```powershell
$env:FIGURE_BASE_URL = "https://〈프로젝트〉.supabase.co/storage/v1/object/public/figures"
python check_figs.py data\aihub_m\load_m1\aihub_B_m1.jsonl
```

필자가 내 PC 에 Storage 를 흉내 낸 서버를 띄우고 일부러 3장을 빼고 시험한 결과입니다.

```
그림 763장 중 열림 760장, 안 열림 3장
  안 열림: aihub/b/m1_000080_1.png
  안 열림: aihub/b/m1_000090_1.png
  안 열림: aihub/b/m1_000091_1.png
```

- `HEAD` 요청은 파일 내용 없이 "있는지"만 묻습니다. 763장을 몇 초 만에 확인합니다.
- Supabase Storage 는 파일이나 버킷이 없을 때 404 가 아니라 **400** 을 돌려줍니다. 그래서 200 이 아닌 것은 모두 "안 열림"으로 셉니다.
- 모두 열리면 `안 열림 0장` 이 나옵니다. 빠진 그림만 다시 올리고 한 번 더 실행합니다.

### 2. 문항 적재: A 와 B 를 따로

08-2 의 창(주소와 secret 키가 들어 있는 창)에서 실행합니다. 7-3 에서 본 것처럼 **파일마다 한 번씩** 돌립니다.

```powershell
# ① 미리보기 (네트워크 안 씀)
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_A_fixed.jsonl --dry-run
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_B_m1.jsonl --dry-run
# ② 적재
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_A_fixed.jsonl
python scripts\06_load_supabase.py --file data\aihub_m\load_m1\aihub_B_m1.jsonl
```

미리보기는 7-3 과 같이 `적재 대상 1774개 / 제외 0개`, `적재 대상 753개 / 제외 0개` 가 나와야 합니다.

#### 한 번에 주면 안 되는 이유

예시 데이터로 확인해 보면 차이가 분명합니다.

```powershell
python scripts\06_load_supabase.py --file practice_data\norm\aihub_A_fixed.jsonl practice_data\norm\aihub_B_sel.jsonl --dry-run
```

```
읽음: 적재 대상 114개 / 제외 16개 / 파일 안 중복 0개
  제외 이유 - 추가 열 구성이 다른 행과 다름: 16
```

그림 문항 16개가 **모두** 빠집니다. 06 은 한 번에 보내는 행들의 열이 모두 같아야 해서(PostgREST 요구), 첫 행과 추가 열 구성이 다른 행을 뺍니다.

```python
        extra = tuple(c for c in EXTRA_COLS if c in row)
        if extra_cols is None:
            extra_cols = extra
        elif extra != extra_cols:
            why["추가 열 구성이 다른 행과 다름"] += 1
            bad.append({"file": str(p), "line": ln, "source_ref": row.get("source_ref"), "reason": "추가 열 구성 불일치"})
```

B 문항에는 그림 여러 장을 담는 `figure_paths` 열이 있고 A 에는 없습니다. A 파일이 먼저 읽히니 B 가 "다른 행"이 됩니다.

이미 한 번에 적재해 그림 문항이 빠졌다면, **B 파일만 따로 다시 실행**하면 됩니다. 06 의 기본은 "새 문항만 추가"라서, 이미 들어간 A 는 건드리지 않고 빠졌던 B 만 들어갑니다.

#### 적재 스크립트의 안전장치

```python
def check_key(key: str) -> None:
    """공개용(anon/publishable) 키를 실수로 넣었는지 확인."""
    if key.startswith("sb_publishable_"):
        sys.exit("[중단] publishable 키입니다. Secret key 또는 service_role 키가 필요합니다. (Settings > API Keys)")
```

```python
    if row.get("status", "draft") == "published":
        return "published 상태는 적재 스크립트에서 올리지 않음 (검증·이용허락 확인 후 따로 게시)"
```

- publishable 키로는 문항 표에 쓸 수 없으므로 시작할 때 막습니다.
- 적재 스크립트는 문항을 **published 로 올리지 않습니다.** 모든 문항은 `draft`(검수 전)로 들어갑니다. 공개는 교사가 따로 결정합니다(4절).
- **같은 파일을 다시 올려도 안전합니다.** 기본은 "새 문항만 추가"라서 이미 있는 문항(`source`+`source_ref` 가 같은 것)은 건드리지 않습니다. 문항을 고쳐 다시 반영할 때는 `--refresh` 를 씁니다(9장 09-2).

#### 확인

```sql
select status, count(*) from questions group by status;          -- draft 2527
select unit_id, count(*) from questions group by unit_id order by unit_id;
select count(*) from questions where figure_paths is not null;   -- 753
```

### 3. 앱이 DB 에서 문항을 읽게

08-4 의 운영 창에서 `DATA_SOURCE` 만 바꿔 다시 띄웁니다.

```powershell
$env:DATA_SOURCE = "supabase"
$env:SUPABASE_EBSI_COLUMNS = "on"
$env:FIGURE_BASE_URL = "https://〈프로젝트〉.supabase.co/storage/v1/object/public/figures"
Remove-Item Env:LOCAL_QUESTIONS
python -m app.server
```

- `SUPABASE_EBSI_COLUMNS=on` 이면 앱이 DB 에서 SQL 005 가 만든 그림 열(`figure_paths`)까지 읽습니다(`app/data_source.py` 의 `EBSI_COLUMNS = ",figure_paths,item_image_path"`). 빼면 그림이 한 장인 문항은 `figure_path` 로 보이지만, **그림이 두 장 이상인 문항은 첫 장만** 나옵니다. 이름에 EBSi 가 붙은 것은 EBSi 문항 때문에 처음 만든 열이라서입니다.
- 문항은 **앱이 시작할 때 한 번** 읽습니다. 문항을 새로 넣거나 고친 뒤에는 앱을 다시 시작해야 반영됩니다(Space 는 Restart).
- 08-4 와 같은 카드가 보이고, 그림 문항에 그림이 나오면 성공입니다.

### 4. 학생에게 보일 문항 정하기

앱은 계정에 따라 다른 문항을 읽습니다(`app/data_source.py`).

```python
def _visible(row: dict, mode: str) -> bool:
    status = row.get("status", "draft")
    if mode == "teacher":
        return status in ("draft", "published")
    return status == "published" and row.get("rights_status") == "cleared"
```

- 교사·관리자는 `draft` 와 `published` 를 모두 봅니다. 검수하려면 먼저 봐야 하기 때문입니다.
- 학생은 **published 이면서 이용 허락이 확인된(cleared)** 문항만 봅니다.
- 방금 넣은 문항은 모두 `draft` 이므로, 이대로는 학생 화면에 문제가 하나도 없습니다.

방법은 두 가지입니다.

| 방법 | 하는 일 | 언제 |
|---|---|---|
| A. `STUDENT_POOL=draft` | 학생에게도 draft 를 보여 줌(환경변수 하나) | 시범 운영, 연수 |
| B. 단원별 공개 SQL | 검수를 마친 단원만 published 로 | 정식 운영(권장) |

#### B. 단원별 공개 SQL

`questions` 표에는 "공개하려면 갖춰야 할 조건"이 걸려 있습니다(`db/001_schema.sql`).

```sql
  -- 게시(published) 조건: 단원·난이도 태깅 + 검증 + 이용 허락 확인
  check (
    status <> 'published'
    or (unit_id is not null and difficulty is not null
        and verified and rights_status = 'cleared'
        and solution_md is not null)
  )
```

적재된 문항은 모두 `verified = false` 입니다. 그래서 `status` 만 바꾸면 조건에 걸려 **UPDATE 전체가 실패**합니다. 교사가 검수를 마친 단원에 대해 `verified` 도 함께 바꾸고, 해설이 없는 문항은 뺍니다.

```sql
update questions
   set verified = true, status = 'published', rights_status = 'cleared'
 where source = 'aihub' and status = 'draft'
   and unit_id in ('M01', 'M02', 'M03')          -- 검수를 마친 단원만
   and coalesce(solution_md, '') <> '';           -- 해설 없는 문항은 공개하지 않음
```

- `verified = true` 는 "교사가 정답·해설을 확인했다"는 표시입니다. 확인하지 않은 단원에 붙이지 않습니다.
- `rights_status = 'cleared'` 는 "이용 조건을 확인했다"는 표시입니다. AI Hub 데이터의 이용 조건(출처 표시 등)을 확인한 뒤에 붙입니다.
- 해설이 없는 문항(중1 단원에서 128개)은 이 SQL 로 공개되지 않고 draft 로 남습니다. 학생에게 보여 주려면 손 보정으로 해설을 채운 뒤 `--refresh --with-solution` 으로 반영합니다(1권 05-2).
- 공개한 뒤 앱을 다시 시작합니다. 이때 `STUDENT_POOL` 은 **넣지 않습니다**(넣으면 draft 도 다시 보임).

어떤 단원을 언제 학생에게 열지, 이용 조건이 충족되었는지는 **선생님이 판단**합니다.

### 실습

1. 그림을 몇 장 빼고 올린 뒤 `check_figs.py` 로 빠진 그림을 찾아 보세요.
2. 위 공개 SQL 에서 `verified = true,` 를 빼고 실행해 보고, 어떤 오류가 나는지 확인하세요(오류가 나면 아무 행도 바뀌지 않습니다).
3. 공개 SQL 뒤 `select status, count(*) from questions where unit_id in ('M01','M02','M03') group by status;` 로 published 와 draft 로 남은 수를 세어 보세요.

### 1권에서 더 보기

- 1권 12-2 문항 적재와 퇴역: 06·07
- 1권 12-3 Storage 에 그림 올리기
- 1권 05-2 손 보정 파일 만들기
