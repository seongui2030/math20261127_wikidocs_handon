Supabase 는 PostgreSQL 데이터베이스에 로그인·파일 저장소·웹 API 를 붙여 주는 서비스입니다. 무료 요금제로 한 학교를 충분히 운영할 수 있습니다. 이 쪽에서는 프로젝트를 만들고, 앱이 쓰는 표를 SQL 11개로 만듭니다.

## 이 장에서 배울 것

- 프로젝트 만들기와 키 3개(주소·publishable·secret)
- SQL 001~011 을 순서대로 실행하기
- 표가 제대로 생겼는지 확인하기
- 학생 정보를 보호하는 방법(RLS, service_role)

## 1. 프로젝트 만들기

| 순서 | 누를 곳 |
|---|---|
| 1 | supabase.com 가입(구글 계정으로 가능) → **New project** |
| 2 | 이름: 예) `math-tutor-우리학교` |
| 3 | Database Password: 비밀번호 관리자로 만들어 저장(앱은 쓰지 않지만 잃어버리면 곤란) |
| 4 | Region: **Northeast Asia (Seoul)** |
| 5 | **Create new project** → 1~2분 기다림 |

### 키 세 개

**Project Settings → API Keys**(메뉴 이름은 사이트 개편에 따라 조금 다를 수 있음)에서 확인해 비밀번호 관리자에 저장합니다.

| 이름 | 모양 | 공개해도 되나 | 앱의 환경변수 |
|---|---|---|---|
| 프로젝트 주소 | `https://〈프로젝트〉.supabase.co` | 됨 | `SUPABASE_URL` |
| publishable 키 | `sb_publishable_…` | 됨(로그인 시작에만 씀) | `SUPABASE_PUBLISHABLE_KEY` |
| **secret 키** | `sb_secret_…` | **절대 안 됨** | `SUPABASE_SERVICE_KEY` |

secret 키는 DB 의 모든 표를 읽고 쓸 수 있는 열쇠입니다. 학생 명단과 풀이 기록이 다 열리므로 화면 공유나 스크린숏에도 나오지 않게 합니다. 잘못 노출되면 같은 화면에서 키를 새로 만들고 앞의 키를 지웁니다.

## 2. SQL 001~011 실행

Supabase 왼쪽 메뉴 **SQL Editor** → **New query** 에 `db\` 폴더의 파일 내용을 통째로 붙여 넣고 **Run** 합니다. **번호 순서대로 11개 모두** 실행합니다.

```powershell
Get-ChildItem db\*.sql | Select-Object Name, @{n='줄';e={(Get-Content $_.FullName -Encoding utf8).Count}}
```

| 파일 | 줄 | 만드는 것 |
|---|---|---|
| `001_schema.sql` | 414 | 문항(`questions`)·단원·영역·학급·프로필 표, 공통 함수 |
| `002_seed_units.sql` | 404 | 단원 125개(고등 42·중학교 35·초등 48)와 영역·선수 단원 |
| `003_roster.sql` | 101 | 허용 명단(`allowed_users`), 로그인 때 역할·학급 자동 배정 |
| `004_records.sql` | 39 | 풀이 기록(`answer_log`) |
| `005_ebsi_search.sql` | 77 | 추가 열(그림 여러 장 `figure_paths` 등)과 글자 검색. **그림 문항 적재에 필요** |
| `006_ebsi_embedding.sql` | 73 | 벡터 검색 준비(pgvector) |
| `007_mentoring.sql` | 46 | 멘토 신청·학급 멘토 연결 스위치·배웠어요 기록 |
| `008_question_reports.sql` | 46 | 문항 오류 신고·임시 숨김 |
| `009_year_rollover.sql` | 127 | 학교 설정·학년도 전환(익명 통계·파기) |
| `010_calendar_network.sql` | 30 | 학사 일정 구분(시험·방학·휴일·행사), 교사 외부 접속 허락 |
| `011_calendar_info.sql` | 16 | 학사 일정에 '표시만'(`info`) 구분 추가. 나이스 학사일정 불러오기(10-9)에 필요 |

- `-Encoding utf8` 을 빼면 윈도 PowerShell 5.1 이 파일을 CP949 로 읽어 한글이 많은 007~010 의 줄 수가 1~2줄씩 적게 나옵니다. 파일이 잘못된 것은 아닙니다.
- 모든 파일은 **여러 번 실행해도 안전**하게 만들어져 있습니다(`create table if not exists`, `create or replace function`). 중간에 오류가 나면 메시지를 복사해 두고, 앞 번호를 실행했는지부터 확인합니다.
- 007·008 을 빼먹어도 앱은 돌아갑니다. 다만 멘토 기능과 신고 버튼이 보이지 않습니다. 3장 협동학습과 9장 운영을 쓰려면 꼭 실행합니다.
- 010 을 빼먹으면 관리자 화면 '📅 학사 일정' 과 '🏫 접속 제한' 이 "010 SQL 을 실행해 주세요" 라고 알려 줍니다. 풀이·통계는 그대로 돌아갑니다.
- 011 을 빼먹으면 나이스에서 불러온 '표시만' 일정(수업하는 날의 행사)을 저장할 때 "저장하지 못했어요" 가 나옵니다. 010 다음에 실행합니다.
- 002 는 `configs/curriculum_units.yaml` 에서 자동으로 만든 파일입니다. 직접 고치지 않습니다(1권 06-3).

### 002 의 끝: 스스로 점검하는 SQL

002 는 맨 끝에서 단원 수를 스스로 세어 보고, 틀리면 오류를 냅니다.

```sql
-- 적재 결과 점검
do $$ begin
  if (select count(*) from units) <> 125 then
    raise exception 'units 개수가 125개가 아닙니다';
  end if;
  if (select count(*) from units where level = 'high') <> 42 then
    raise exception '고등 단원이 42개가 아닙니다';
  end if;
  if (select count(*) from units where level = 'middle') <> 35 then
    raise exception '중학교 단원이 35개가 아닙니다';
  end if;
  …
