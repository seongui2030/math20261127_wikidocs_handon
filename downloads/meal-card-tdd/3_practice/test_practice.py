"""3단계 연습 — 새 요구사항 두 개를 TDD 로 더해 보기.

처음에는 이 파일의 테스트가 실패(빨강)합니다. meal.py 를 고쳐서 모두 통과(초록)시키세요.
test_meal.py(원래 기능)도 계속 통과해야 합니다 → 회귀 테스트.

  과제 1. 석식(저녁)도 보여 주기      meal_code="3" 이면 저녁, 기본값은 지금처럼 점심("2")
  과제 2. 내 알레르기 경고            mine={2} 처럼 내 알레르기 번호를 주면, 그 번호가 든 메뉴 앞에 ⚠️

실행:  python -m unittest -v
"""
import unittest
from datetime import date
from unittest import mock

import meal as M

DAY = date(2026, 12, 1)
LUNCH = {"MMEAL_SC_CODE": "2", "DDISH_NM": "쌀밥m <br/>흑당버블라떼m (2)", "CAL_INFO": "837.7 Kcal"}
DINNER = {"MMEAL_SC_CODE": "3", "DDISH_NM": "카레라이스m (2.5.6.10)<br/>배추김치(완) (9)", "CAL_INFO": "790.1 Kcal"}
BOTH = {"mealServiceDietInfo": [{"head": [{"list_total_count": 2}]}, {"row": [LUNCH, DINNER]}]}


class Task1Dinner(unittest.TestCase):
    """Given 점심·저녁이 모두 있는 날 / When 저녁(3)을 고르면 / Then 저녁 메뉴와 '오늘 저녁' 제목이 나온다"""

    def test_url_asks_for_dinner(self):
        self.assertIn("MMEAL_SC_CODE=3", M.api_url(("X00", "0000000"), DAY, "", meal_code="3"))
        self.assertIn("MMEAL_SC_CODE=2", M.api_url(("X00", "0000000"), DAY, ""))          # 기본값은 그대로 점심

    def test_parse_picks_dinner_row(self):
        self.assertEqual([d["name"] for d in M.parse_meal(BOTH, meal_code="3")["dishes"]], ["카레라이스", "배추김치(완)"])
        self.assertEqual([d["name"] for d in M.parse_meal(BOTH)["dishes"]], ["쌀밥", "흑당버블라떼"])

    def test_dinner_card_title(self):
        with mock.patch.dict("os.environ", {"MEAL_SCHOOL": "X00:0000000"}):
            h = M.today_card(DAY, fetch=lambda u: BOTH, cache=M.MealCache(), meal_code="3")
        self.assertIn("🌙 오늘 저녁", h)
        self.assertIn("카레라이스", h)
        self.assertNotIn("흑당버블라떼", h)

    def test_lunch_and_dinner_cached_separately(self):
        cache, calls = M.MealCache(), []
        fetch = lambda u: (calls.append(u), BOTH)[1]
        a = cache.get(("X00", "0000000"), DAY, "", fetch, now=0, meal_code="2")
        b = cache.get(("X00", "0000000"), DAY, "", fetch, now=0, meal_code="3")
        self.assertNotEqual(a, b)
        self.assertEqual(len(calls), 2)


class Task2MyAllergy(unittest.TestCase):
    """Given 우유(2) 알레르기가 있는 학생 / When 카드를 보면 / Then 우유가 든 메뉴 앞에 ⚠️ 와 안내 줄이 나온다"""

    MEAL = {"dishes": [{"name": "쌀밥", "allergens": []}, {"name": "흑당버블라떼", "allergens": [2]}], "kcal": ""}

    def test_warning_mark(self):
        h = M.card_html(self.MEAL, DAY, mine={2})
        self.assertIn("⚠️흑당버블라떼", h)
        self.assertNotIn("⚠️쌀밥", h)
        self.assertIn("내 알레르기(우유)가 든 메뉴: 흑당버블라떼", h)

    def test_no_warning_without_mine(self):
        h = M.card_html(self.MEAL, DAY)
        self.assertNotIn("⚠️", h)

    def test_today_card_passes_mine(self):
        with mock.patch.dict("os.environ", {"MEAL_SCHOOL": "X00:0000000"}):
            h = M.today_card(DAY, fetch=lambda u: BOTH, cache=M.MealCache(), mine={2})
        self.assertIn("⚠️흑당버블라떼", h)


if __name__ == "__main__":
    unittest.main()
