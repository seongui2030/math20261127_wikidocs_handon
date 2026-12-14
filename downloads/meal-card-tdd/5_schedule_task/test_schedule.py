"""학교 연간 일정 정리 — 주어진 예시 테스트 8개 (인터넷 없이 시험).

Given(이런 나이스 행이 오면) - When(classify / merge 를 부르면) - Then(이렇게 나와야 한다)
이 파일 아래쪽 '# ---- 여기부터 내가 쓴 테스트' 에 규칙표의 나머지 규칙을 테스트로 더합니다.
"""
import json
import pathlib
import unittest

import schedule as S

HERE = pathlib.Path(__file__).resolve().parent


def row(ymd, name, sb="해당없음", grades="123"):
    """테스트용 나이스 행 만들기. grades='12' 이면 1·2학년만 해당."""
    r = {"SCHUL_CRSE_SC_NM": "고등학교", "AA_YMD": ymd, "EVENT_NM": name, "SBTR_DD_SC_NM": sb}
    for i, f in enumerate(S.GRADE_FLAGS, start=1):
        r[f] = "Y" if str(i) in grades else "N"
    return r


def sample_rows():
    data = json.loads((HERE / "samples" / "schedule_sample.json").read_text(encoding="utf-8"))
    return data["SchoolSchedule"][1]["row"]


class TestClassify(unittest.TestCase):
    def test_public_holiday_is_holiday(self):
        # Given 공휴일로 표시된 3·1절  When 분류  Then holiday
        self.assertEqual(S.classify(row("20260301", "3·1절", "공휴일")), "holiday")

    def test_saturday_off_is_skipped(self):
        # Given 토요휴업일(원래 주말)  Then 넣지 않음(None)
        self.assertIsNone(S.classify(row("20260307", "토요휴업일", "휴업일")))

    def test_some_grades_only_is_info(self):
        # Given 1·2학년만 하는 진단검사  Then 표시만(info) — 앱은 학교 전체 기준
        self.assertEqual(S.classify(row("20260312", "기초학력진단검사(1,2학년)", grades="12")), "info")

    def test_vacation_but_not_closing_ceremony(self):
        # Given 여름방학(휴업일) / 여름방학식(수업하는 날)
        self.assertEqual(S.classify(row("20260721", "여름방학", "휴업일")), "vacation")
        self.assertEqual(S.classify(row("20260720", "여름방학식")), "info")

    def test_exam_words(self):
        # Given 이름에 '고사' 가 든 수업일 행사  Then exam
        self.assertEqual(S.classify(row("20260427", "1학기 중간고사")), "exam")


class TestMerge(unittest.TestCase):
    def test_one_line_per_day_strongest_kind_wins(self):
        # Given 같은 날 '체육대회'(info) 와 '재량휴업일'(holiday)  Then holiday 하나, 이름은 ' · ' 로 이어 붙임
        got = S.merge([row("20260514", "체육대회"), row("20260514", "재량휴업일", "휴업일")])
        self.assertEqual(got, [{"exception_date": "2026-05-14", "kind": "holiday", "title": "체육대회 · 재량휴업일"}])

    def test_bad_date_is_skipped(self):
        # Given 있을 수 없는 날짜  Then 건너뜀 (프로그램이 멈추지 않음)
        self.assertEqual(S.merge([row("2027-02-30", "잘못된 날짜"), row("20270230", "2월 30일")]), [])

    def test_sample_file_is_sorted_and_one_per_day(self):
        got = S.merge(sample_rows())
        days = [r["exception_date"] for r in got]
        self.assertEqual(days, sorted(set(days)))          # 날짜순, 겹침 없음
        self.assertNotIn("2026-03-07", days)                # 토요휴업일은 없음


# ---- 여기부터 내가 쓴 테스트 (규칙표의 나머지 규칙: 최소 5개) ----


if __name__ == "__main__":
    unittest.main()
