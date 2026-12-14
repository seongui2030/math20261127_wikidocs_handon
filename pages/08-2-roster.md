## 08-2. 허용 명단 올리기

이 앱은 **명단에 있는 구글 계정만** 들어올 수 있습니다(08-1 의 003 트리거). 그래서 첫 로그인 전에 명단부터 올립니다. 이 쪽에서는 학생·교사 CSV 를 만들어 `08_import_roster.py` 로 검사하고 올립니다.

### 이 장에서 배울 것

- 학생·교사 CSV 형식
- `--dry-run` 으로 먼저 검사하기, 검사에 걸리는 것들
- 실제로 올리기와 `sync_roster`
- 처음에는 나 자신만 넣어 시험하기

### 1. CSV 두 개 만들기

엑셀에서 아래 머리글로 만들고 **파일 형식: CSV UTF-8(쉼표로 분리)** 으로 저장합니다.

```text
학생: name,grade,class,number,email      (학생 이메일은 gmail.com)
교사: name,grade,class,subject,email     (name 이 admin 인 행 = 관리자)
```

처음에는 **나 자신만** 넣어 시험합니다. 아래는 연수용으로 지어낸 계정입니다.

`data\roster\teachers.csv`

```text
name,grade,class,subject,email
admin,,,,trainee.admin@gmail.com
연수담임,1,1,수학,trainee.teacher01@gmail.com
```

`data\roster\students.csv`

```text
name,grade,class,number,email
연수학생일,1,1,1,trainee.student01@gmail.com
연수학생이,1,1,2,trainee.student02@gmail.com
```

- 관리자 행은 `name` 칸에 글자 그대로 `admin` 을 씁니다. 관리자는 학년·반을 비워 둡니다.
- 관리자 계정 하나와 시험용 학생 계정 하나만 있어도 됩니다. 구글 계정을 하나 더 만들어 시험용 학생으로 쓰면 학생 화면을 직접 볼 수 있습니다.
- `data\` 는 `.gitignore` 로 막혀 있습니다. 학생 이메일은 개인정보이므로 다른 곳에 두지 않습니다.

### 2. 먼저 검사(--dry-run)

```powershell
python scripts\08_import_roster.py --students data\roster\students.csv --teachers data\roster\teachers.csv --dry-run
```

검사만 하므로 Supabase 키가 없어도 됩니다. 일부러 틀린 행 두 줄(학교 메일 주소, 반에 글자)을 넣어 보면 이렇게 나옵니다.

```
읽음: 학생 2명, 교사 1명, 관리자 1명 / 학급 1개
[문제]
  - 학생 4행(연수학생삼): 이메일 형식 이상
  - 학생 5행(연수학생사): 학년·반·번호가 숫자가 아님
문제를 고친 뒤 다시 실행하세요. (아무것도 올리지 않았습니다)
```

틀린 행을 고치면 다음과 같습니다.

```
읽음: 학생 2명, 교사 1명, 관리자 1명 / 학급 1개
(미리보기: 검사만 했고 올리지 않았습니다)
```

- **문제가 하나라도 있으면 한 줄도 올리지 않습니다.** 반쯤 올라간 명단이 생기지 않게 하려는 것입니다.
- 문제 목록에는 행 번호와 이름만 나오고 **이메일은 나오지 않습니다.** 화면을 다른 사람과 함께 봐도 됩니다.

#### 검사 규칙 (app/roster.py)

명단 검사는 관리자 화면의 명단 업로드(9장 학년도 전환)와 같은 함수를 씁니다.

```python
EMAIL_RE = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9\-]+(\.[a-z0-9\-]+)+$")

def build(students, teachers, year):
    """CSV 행 -> allowed_users 행 목록, 문제 목록."""
    out, problems = [], []
    for i, r in enumerate(students, 2):
        email = (r.get("email") or "").strip().lower()
        name = (r.get("name") or "").strip()
        if not EMAIL_RE.match(email) or not email.endswith("@gmail.com"):
            problems.append(f"학생 {i}행({name}): 이메일 형식 이상")
            continue
        try:
            out.append({"email": email, "name": name, "role": "student", "school_year": year,
                        "grade": to_int(r.get("grade")), "class_no": to_int(r.get("class")),
                        "student_no": to_int(r.get("number")), "subject": None})
        except ValueError:
            problems.append(f"학생 {i}행({name}): 학년·반·번호가 숫자가 아님")
    for i, r in enumerate(teachers, 2):
        …
        role = "admin" if name.lower() == "admin" else "teacher"
    …
    if dup:
        problems.append(f"이메일이 겹치는 사람: {', '.join(dup)}")
    return out, problems
