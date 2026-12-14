"""3단계: 관계형 데이터베이스 — 표, 기본 키, 외래 키, 제약 조건, SQL.

Supabase 의 데이터베이스는 PostgreSQL 입니다. 여기서는 설치 없이 파이썬에 들어 있는 SQLite 로
같은 개념을 연습합니다(문법이 조금 다른 곳은 주석에 적었습니다).

  python step3_tables.py
"""
import json
import pathlib
import sqlite3

HERE = pathlib.Path(__file__).resolve().parent
db = sqlite3.connect(":memory:")            # 메모리 속 데이터베이스 (끝나면 사라짐)
db.execute("PRAGMA foreign_keys = ON")      # SQLite 는 외래 키 검사를 직접 켜야 함 (PostgreSQL 은 늘 켜져 있음)

print("1) 표 만들기 (CREATE TABLE)")
db.executescript("""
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
""")
print("   units · questions · attempts")

print("2) JSON·JSONL 을 표에 넣기 (INSERT)")
units = json.loads((HERE / "units.json").read_text(encoding="utf-8"))
db.executemany("insert into units values (:unit_id, :name_ko, :sort_order)", units)
rows = [json.loads(line) for line in open(HERE / "questions_sample.jsonl", encoding="utf-8") if line.strip()]
for q in rows:
    q["choices"] = json.dumps(q["choices"], ensure_ascii=False)     # 목록은 JSON 글자로 한 칸에
db.executemany("""insert into questions values
  (:source, :source_ref, :unit_id, :difficulty, :qtype, :stem_md, :choices, :answer, :figure_path)""", rows)
db.executemany("insert into attempts values (?, 'demo', ?, ?)",
               [("s1", "q001", 1), ("s1", "q003", 0), ("s2", "q003", 1), ("s2", "q004", 0), ("s2", "q005", 1)])
print("   단원", db.execute("select count(*) from units").fetchone()[0],
      "/ 문항", db.execute("select count(*) from questions").fetchone()[0],
      "/ 풀이 기록", db.execute("select count(*) from attempts").fetchone()[0])

print("3) 골라 보기 (SELECT … WHERE … ORDER BY)")
for r in db.execute("select source_ref, difficulty, answer from questions where unit_id = 'M23' order by source_ref"):
    print("  ", r)

print("4) 표 잇기 (JOIN) + 묶어 세기 (GROUP BY)")
sql = """
select u.name_ko, count(a.student) as tries, coalesce(sum(a.correct), 0) as right
from units u
left join questions q on q.unit_id = u.unit_id
left join attempts a on a.source = q.source and a.source_ref = q.source_ref
group by u.unit_id
order by u.sort_order
"""
for r in db.execute(sql):
    print(f"   {r[0]:<10} 시도 {r[1]} · 정답 {r[2]}")

print("5) 제약 조건이 막아 주는 실수")
mistakes = [
    ("같은 문항을 또 넣기", "insert into questions (source, source_ref, unit_id, qtype, stem_md, answer) values ('demo','q001','M21','short_answer','?','1')"),
    ("없는 단원 M99", "insert into questions (source, source_ref, unit_id, qtype, stem_md, answer) values ('demo','q900','M99','short_answer','?','1')"),
    ("난이도 'easy'", "insert into questions (source, source_ref, unit_id, difficulty, qtype, stem_md, answer) values ('demo','q901','M21','easy','short_answer','?','1')"),
    ("정답 비우기", "insert into questions (source, source_ref, unit_id, qtype, stem_md) values ('demo','q902','M21','short_answer','?')"),
]
for name, stmt in mistakes:
    try:
        db.execute(stmt)
    except sqlite3.IntegrityError as e:
        print(f"   {name:<14} -> 막힘: {e}")

print("6) 있으면 고치고 없으면 넣기 (UPSERT: INSERT … ON CONFLICT)")
db.execute("""insert into questions (source, source_ref, unit_id, difficulty, qtype, stem_md, answer)
              values ('demo', 'q004', 'M23', 'mid', 'short_answer', '(고친 문제)', '5')
              on conflict (source, source_ref) do update set difficulty = excluded.difficulty""")
print("   q004 난이도:", db.execute("select difficulty from questions where source_ref = 'q004'").fetchone()[0],
      "/ 문항 수:", db.execute("select count(*) from questions").fetchone()[0])

print("7) 표 -> JSON (앱이 Supabase 에서 받는 모양)")
db.row_factory = sqlite3.Row
row = db.execute("select source_ref, unit_id, choices from questions where source_ref = 'q003'").fetchone()
item = dict(row)
item["choices"] = json.loads(item["choices"])
print("  ", json.dumps([item], ensure_ascii=False))
