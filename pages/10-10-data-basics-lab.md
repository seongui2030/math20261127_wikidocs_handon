# 10-10. 실습: JSON·JSONL, 관계형 데이터베이스, Storage 손으로 해 보기

이 책에서 문항 파일(`.jsonl`)을 Supabase 의 `questions` 표에 넣고(08-5), 그림을 `figures` 버킷에 올렸습니다(07장). 명령은 따라 했지만 "JSONL 이 뭐지?", "표에 넣는다는 게 무슨 뜻이지?" 하는 물음이 남았을 수 있습니다. 이 쪽에서는 **설치도, 인터넷도, Supabase 계정도 없이** 파이썬만으로 그 세 그릇을 직접 만져 봅니다.

- 개념 설명과 이 앱의 실제 코드는 1권 15-9 에 있습니다. 이 쪽은 손으로 해 보는 쪽입니다.
- 데이터베이스를 처음 배우는 고등학생도 따라 할 수 있게 썼습니다. 수업 1~2차시(50분 기준) 분량입니다.

## 이 장에서 배울 것

- JSON 의 값 6종류와 파이썬 값의 대응, 자주 하는 문법 실수 세 가지
- JSONL 을 한 줄씩 읽고, 고장 난 줄만 건너뛰는 방법
- 표·기본 키·외래 키·제약 조건을 만들고, 제약 조건이 실수를 **막는 것**을 직접 보기
- `SELECT`·`JOIN`·`GROUP BY`·`UPSERT`
- Storage 의 버킷·경로·공개 주소, 표에는 그림 대신 **경로**만 넣는 까닭

## 준비물

| 준비물 | 어디에 |
|---|---|
| Python 3.10 이상 | 01장에서 설치한 것 그대로 |
| `data-basics.zip` | 이 책 저장소의 `downloads` 폴더 |

압축 안에 들어 있는 것:

| 파일 | 내용 |
|---|---|
| `step1_json.py` | 1단계: JSON |
| `step2_jsonl.py` | 2단계: JSONL |
| `step3_tables.py` | 3단계: 관계형 데이터베이스 (SQLite 로 연습) |
| `step4_storage.py` | 4단계: Storage |
| `units.json` | 단원 3개 (JSON 배열) |
| `questions_sample.jsonl` | 예시 문항 5개 (실제 앱 문항 파일과 같은 형식, 내용은 예시) |
| `broken.jsonl` | 일부러 고장 낸 줄이 든 파일 |
| `storage/figures/demo/q003_1.png` | `figures` 버킷 대신 쓰는 폴더 속 그림 |
| `README.md` | 파일 설명과 실행 명령 |

> **왜 SQLite 인가요?** Supabase 의 데이터베이스는 PostgreSQL 입니다. 연습할 때마다 Supabase 에 표를 만들 수는 없으므로, 파이썬에 들어 있는 관계형 데이터베이스 **SQLite** 로 같은 개념을 연습합니다. 표·키·제약 조건·SQL 은 같고, 오류 메시지 글자와 몇몇 문법이 조금 다릅니다(맨 아래 표).

## 0. 압축 풀기

### 파일 위치

이 책 저장소를 `D:\math20261127_wikidocs_handon` 에 받았을 때의 전체 경로입니다. 다른 곳에 받았다면 앞부분만 바꾸어 읽으세요.

