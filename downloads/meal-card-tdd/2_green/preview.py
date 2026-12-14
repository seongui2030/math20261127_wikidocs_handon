"""오늘 점심 카드를 HTML 파일로 만들어 브라우저로 엽니다 (앱 없이 meal.py 만으로).

  python preview.py --offline                       인터넷 없이 samples/lunch_sample.json 으로
  python preview.py --school X00:0000000            우리 학교 오늘 점심 (나이스 API)
  python preview.py --school X00:0000000 --date 2026-12-01
  (선택) 인증키: $env:NEIS_KEY="발급받은키"

학교 코드 찾기: 나이스 교육정보 개방포털 '학교기본정보'에서 학교 이름으로 검색 →
  시도교육청코드(ATPT_OFCDC_SC_CODE, 예: 영문 1자+숫자 2자)와 행정표준코드(SD_SCHUL_CODE, 숫자 7자).
"""
import argparse
import json
import os
import pathlib
import webbrowser
from datetime import date, datetime

import meal

HERE = pathlib.Path(__file__).resolve().parent
CSS = ("body{font-family:system-ui,'Malgun Gothic',sans-serif;background:#f3f4f6;padding:24px;max-width:640px;margin:auto}"
       ".card{background:#fff;border-radius:16px;padding:16px 18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}"
       ".muted{color:#6b7280;font-size:14px}.meal{background:#fff8ed}.meal h2{margin:0 0 6px}.meal p{margin:4px 0}"
       ".meal summary{cursor:pointer;color:#6b7280;font-size:14px}.meal ul{margin:6px 0;padding-left:20px;font-size:14px}")


def main():
    ap = argparse.ArgumentParser(description="오늘 점심 카드 미리 보기")
    ap.add_argument("--offline", action="store_true", help="인터넷 없이 예시 응답 파일로")
    ap.add_argument("--school", default="X00:0000000", help="시도교육청코드:학교코드")
    ap.add_argument("--date", help="YYYY-MM-DD (비우면 오늘)")
    ap.add_argument("--out", default="preview.html")
    a = ap.parse_args()

    day = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else date.today()
    os.environ["MEAL_SCHOOL"] = a.school
    fetch = None
    if a.offline:
        sample = json.loads((HERE / "samples" / "lunch_sample.json").read_text(encoding="utf-8"))
        fetch = lambda url: sample                                  # 인터넷 대신 파일을 돌려줌 (테스트와 같은 방법)
        day = datetime.strptime(sample["mealServiceDietInfo"][1]["row"][0]["MLSV_YMD"], "%Y%m%d").date()

    card = meal.today_card(day, fetch=fetch, cache=meal.MealCache())
    if not card:
        print("카드가 비었어요: 급식이 없는 날이거나, 학교 코드가 틀렸거나, 인터넷 연결 문제예요. ([급식 실패] 줄을 보세요)")
        return
    out = HERE / a.out
    out.write_text('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>오늘 점심</title><style>' + CSS +
                   "</style></head><body>" + card + "</body></html>", encoding="utf-8")
    print("만들었어요:", out)
    webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()
