"""예시 학교 응답(samples/schedule_sample.json)을 내 schedule.py 로 정리해 보여 줍니다.

  python show.py
"""
import json
import pathlib

import schedule as S

KO = {"holiday": "휴일", "vacation": "방학", "exam": "시험", "info": "표시만", None: "(넣지 않음)"}

rows = json.loads((pathlib.Path(__file__).resolve().parent / "samples" / "schedule_sample.json")
                  .read_text(encoding="utf-8"))["SchoolSchedule"][1]["row"]

print("1) 행마다 classify")
for r in rows:
    print(f"  {r['AA_YMD']:<11} {r['SBTR_DD_SC_NM']:<5} {KO[S.classify(r)]:<8} {r['EVENT_NM']}")

print("\n2) merge (하루 한 줄)")
for d in S.merge(rows):
    print(f"  {d['exception_date']}  {KO[d['kind']]:<4} {d['title']}")