| 무엇 | 전체 경로 |
|---|---|
| `downloads` 폴더 | `D:\math20261127_wikidocs_handon\downloads` |
| 실습 압축파일 | `D:\math20261127_wikidocs_handon\downloads\data-basics.zip` |
| 압축 전 원본 폴더 | `D:\math20261127_wikidocs_handon\downloads\data-basics\` |
| 이 쪽 본문 | `D:\math20261127_wikidocs_handon\pages\10-10-data-basics-lab.md` |
| 압축을 다시 만드는 스크립트 | `D:\math20261127_wikidocs_handon\tools\make_data_zip.py` |

탐색기에서 `downloads` 폴더를 바로 열려면 PowerShell 에 입력합니다.

```powershell
explorer D:\math20261127_wikidocs_handon\downloads
```

### 압축 풀기

위키독스에서 내려받았다면 압축파일이 `내려받기`(`$HOME\Downloads`) 폴더에 있습니다.

```powershell
Expand-Archive -Path "$HOME\Downloads\data-basics.zip" -DestinationPath D:\실습 -Force
Set-Location D:\실습\data-basics
$env:PYTHONIOENCODING = "utf-8"
```

- 압축을 저장소에서 바로 쓴다면 첫 줄을 이렇게 바꾸세요.

  ```powershell
  Expand-Archive -Path D:\math20261127_wikidocs_handon\downloads\data-basics.zip -DestinationPath D:\실습 -Force
  ```
- `PYTHONIOENCODING` 은 PowerShell 창에서 한글이 깨지지 않게 합니다. 창을 새로 열면 다시 입력합니다.

---

## 1단계. JSON: 규칙대로 쓴 데이터 한 덩어리

```powershell
python step1_json.py
```

```text
1) json.loads 결과의 종류: dict
   이름: 삼각형의 작도 / 첫 키워드: 작도 / 시범: True / 메모: None
2) JSON 값의 종류 -> 파이썬 종류
   unit_id    str
   name_ko    str
   keywords   list
   pilot      bool
   sort_order int
   memo       NoneType
3) 다시 JSON 텍스트로 (직렬화)
   {"unit_id": "M23", "name_ko": "삼각형의 작도", "keywords": ["작도", "삼각형"], "pilot": true, "sort_order": 23, "memo": null}
   ensure_ascii 를 빼면: {"name_ko": "\uc791\ub3c4"}
4) 자주 하는 실수
   {'unit_id': 'M23'}     -> Expecting property name enclosed in double quotes (위치 1)
   {"unit_id": "M23",}    -> Expecting property name enclosed in double quotes (위치 18)
   {"unit_id": M23}       -> Expecting value (위치 12)
```

### 읽는 법

- **1)** `json.loads` 는 JSON **텍스트**(글자)를 파이썬 **값**으로 바꿉니다(**역직렬화**). JSON 의 **객체** `{…}` 는 파이썬 `dict` 가 됩니다.
- **2)** JSON 값은 여섯 종류뿐입니다: 객체·배열·문자열·수·참거짓·null. 각각 `dict`·`list`·`str`·`int`(또는 `float`)·`bool`·`None` 이 됩니다. JSON 은 `true`·`null` 처럼 **소문자**, 파이썬은 `True`·`None` 처럼 대문자로 시작하는 것도 눈여겨보세요.
- **3)** `json.dumps` 는 반대 방향(**직렬화**)입니다. `ensure_ascii=False` 를 빼면 한글이 `\uc791` 같은 유니코드 이스케이프로 바뀝니다. 틀린 JSON 은 아니지만 사람이 읽기 어려워서, 이 앱의 스크립트는 모두 `ensure_ascii=False` 를 씁니다.
- **4)** 자주 하는 실수 세 가지와 그 오류 메시지입니다. `위치` 는 몇 번째 글자에서 막혔는지(0부터 셈)입니다.

| 실수 | 고친 것 |
|---|---|
| 작은따옴표 `{'unit_id': 'M23'}` (파이썬 dict 를 `print` 한 모양) | `{"unit_id": "M23"}` |
| 마지막 값 뒤 쉼표 `{"unit_id": "M23",}` | `{"unit_id": "M23"}` |
| 문자열인데 따옴표 없음 `{"unit_id": M23}` | `{"unit_id": "M23"}` |

> **생각해 보기**: 2번 실수의 메시지가 왜 "쉼표가 남았다"가 아니라 "큰따옴표로 감싼 속성 이름이 와야 한다"일까요? 해석기는 쉼표를 보고 **다음 키가 올 것**이라고 기대했는데 `}` 가 왔기 때문입니다. 오류 메시지는 "무엇을 기대했는데 무엇이 왔는가"로 읽으면 쉽습니다.

---

## 2단계. JSONL: 한 줄에 JSON 하나

```powershell
python step2_jsonl.py
```

```text
1) 문항 파일 한 줄씩 읽기
   5문항
   q001  M21  low   그림: None
   q002  M21  mid   그림: None
   q003  M23  mid   그림: demo/q003_1.png
   q004  M23  high  그림: None
   q005  M30  low   그림: None