end $$;
```

**Run** 뒤 결과 칸에 오류 없이 `Success` 가 나오면 점검까지 통과한 것입니다.

## 3. 핵심 코드: 명단에 없으면 가입 거절 (003)

003 은 이 앱 보안의 중심입니다. 구글 로그인으로 Supabase 에 계정이 처음 생기는 순간 실행되는 **트리거**를 겁니다.

```sql
-- 구글 로그인으로 auth.users 가 새로 생길 때: 명단에 있어야만 통과
create or replace function handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
declare r allowed_users;
begin
  select * into r from allowed_users where email = lower(new.email) and active;
  if not found then
    raise exception 'not_allowed: 허용 명단에 없는 계정입니다.';
  end if;
  insert into profiles (id, email, name, role)
  values (
    new.id, lower(new.email),
    coalesce(r.name, new.raw_user_meta_data ->> 'full_name', new.raw_user_meta_data ->> 'name'),
    r.role
  )
  on conflict (id) do nothing;
  perform apply_roster_row(new.id, r);
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function handle_new_user();
```

코드 설명

- `auth.users` 는 Supabase 가 관리하는 로그인 계정 표입니다. 처음 로그인한 사람이 생기면(`after insert`) `handle_new_user()` 가 돌아갑니다.
- 명단(`allowed_users`)에서 이메일을 찾지 못하거나 `active` 가 거짓이면 `raise exception` 으로 **가입 자체를 취소**합니다. 명단에 없는 사람은 계정조차 생기지 않습니다.
- 명단에 있으면 `profiles` 에 이름과 역할(학생·교사·관리자)을 넣습니다. 이름은 명단의 이름을 먼저 쓰고, 없을 때만 구글 이름을 씁니다.
- `apply_roster_row` 는 학생이면 학급 구성원으로, 교사면 그 반 담임으로 넣습니다. 담임 화면(4장)에 반 학생이 보이는 것은 이 함수 덕분입니다.

## 4. 학생 정보는 누가 읽나: RLS 와 service_role

001 의 머리말에 이 앱의 보안 원칙이 적혀 있습니다.

```sql
-- 보안 원칙
--  * 학생 브라우저/패드는 Supabase 에 직접 접속하지 않습니다.
--    Gradio 서버(HF Space)만 service_role 키로 접속합니다. (키는 HF Secrets 에만 보관)
--  * 그래도 만일을 대비해 모든 테이블에 RLS 를 켜고, 정답/해설이 든
--    questions 는 service_role 외에는 읽을 수 없게 둡니다.
```

- **RLS(Row Level Security)** 를 켜고 정책을 만들지 않으면, publishable 키로는 그 표를 한 줄도 읽을 수 없습니다. 명단·풀이 기록·멘토·신고 표가 모두 이렇게 되어 있습니다(003·004·007·008 머리말).
- 학생 휴대폰은 우리 앱 서버하고만 통신하고, 서버가 secret 키로 DB 를 읽습니다. 정답과 해설은 학생이 답을 낸 뒤에 서버가 골라서 보여 줍니다.
- 그래서 secret 키는 **서버(내 PC 의 PowerShell 창, Space 의 Secrets)에만** 있어야 합니다.

## 5. 확인

**Table Editor** 에서 표 목록을 봅니다. 아래 표들이 보이면 됩니다.

```
areas · units · unit_areas · unit_prerequisites · profiles · classes · class_members · questions …
allowed_users · answer_log · mentor_optin · class_settings · mentoring_log
question_issue_reports · question_flags · school_settings · item_stats_archive · admin_audit
```

SQL Editor 에서 숫자로 확인할 수도 있습니다.

```sql
select level, count(*) from units group by level order by level;
-- elementary 48 / high 42 / middle 35
select count(*) from questions;      -- 0 (문항은 08-5 에서 넣음)
select count(*) from allowed_users;  -- 0 (명단은 08-2 에서 넣음)
```

## 실습

1. SQL 003 을 한 번 더 실행해 보고, 오류 없이 끝나는지 확인하세요("여러 번 실행해도 안전").
2. `001_schema.sql` 에서 `questions` 표의 `check (status <> 'published' or (...))` 부분을 찾아 읽어 보세요. 학생에게 공개하려면 어떤 조건이 필요한지 08-5 에서 다시 다룹니다.

## 1권에서 더 보기

- 1권 12-1 Supabase SQL 001~011 실행하기
- 1권 06-3 단원 시드 SQL 만들기: gen_seed_units.py
