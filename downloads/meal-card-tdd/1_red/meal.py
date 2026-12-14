"""1단계(빨강) — 아직 아무것도 만들지 않은 상태.

함수 이름과 받는 값(매개변수)만 정해 두었습니다. 속은 비어 있어서 부르면 NotImplementedError 가 납니다.
test_meal.py 를 실행하면 테스트가 모두 실패(빨강)하는 것이 정상입니다.

TDD 순서:  ① 테스트를 먼저 쓴다 → ② 실행해서 '실패'를 눈으로 확인한다(지금 여기) → ③ 코드를 써서 통과시킨다(2_green)
"""
from datetime import date

RETRY_SECONDS = 600
ALLERGENS = {}              # 1~19번 알레르기 이름 — 2단계에서 채웁니다


def school_of(value):
    raise NotImplementedError("2단계에서 채워요: 'X00:0000000' -> ('X00', '0000000')")


def api_url(school, day: date, key: str = ""):
    raise NotImplementedError("2단계에서 채워요: 나이스 급식 API 주소 만들기")


def parse_dish(raw: str):
    raise NotImplementedError("2단계에서 채워요: '떡국m (1.5.6)' -> {'name': '떡국', 'allergens': [1, 5, 6]}")


def parse_meal(data):
    raise NotImplementedError("2단계에서 채워요: API 응답(JSON) -> 메뉴 목록과 열량")


def allergen_names(nums):
    raise NotImplementedError("2단계에서 채워요: [1, 5] -> '난류·대두'")


class MealCache:
    def get(self, school, day, key, fetch, now=None):
        raise NotImplementedError("2단계에서 채워요: 하루에 한 번만 받아 기억하기")


def card_html(meal, day):
    raise NotImplementedError("2단계에서 채워요: 화면에 붙일 카드 HTML")


def today_card(day, fetch=None, cache=None):
    raise NotImplementedError("2단계에서 채워요: 설정을 읽어 오늘 카드 만들기(실패하면 빈 문자열)")