2) 고장 난 줄이 섞인 파일
   [건너뜀] broken.jsonl 2번째 줄: Expecting property name enclosed in double quotes
   읽은 문항 2개 (고장 난 줄만 빠지고 나머지는 읽음)
3) 파일 전체를 JSON 하나로 읽으면?
   오류: Extra data (줄 2) -> JSONL 은 파일 전체가 JSON 하나가 아니다
4) 한 줄 덧붙이기 (앞의 줄은 다시 쓰지 않음)
   my_questions.jsonl: 6줄
```

### 핵심 코드

```python
def read_jsonl(path):
    """한 줄씩 읽어 (줄 번호, 값). 빈 줄은 건너뛰고, 고장 난 줄은 값 대신 None."""
    with open(path, encoding="utf-8") as f:
        for no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                yield no, json.loads(line)
            except json.JSONDecodeError as e:
                print(f"   [건너뜀] {path.name} {no}번째 줄: {e.msg}")
                yield no, None
```

- 파일을 **한 줄씩** 읽어 줄마다 `json.loads` 합니다. 이 앱이 문항을 Supabase 에 올리는 `scripts/06_load_supabase.py` 의 `read_rows` 와 같은 구조입니다(1권 15-9 의 2-3).
- `yield` 는 값을 목록에 모으지 않고 **하나씩 내보내는** 제너레이터를 만듭니다. 5,555줄짜리 파일도 메모리를 조금만 씁니다.
- 고장 난 줄에서 멈추지 않고 `None` 을 내보내서, 부르는 쪽이 **나머지 줄은 계속 읽습니다**(2번 결과).

### 읽는 법

- **2)** `broken.jsonl` 은 네 줄짜리인데 2번째 줄 끝에 쉼표가 있고, 3번째 줄은 비어 있습니다(빈 줄은 오류가 아니라 그냥 건너뜁니다). 2번째 줄만 빠지고 1·4번째 줄(문항 2개)은 읽혔습니다. JSON 배열 하나로 저장했다면 쉼표 하나 때문에 **파일 전체**를 못 읽었을 것입니다.
- **3)** JSONL 파일 **전체**는 JSON 이 아닙니다. 첫 줄을 다 읽은 뒤 두 번째 줄에서 "남는 데이터(`Extra data`)"가 있다고 막힙니다.
- **4)** 문항을 더할 때 앞의 줄을 다시 쓰지 않고 파일 끝에 **한 줄 덧붙이면**(`open(…, "a")`) 됩니다. **줄 수 = 문항 수**입니다.

> `my_questions.jsonl` 은 이 단계를 실행하면 새로 생기는 파일입니다. 지워도 됩니다.

---

## 3단계. 관계형 데이터베이스: 규칙을 스스로 지키는 표

```powershell
python step3_tables.py
```

```text
1) 표 만들기 (CREATE TABLE)
   units · questions · attempts
2) JSON·JSONL 을 표에 넣기 (INSERT)
   단원 3 / 문항 5 / 풀이 기록 5
3) 골라 보기 (SELECT … WHERE … ORDER BY)
   ('q003', 'mid', '2')
   ('q004', 'high', '5')
4) 표 잇기 (JOIN) + 묶어 세기 (GROUP BY)
   기본 도형      시도 1 · 정답 1
   삼각형의 작도    시도 3 · 정답 1
   자료의 정리와 해석 시도 1 · 정답 1
5) 제약 조건이 막아 주는 실수
   같은 문항을 또 넣기    -> 막힘: UNIQUE constraint failed: questions.source, questions.source_ref
   없는 단원 M99      -> 막힘: FOREIGN KEY constraint failed
   난이도 'easy'     -> 막힘: CHECK constraint failed: difficulty in ('low', 'mid', 'high')
   정답 비우기         -> 막힘: NOT NULL constraint failed: questions.answer
6) 있으면 고치고 없으면 넣기 (UPSERT: INSERT … ON CONFLICT)
   q004 난이도: mid / 문항 수: 5
