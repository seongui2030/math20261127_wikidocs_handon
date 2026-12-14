"""2단계: JSONL — 한 줄에 JSON 하나. 문항 파일(aihub_A_fixed.jsonl 등)이 이 형식입니다.

  python step2_jsonl.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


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


print("1) 문항 파일 한 줄씩 읽기")
rows = [q for _, q in read_jsonl(HERE / "questions_sample.jsonl")]
print(f"   {len(rows)}문항")
for q in rows:
    print(f"   {q['source_ref']}  {q['unit_id']}  {q['difficulty']:<4}  그림: {q['figure_path']}")

print("2) 고장 난 줄이 섞인 파일")
good = [q for _, q in read_jsonl(HERE / "broken.jsonl") if q is not None]
print(f"   읽은 문항 {len(good)}개 (고장 난 줄만 빠지고 나머지는 읽음)")

print("3) 파일 전체를 JSON 하나로 읽으면?")
try:
    json.loads((HERE / "questions_sample.jsonl").read_text(encoding="utf-8"))
except json.JSONDecodeError as e:
    print(f"   오류: {e.msg} (줄 {e.lineno}) -> JSONL 은 파일 전체가 JSON 하나가 아니다")

print("4) 한 줄 덧붙이기 (앞의 줄은 다시 쓰지 않음)")
new = {"source": "demo", "source_ref": "q006", "unit_id": "M30", "difficulty": "mid",
       "qtype": "short_answer", "stem_md": "자료 $1, 3, 5, 7$ 의 평균은?", "choices": [], "answer": "4", "figure_path": None}
out = HERE / "my_questions.jsonl"
out.write_text((HERE / "questions_sample.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
with open(out, "a", encoding="utf-8") as f:
    f.write(json.dumps(new, ensure_ascii=False) + "\n")
print(f"   {out.name}: {sum(1 for _ in open(out, encoding='utf-8'))}줄")