```

코드 설명

- `enumerate(students, 2)` 는 행 번호를 2부터 셉니다. 엑셀에서 1행이 머리글이므로 화면의 행 번호와 엑셀의 행 번호가 같아집니다.
- 이메일은 `.lower()` 로 소문자로 맞춥니다. DB 표도 `check (email = lower(email))` 로 소문자만 받습니다(003).
- **학생 이메일은 `@gmail.com` 만** 받습니다. 학생은 개인 구글 계정으로 로그인하기 때문입니다. 교사 이메일은 형식만 봅니다.
- 이름이 `admin` 인 교사 행은 관리자가 됩니다. 관리자가 한 명도 없으면 스크립트가 올리지 않습니다(`관리자(name 이 admin 인 행)가 없습니다`).
- 같은 이메일이 두 번 나오면 문제로 잡습니다.

#### 이런 오류도 납니다

| 증상 | 원인 | 해결 |
|---|---|---|
| `UnicodeDecodeError: 'utf-8' codec can't decode …` | 엑셀 기본 **"CSV(쉼표로 분리)"** 로 저장(한글이 CP949) | **"CSV UTF-8"** 로 다시 저장 |
| 학년 4 이상인 행에서 DB 오류 | 명단 표가 학년을 1~3 으로만 받음(`check (grade between 1 and 3)`) | 중·고등학교 기준입니다. 초등학교에 쓰려면 SQL 을 고쳐야 합니다 |

관리자 화면의 명단 업로드는 CP949 로 저장한 파일도 읽습니다(`decode_csv`). 이 스크립트는 UTF-8 만 읽으니 주의하세요.

### 3. 실제로 올리기

08-1 에서 저장한 주소와 secret 키를 **이 창에만** 넣고, `--dry-run` 을 빼고 실행합니다.

```powershell
$env:SUPABASE_URL = "https://〈프로젝트〉.supabase.co"
$env:SUPABASE_SERVICE_KEY = "〈secret 키〉"
python scripts\08_import_roster.py --students data\roster\students.csv --teachers data\roster\teachers.csv
```

```
읽음: 학생 2명, 교사 1명, 관리자 1명 / 학급 1개
명단 3명 올림. 이미 가입한 사람 중 0명의 역할·학급을 명단대로 맞췄습니다.
```

올리는 부분의 코드입니다(`scripts/08_import_roster.py`).

```python
    if key.startswith("sb_publishable_"):
        sys.exit("publishable 키입니다. Secret key 또는 service_role 키가 필요합니다.")
    base = url + "/rest/v1"
    for i in range(0, len(rows), 100):
        call("POST", base + "/allowed_users?on_conflict=email", key, rows[i:i + 100],
             {"Prefer": "resolution=merge-duplicates,return=minimal"})
    n = call("POST", base + "/rpc/sync_roster", key, {})
```

코드 설명

- publishable 키를 잘못 넣으면 바로 멈춥니다. 명단 표는 RLS 로 막혀 있어 secret 키로만 쓸 수 있기 때문입니다(08-1).
- 100명씩 나누어 보냅니다. `on_conflict=email` + `merge-duplicates` 라서 **같은 이메일을 다시 올리면 새 줄이 생기지 않고 내용이 갱신**됩니다. 전학생이 오거나 반이 바뀌면 고친 CSV 를 다시 올리면 됩니다.
- 마지막의 `sync_roster` 는 **이미 로그인해 본 사람**의 역할·학급을 명단대로 다시 맞춥니다. 처음 올릴 때는 아직 아무도 로그인하지 않았으므로 0명입니다.
- 학년도는 기본 2026 입니다. 다른 해라면 `--year 2027` 처럼 줍니다.

Supabase → **Table Editor → allowed_users** 에 3줄이 생겼는지 확인합니다.

### 4. 전체 명단은 언제

나 자신과 시험용 학생으로 로그인(08-4)과 배포(08-6)까지 확인한 뒤에 전체 명단을 올립니다. 이렇게 하면 로그인 설정이 잘못되었을 때 학생들이 한꺼번에 "로그인할 수 없어요"를 보는 일을 막을 수 있습니다.

- 학년이 바뀌는 3월에는 관리자 화면의 **학년도 전환**에서 명단을 올립니다(9장 09-3).
- 졸업·전출 학생은 `allowed_users` 의 `active` 를 거짓으로 바꾸면 새로 로그인할 수 없습니다.

### 실습

1. 학생 CSV 에 같은 이메일을 두 줄 넣고 `--dry-run` 을 실행해, 어떤 문제가 나오는지 보세요.
2. 엑셀에서 같은 파일을 "CSV(쉼표로 분리)" 로 저장해 `--dry-run` 을 실행하고, 오류 메시지를 확인한 뒤 "CSV UTF-8" 로 다시 저장해 보세요.

### 1권에서 더 보기

- 1권 10-3 허용 명단 올리기
- 1권 13-2 학년도 전환