7) 표 -> JSON (앱이 Supabase 에서 받는 모양)
   [{"source_ref": "q003", "unit_id": "M23", "choices": ["① 0", "② 1", "③ 2", "④ 3", "⑤ 무수히 많다"]}]
```

### 3-1. 표 만들기: 스키마

```sql
create table units (
  unit_id     text primary key,                 -- 기본 키: 겹치지 않고 비지 않는 이름표
  name_ko     text not null unique,
  sort_order  integer not null
);
create table questions (
  source      text not null,
  source_ref  text not null,
  unit_id     text not null references units(unit_id),   -- 외래 키: units 에 있는 단원만
  difficulty  text check (difficulty in ('low', 'mid', 'high')),
  qtype       text not null,
  stem_md     text not null,
  choices     text not null default '[]',      -- PostgreSQL 에서는 jsonb
  answer      text not null,
  figure_path text,                            -- 그림 파일은 Storage 에, 여기에는 경로만
  primary key (source, source_ref)             -- 두 열을 합친 기본 키
);
create table attempts (
  student     text not null,
  source      text not null,
  source_ref  text not null,
  correct     integer not null check (correct in (0, 1)),
  foreign key (source, source_ref) references questions(source, source_ref)
);
```

| 용어 | 뜻 | 여기서 |
|---|---|---|
| **표**(table) | 같은 종류의 데이터 모음 | `units`, `questions`, `attempts` |
| **행**(row) | 데이터 한 건 | 문항 하나 |
| **열**(column) | 모든 행이 가지는 항목 | `unit_id`, `answer` |
| **스키마**(schema) | 열·자료형·규칙을 정한 설계 | 위의 `create table` 전체 |
| **기본 키**(primary key) | 행 하나를 정확히 가리키는 열. 겹침·빈칸 없음 | `units.unit_id` |
| **합성 키**(composite key) | 열 여러 개를 합친 키 | `questions` 의 `(source, source_ref)` |
| **외래 키**(foreign key) | 다른 표의 기본 키를 가리키는 열 | `questions.unit_id` → `units` |
| **제약 조건**(constraint) | 들어갈 값을 제한하는 규칙 | `not null`, `unique`, `check` |

세 표는 **키로 이어져** 있습니다: 풀이 기록 → 문항 → 단원. "관계형"이라는 이름이 여기서 왔습니다.

```text
 attempts (풀이 기록)            questions (문항)                units (단원)
 ┌─────────┬───────────┐        ┌───────────┬─────────┐        ┌─────────┬──────────────┐
 │ student │source_ref ├──────▶ │source_ref │ unit_id ├──────▶ │ unit_id │ name_ko      │
 │ s1      │ q003      │        │ q003      │ M23     │        │ M23     │ 삼각형의 작도 │
 └─────────┴───────────┘        └───────────┴─────────┘        └─────────┴──────────────┘
         외래 키                     기본 키 · 외래 키                 기본 키
```

> 실제 앱의 `questions` 표는 `id`(UUID) 를 기본 키로 쓰고 `(source, source_ref)` 에는 `unique` 를 겁니다. 여기서는 간단히 하려고 `(source, source_ref)` 를 바로 기본 키로 했습니다. 둘 다 "같은 원본 문항이 두 번 들어가지 않는다"는 점은 같습니다.

### 3-2. 넣기: JSON·JSONL → 표

```python
units = json.loads((HERE / "units.json").read_text(encoding="utf-8"))
db.executemany("insert into units values (:unit_id, :name_ko, :sort_order)", units)
rows = [json.loads(line) for line in open(HERE / "questions_sample.jsonl", encoding="utf-8") if line.strip()]
for q in rows:
    q["choices"] = json.dumps(q["choices"], ensure_ascii=False)     # 목록은 JSON 글자로 한 칸에
