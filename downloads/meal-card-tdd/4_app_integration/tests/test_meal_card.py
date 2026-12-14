"""4단계 — 실제 앱(math-ai-tutor-2022)의 세 화면에 점심 카드가 붙는지 (BDD 시나리오)

  Given 오늘 점심 카드가 있을 때   When 학생 /me · 교사 /teacher · 관리자 /admin 을 열면   Then 제목(h1) 바로 아래에 카드가 보인다
  Given 급식이 없는 날(빈 카드)    When /me 를 열면                                       Then 카드 자리에 아무것도 없다
  Given 카드가 있어도              When 다른 화면(/me/stuck)을 열면                       Then 카드가 붙지 않는다

인터넷에 접속하지 않도록 dashboards.MEAL.today_card 를 가짜(mock)로 바꿔 끼워 시험합니다.
"""
import unittest
from unittest import mock

from app import dashboards
from tests.test_dashboards import FakeStore, call, cookie_for, make_app, run

CARD = '<div class="card meal">🍱 오늘 점심 테스트</div>'
ADMIN = cookie_for("a1", "admin", "admin.example@gmail.com")


class TestMealCard(unittest.TestCase):
    def setUp(self):
        self.app = make_app(FakeStore())

    def page(self, path, cookies, card):
        with mock.patch.object(dashboards.MEAL, "today_card", return_value=card) as m:
            r = run(call(self.app, path, cookies=cookies))
        return r, m

    def test_card_on_three_pages(self):
        for path, ck in (("/me", cookie_for("s1", "student")), ("/teacher", cookie_for("t1", "teacher")), ("/admin", ADMIN)):
            r, m = self.page(path, ck, CARD)
            self.assertEqual(r["status"], 200, path)
            self.assertIn(CARD, r["text"], path)
            self.assertLess(r["text"].index("</h1>"), r["text"].index(CARD), path)     # 제목 바로 아래
            m.assert_called_once()

    def test_no_card_when_empty(self):
        r, _ = self.page("/me", cookie_for("s1", "student"), "")
        self.assertEqual(r["status"], 200)
        self.assertNotIn("오늘 점심", r["text"])

    def test_not_on_other_pages(self):
        r, _ = self.page("/me/stuck", cookie_for("s1", "student"), CARD)
        self.assertNotIn(CARD, r["text"])


if __name__ == "__main__":
    unittest.main()
