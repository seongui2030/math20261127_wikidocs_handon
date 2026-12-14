"""학교 연간 일정(나이스 학사일정) 정리 — 평가 과제용 빈 틀.

할 일: 아래 두 함수를 README.md 의 '규칙표'대로 완성합니다.
       테스트를 먼저 쓰고(test_schedule.py 에 더하기) → 빨강 확인 → 코드 → 초록 순서로 합니다.

  classify(row) -> "holiday" | "vacation" | "exam" | "info" | None
  merge(rows)   -> [{"exception_date": "2026-03-01", "kind": "holiday", "title": "3·1절"}, ...]  날짜순, 하루 한 줄

인터넷에 접속하지 않습니다. 나이스 응답은 samples/schedule_sample.json (가짜 학교) 을 씁니다.
"""
from __future__ import annotations

# 한 날짜에 일정이 여러 개일 때 남길 구분의 순서 (숫자가 클수록 강함)
RANK = {"vacation": 4, "holiday": 3, "exam": 2, "info": 1}

# 학년별 행사 표시 칸 (고등학교는 앞의 3개만 봄)
GRADE_FLAGS = ("ONE_GRADE_EVENT_YN", "TW_GRADE_EVENT_YN", "THREE_GRADE_EVENT_YN")


def classify(row: dict) -> str | None:
    """나이스 학사일정 한 행 -> 구분. 넣지 않을 행이면 None."""
    raise NotImplementedError("README.md 의 규칙표를 보고 만들어 보세요")


def merge(rows: list[dict]) -> list[dict]:
    """나이스 행 목록 -> 하루 한 줄 목록(날짜순). 잘못된 날짜·None 구분은 건너뜀."""
    raise NotImplementedError("README.md 의 규칙표를 보고 만들어 보세요")