```

- `units.json` 은 JSON **배열** 하나(파일 전체가 JSON), `questions_sample.jsonl` 은 **JSONL**(줄마다 JSON) 입니다. 읽는 방법이 다른 것을 비교해 보세요.
- `:unit_id` 처럼 쓰면 dict 의 같은 이름 키 값이 들어갑니다. 값을 SQL 글자에 직접 이어 붙이지 않고 이렇게 **자리표시자**(placeholder)로 넘겨야 따옴표가 든 값도 안전합니다.
- 선택지 목록은 표의 칸 하나에 **JSON 글자**로 넣습니다. PostgreSQL 은 이런 칸을 위한 `jsonb` 자료형이 따로 있습니다(1권 15-9 의 3-7).

### 3-3. 골라 보기·잇기·묶어 세기

```sql
select source_ref, difficulty, answer from questions where unit_id = 'M23' order by source_ref
```

```sql
select u.name_ko, count(a.student) as tries, coalesce(sum(a.correct), 0) as right
from units u
left join questions q on q.unit_id = u.unit_id
left join attempts a on a.source = q.source and a.source_ref = q.source_ref
group by u.unit_id
order by u.sort_order
```

- `where`: 조건에 맞는 **행**만, `select 열, 열`: 필요한 **열**만 고릅니다.
- `join … on …`: 키가 같은 행끼리 **표를 잇습니다**(조인). `left` 는 왼쪽 표(`units`)의 행을 짝이 없어도 남깁니다.
- `group by`: 같은 단원끼리 **묶고**, `count`·`sum` 으로 셉니다. `coalesce(값, 0)` 은 값이 null 이면 0 을 씁니다.
- 결과 "삼각형의 작도 시도 3 · 정답 1": M23 문항(q003, q004)에 대한 풀이 기록 3건 중 정답 1건입니다. 이 앱이 단원별 정답률로 단원 띠를 칠하는 것(02-2 의 `UNIT_RATE`)도 같은 원리입니다.

### 3-4. 제약 조건이 막아 주는 실수 (가장 중요)

5번 결과의 네 줄은 모두 **데이터베이스가 스스로 거부한 것**입니다. 프로그램에 실수가 있어도 잘못된 데이터가 들어가지 않습니다.

| 실수 | 막은 규칙 | 오류 메시지 (SQLite) | PostgreSQL(Supabase)에서는 |
|---|---|---|---|
| 같은 문항을 또 넣기 | 기본 키 | `UNIQUE constraint failed` | `duplicate key value violates unique constraint` |
| 없는 단원 M99 | 외래 키 | `FOREIGN KEY constraint failed` | `violates foreign key constraint` |
| 난이도 `'easy'` | check | `CHECK constraint failed` | `violates check constraint` (이 앱은 enum 형이라 `invalid input value for enum difficulty`) |
| 정답 비우기 | not null | `NOT NULL constraint failed` | `null value in column "answer" … violates not-null constraint` |

Supabase 에 문항을 올리다가 이런 메시지가 나오면, 데이터베이스가 **고장 난 것이 아니라 규칙을 지킨 것**입니다. 메시지에 적힌 규칙과 열 이름을 보고 JSONL 의 그 줄을 고치면 됩니다.

### 3-5. UPSERT: 있으면 고치고, 없으면 넣기

```sql
insert into questions (source, source_ref, unit_id, difficulty, qtype, stem_md, answer)
values ('demo', 'q004', 'M23', 'mid', 'short_answer', '(고친 문제)', '5')
on conflict (source, source_ref) do update set difficulty = excluded.difficulty
```

- `on conflict (source, source_ref)`: 키가 겹치면(이미 있으면)
- `do update set difficulty = excluded.difficulty`: 새로 넣으려던 값(`excluded`)으로 **고칩니다**.
- 결과: q004 의 난이도가 `high` → `mid` 로 바뀌고 문항 수는 **5 그대로**입니다.

08-5 에서 06 스크립트를 `--refresh` 로 실행한 것이 바로 이것입니다. Supabase 에는 SQL 대신 웹 주소로 보냅니다.

```text
POST /rest/v1/questions?on_conflict=source,source_ref
Prefer: resolution=merge-duplicates      ← 겹치면 고치기 (--refresh)
Prefer: resolution=ignore-duplicates     ← 겹치면 건드리지 않기 (기본)
```

### 3-6. 표 → JSON

7번 결과처럼 표의 한 행은 JSON 객체 하나, 여러 행은 JSON 배열이 됩니다. 이 앱이 Supabase 에서 표를 읽을 때 받는 응답이 정확히 이 모양입니다. 정리하면 이 앱의 데이터는 이렇게 돕니다.

```text
JSONL 파일 ─(한 줄씩 읽기·POST)─▶ 표 ─(GET 응답)─▶ JSON ─▶ 파이썬 list[dict] ─▶ 학생 화면
```

---

## 4단계. Storage: 그림은 사물함에, 표에는 번호표만

```powershell
python step4_storage.py
```

```text
1) 그림이 있는 문항
   q003  경로(figure_path): demo/q003_1.png
         버킷 안에 있나: True (430바이트)
         공개 주소: https://<프로젝트>.supabase.co/storage/v1/object/public/figures/demo/q003_1.png
