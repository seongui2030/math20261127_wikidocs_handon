## 04-3. 학생 상세와 상담 메모

학급 표에서 학생 이름을 누르면 그 학생 한 명의 화면이 열립니다. 달력으로 꾸준함을, 반복 오답과 단원 띠로 어디서 막혔는지를 보고, 이야기를 나눈 뒤 **상담 메모**를 남깁니다.

### 이 장에서 배울 것

- 학생 상세 화면의 다섯 부분
- 상담 메모 쓰기와 "다시 만날 날"
- 다시 만날 날이 학급 현황에 뜨는 흐름
- 메모를 다룰 때의 개인정보 원칙

### 따라 하기

1. **1학년 1반 담임** → 학생 표에서 **이솔서** 이름을 누릅니다.

![학생 상세](../assets/04-t-student.png)

2. 맨 아래 **📝 상담 메모**에 적습니다.
   - 사유: `정수와 유리수 반복 오답 3문항`
   - 내용: `쉬는 시간에 같은 반 멘토와 짝 활동을 하기로 함. 다음 주에 반복 오답 목록 다시 확인.`
   - 다시 만날 날: **오늘 날짜**
3. **저장**.

![상담 메모 저장](../assets/04-t-note.png)

4. 위쪽 **← 학급 현황**으로 돌아갑니다.

![오늘까지 다시 만날 학생](../assets/04-t-followup.png)

### 화면·결과

#### 학생 상세의 다섯 부분

| 부분 | 내용 |
|---|---|
| 연속 목표 달성 + 달력 | 날마다 띠 색과 푼 문제 수. ◀ 이전 달로 지난 기록을 봄 |
| 반복 오답 문항 | 문항 번호와 틀린 횟수 (최근 1년) |
| 🥋 단원 띠 | 학생 `내 기록`과 같은 표 + 멘토로 가르친 횟수 |
| 최근 풀이한 단원 | 단원별 푼 횟수·정답 (다시 풀기 포함) |
| 📝 상담 메모 | 메모 쓰기와 지난 메모 목록 |

#### 메모 저장 뒤

- 위에 **"상담 메모를 저장했어요."** 가 나오고, 메모 목록에 날짜·사유·내용·다시 만날 날이 한 줄 생깁니다.
- 학급 현황의 **📌 오늘까지 다시 만날 학생**에 `이솔서 — 정수와 유리수 반복 오답 3문항 (2026-12-09)` 이 더해졌습니다. 다시 만날 날이 **오늘이거나 지난** 메모가 여기 뜹니다.

### 핵심 코드

#### 메모 저장 (app/dashboards.py)

```python
    async def teacher_note(request: Request):
        user = user_of(request)
        if not user:
            return need_login()
        if user["role"] not in ("teacher", "admin") or not same_site(request):
            return forbidden(user)
        f = await form_of(request)
        sid = f.get("student_id", "")
        back = "/teacher/student?id=" + urllib.parse.quote(sid) + "&msg="

        def work():
            _c, students = teacher_scope(user)
            if not any(s["id"] == sid for s in students):
                return None
            reason = (f.get("reason") or "").strip()[:200]
            if not reason:
                return False
            fu = (f.get("follow_up_on") or "").strip() or None
            if fu:
                try:
                    date.fromisoformat(fu)
                except ValueError:
                    fu = None
            return store.add_note(sid, user["uid"], reason, (f.get("note") or "").strip()[:2000], fu)
```

#### 다시 만날 학생 찾기 (app/store.py)

```python
    def followups_due(self, student_ids: list[str], on_or_before: date) -> list:
        student_ids = [s for s in student_ids if not s.startswith("pending:")]
        if not student_ids:
            return []
        ids = ",".join(urllib.parse.quote(s) for s in student_ids)
        return self.get(f"counseling_notes?student_id=in.({ids})&follow_up_on=lte.{on_or_before.isoformat()}"
                        "&select=student_id,reason,follow_up_on&order=follow_up_on.asc&limit=200")
```

**핵심 설명**

- **자기 반 학생에게만** 메모를 쓸 수 있습니다(`teacher_scope`). 다른 반 학생 번호를 넣어 보내도 거절합니다.
- **사유는 꼭, 내용과 날짜는 선택**입니다. 사유는 200자, 내용은 2000자까지 저장합니다. 날짜 형식이 이상하면 날짜만 빼고 저장합니다.
- **"다시 만날 날 ≤ 오늘"인 메모**가 학급 현황에 뜹니다(`follow_up_on=lte.오늘`). 그래서 약속한 날을 놓쳐도 다음 날까지 계속 보입니다.
- 메모 표(`counseling_notes`)는 다른 표와 마찬가지로 **서버만 읽고 씁니다.** 학생은 자기에 대한 메모를 볼 수 없습니다.

### 메모를 쓸 때의 원칙

| 원칙 | 예 |
|---|---|
| 사실과 약속 위주로 | "3일 미접속 → 쉬는 시간에 2문제씩 풀기로 함" |
| 평가·추측은 피하기 | "게으름" 대신 "최근 1주 참여 1일" |
| 가정사·건강 같은 민감 정보는 적지 않기 | 필요하면 학교의 공식 상담 기록에 |
| 다시 만날 날을 정하기 | 1~2주 뒤. 약속이 흐지부지되지 않게 |

메모는 학년도 전환 때 다른 기록과 함께 정리됩니다(9-3).

### 직접 해 보기

1. 다른 학생에게 **다시 만날 날을 내일**로 메모를 남기고, 오늘 학급 현황에는 뜨지 않는 것을 확인합니다.
2. 학생 상세 달력에서 **◀ 이전 달**을 눌러 9~11월 가상 기록을 봅니다. 꾸준히 푼 학생과 띄엄띄엄 푼 학생의 달력을 비교해 봅니다.

### 1권에서 더 보기

- 1권 09-4 대시보드, 10장 로그인과 명단(권한), 13-2 학년도 전환