2) 경로가 틀리면
   내 PC 에서 demo/q003_1.PNG 있나: True  <- Windows 폴더는 대소문자를 구분하지 않음
   Supabase Storage 는 대소문자를 구분하므로, 같은 경로가 실제 서비스에서는 '없는 객체' 오류(그림이 안 나옴)
3) 데이터베이스에 그림을 통째로 넣지 않는 까닭
   이 그림 430바이트 vs 경로 글자 15바이트
```

| 용어 | 뜻 | 여기서 | 실제 앱 |
|---|---|---|---|
| **객체 저장소**(object storage) | 파일을 보관하는 서비스 | `storage/` 폴더 | Supabase Storage |
| **버킷**(bucket) | 파일을 담는 큰 통, 공개/비공개를 정함 | `storage/figures` | `figures` (공개) |
| **객체**(object) | 저장된 파일 하나 | `q003_1.png` | 문항 그림 한 장 |
| **경로**(path) | 버킷 안에서 객체의 이름 | `demo/q003_1.png` | `aihub/b/m1_000630_1.png` |

```python
def public_url(path):
    """공개 버킷의 객체 주소 = 기본 주소 + / + 경로."""
    return BASE_URL.rstrip("/") + "/" + path.strip().lstrip("/")
```

- 표의 `figure_path` 칸에는 그림이 아니라 **경로 글자**만 있습니다. 앱은 Space 변수 `FIGURE_BASE_URL` 뒤에 이 경로를 붙여 그림을 받습니다(08-6).
- **2)** 내 PC(Windows)에서는 `.PNG` 와 `.png` 를 같은 파일로 보지만, Supabase Storage 는 **대소문자까지 똑같아야** 같은 객체입니다. 내 PC 에서 잘 되던 그림이 배포 뒤에 안 나온다면 경로의 대소문자부터 확인하세요. Supabase Storage 는 객체가 없을 때 404 가 아니라 `400` 과 `{"error":"not_found"}` 를 돌려줍니다.
- **3)** 그림은 표에 넣기엔 크고(실제 문항 그림은 수십~수백 KB), 경로는 수십 바이트입니다. 표는 **어느 문항에 어떤 그림**이라는 관계만, Storage 는 **파일 자체**를 맡습니다. 그래서 이 책의 순서는 늘 **그림 먼저 올리고 → 문항 적재**입니다. 순서를 바꾸면 표에는 경로가 있는데 Storage 에는 파일이 없는 문항이 생깁니다.

---

## 5. 연습 문제

`step3_tables.py` 맨 아래에 줄을 덧붙여 풀어 보세요. **답은 아래에 있지만, 먼저 직접 써 보세요.** (6번 UPSERT 가 q004 를 `mid` 로 바꾸므로, 1번 답은 6번 **앞**에 넣어 실행한 결과입니다.)

1. 난이도별 문항 수를 `low`, `mid`, `high` 순서로 세어 보세요.
2. 그림이 있는 문항의 `source_ref` 와 **단원 이름**을 함께 보이세요. (힌트: 두 표를 잇기)
3. 없는 문항 `q999` 에 대한 풀이 기록을 `attempts` 에 넣으면 어떻게 될까요? 예상한 뒤 실행해 보세요.
4. 학생별로 푼 문항 수와 맞힌 수를 세어 보세요.
5. (생각) `units.json` 의 단원 이름을 고치면 `questions` 표의 문항 5개를 모두 고쳐야 할까요? 그 까닭은?

<details>
<summary>답 보기</summary>

```python
print(db.execute("""select difficulty, count(*) from questions group by difficulty
  order by case difficulty when 'low' then 1 when 'mid' then 2 else 3 end""").fetchall())
# [('low', 2), ('mid', 2), ('high', 1)]

print(db.execute("""select q.source_ref, u.name_ko from questions q
  join units u on u.unit_id = q.unit_id where q.figure_path is not null""").fetchall())
# [('q003', '삼각형의 작도')]

try:
    db.execute("insert into attempts values ('s3', 'demo', 'q999', 1)")
except sqlite3.IntegrityError as e:
    print("IntegrityError", e)
# IntegrityError FOREIGN KEY constraint failed

print(db.execute("""select student, count(*), sum(correct) from attempts
  group by student order by student""").fetchall())
# [('s1', 2, 1), ('s2', 3, 2)]
```

1. `order by difficulty` 만 쓰면 글자 순서(`high`, `low`, `mid`)가 됩니다. 원하는 순서는 `case` 로 정합니다. 실제 앱(PostgreSQL)은 `difficulty` 가 **열거형**(enum)이라 `order by difficulty` 만으로 정의한 순서(`low` → `mid` → `high`)가 됩니다.
2. `where … is not null`: null 은 `= null` 이 아니라 `is null`·`is not null` 로 비교합니다.
3. 외래 키 때문에 막힙니다. 없는 문항에 대한 풀이 기록이 쌓이지 않습니다(**참조 무결성**).
4. s1 은 2문항 중 1개, s2 는 3문항 중 2개를 맞혔습니다.
5. 아닙니다. 문항은 단원 **이름**이 아니라 **`unit_id`** 만 가지고 있으므로, `units` 표의 행 하나만 고치면 모든 문항에 반영됩니다. 같은 정보를 한 곳에만 두도록 표를 나누는 설계를 **정규화**라 합니다.

</details>

---

## 6. SQLite 와 PostgreSQL(Supabase) 차이

| 항목 | 이 실습(SQLite) | 실제 앱(PostgreSQL) |
|---|---|---|
| 설치 | 파이썬에 들어 있음, 파일 하나(여기선 메모리) | Supabase 서버 |
| 외래 키 검사 | `PRAGMA foreign_keys = ON` 을 직접 켜야 함 | 늘 켜져 있음 |
| JSON 칸 | `text` 에 JSON 글자 | `jsonb` 자료형 |
| 배열 칸 | 없음 | `text[]` |
| 정해진 값만 | `check (… in (…))` | `check` 또는 열거형 `create type … as enum` |
| 자동 번호 | `integer primary key` | `uuid default gen_random_uuid()` 등 |
| 읽고 쓰는 방법 | 파이썬 `sqlite3` 로 SQL 직접 | SQL Editor, 또는 웹 주소(PostgREST) |
| 누가 무엇을 볼지 | 없음 | 행 수준 보안(RLS) |

## 7. 수업에서 쓸 때 (선생님께)

| 차시 | 활동 | 확인할 것 |
|---|---|---|
| 1차시 (50분) | 1·2단계 실행, `broken.jsonl` 을 직접 고쳐 다시 실행 | 오류 메시지를 "기대한 것 / 온 것"으로 읽기 |
| 2차시 (50분) | 3·4단계 실행, 연습 문제 1~5 | 제약 조건 오류 4종을 규칙 이름과 짝짓기, 5번을 말로 설명하기 |

- 더 나아가: 08-1 에서 만든 Supabase 프로젝트의 **Table Editor** 에서 `units`·`questions` 표를 열어, 이 실습의 표와 같은 구조인지 비교해 보게 하세요. 학생 계정으로는 관리자 열쇠(Secret key)를 절대 주지 않습니다.
- 개념 정리와 용어표는 1권 15-9 의 7절에 있습니다.

## 다시 만들기 (저장소 관리자)

`downloads/data-basics/` 의 파일을 고친 뒤 압축을 다시 만듭니다.

```powershell
Set-Location D:\math20261127_wikidocs_handon
python tools\make_data_zip.py
```

```text
만들었어요: D:\math20261127_wikidocs_handon\downloads\data-basics.zip (9개 파일, 8 KB)
```
