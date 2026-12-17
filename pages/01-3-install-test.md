압축을 풀었으면 앱이 쓰는 파이썬 패키지를 설치하고, **자체 테스트**로 준비가 끝났는지 확인합니다. 자체 테스트는 앱의 기능 하나하나가 제대로 동작하는지 자동으로 시험하는 코드입니다. 마지막 줄에 `OK` 가 나오면, 이 PC 에서 이 책의 실습을 모두 할 수 있다는 뜻입니다.

## 이 장에서 배울 것

- 가상환경(.venv)을 만들어 이 실습 전용으로 패키지 설치하기
- `requirements.txt` 와 추가 도구(pillow·pdfplumber) 설치
- 자체 테스트 실행과 결과 읽기 (`[조회 실패]` 같은 줄은 정상)
- PowerShell 에서 한글이 깨질 때

## 따라 하기

### 1단계. 가상환경 만들기 (권장)

가상환경은 **이 실습만 쓰는 패키지 상자**입니다. 이것 없이 설치하면 PC 전체의 파이썬 패키지 버전이 바뀌어, 다른 수업이나 프로젝트에서 쓰던 프로그램이 달라질 수 있습니다. 필자도 연수 화면을 시험하다 가상환경 없이 설치해 PC 의 gradio 버전이 바뀌는 일을 겪었습니다.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

줄 맨 앞에 `(.venv)` 가 붙으면 성공입니다.

```
(.venv) PS D:\연수\math-ai-tutor-2022>
```

`Activate.ps1` 에서 "이 시스템에서 스크립트를 실행할 수 없으므로…" 오류가 나면, 내 계정에 한해 스크립트 실행을 허용한 뒤 다시 켭니다.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.\.venv\Scripts\Activate.ps1
```

VS Code 에서는 `Ctrl+Shift+P` → **Python: Select Interpreter** → `.venv` 를 고르면, 다음부터 새 터미널을 열 때 자동으로 켜집니다. `.venv` 폴더는 `.gitignore` 에 들어 있어 GitHub 에 올라가지 않습니다.

### 2단계. 패키지 설치

```powershell
python -m pip install --upgrade pip   # 옛 pip 는 한글 주석 때문에 설치가 멈춤 (아래 설명)
pip install -r requirements.txt
pip install pillow pdfplumber
```

첫 줄은 pip 자신을 최신으로 바꿉니다. 이 줄이 없으면 Python 3.12.1 에 딸려 오는 pip 23.2.1 이 한국어 Windows 에서 다음 오류를 내고 **아무것도 설치하지 않습니다**.

```text
UnicodeDecodeError: 'cp949' codec can't decode byte 0xec in position 2: illegal multibyte sequence
decoding with 'cp949' codec failed
```

`requirements.txt` 첫 줄의 한글 주석이 UTF-8 로 저장되어 있는데, 옛 pip 는 이 파일을 Windows 기본 인코딩(cp949)으로 읽기 때문입니다. 새 pip(26.3.1 에서 확인)는 같은 파일을 문제없이 읽습니다. 이 오류를 보고도 그대로 넘어가면 3단계 테스트가 `Ran 152 tests … FAILED (failures=1, errors=20)` 처럼 끝납니다. 이때는 위 세 줄을 다시 실행하세요.

### 3단계. 자체 테스트

```powershell
python -m unittest discover -s tests
```

## 화면·결과

설치의 마지막 줄 (처음 설치하는 PC 기준, 이미 있는 패키지는 목록에서 빠짐):

```
Successfully installed PyYAML-6.0.4 brotli-1.2.1 fastapi-0.165.0 gradio-6.32.0 gradio-client-2.7.2 … starlette-1.10.0 uvicorn-0.54.0
```

테스트는 10~20초 걸립니다. 마지막 두 줄:

```
Ran 491 tests in 11.542s

OK
```

**이 두 줄만 보면 됩니다.** `OK` 면 준비 끝입니다. 테스트 수는 판에 따라 조금 다를 수 있습니다.

중간에 이런 줄들이 섞여 나옵니다. **모두 정상입니다.**

```
[조회 실패] 표=mentoring_log 상태=500 코드=None 내용=None
[로그인 거절] 사유=not_allowed 접속주소=None
[그림 실패] aihub/b/a.png: OSError 일시적인 네트워크 오류 | 주소 https://example.test/…
[알림 실패] 오류 신고 메일을 보내지 못했어요. …
[기록 실패] answer_log 저장에 실패했어요. db/004_records.sql 을 실행했는지 확인하세요.
ResourceWarning: Unclosed file …
```

| 줄 | 왜 나오나 |
|---|---|
| `[조회 실패]`, `[기록 실패]` | DB 가 고장 난 상황을 **일부러 만들어** 앱이 멈추지 않는지 시험 |
| `[로그인 거절]` | 명단에 없는 계정 등으로 로그인을 시도해 거절되는지 시험 |
| `[그림 실패]`, `[알림 실패]` | 그림 서버·메일 서버가 응답하지 않는 상황을 시험 |
| `ResourceWarning` | 일부 테스트가 끝날 때 임시 파일을 닫지 않았다는 경고(결과에는 영향 없음) |

실패가 있으면 마지막 줄이 `FAILED (failures=…, errors=…)` 로 나오고, 위쪽에 `FAIL:` 또는 `ERROR:` 로 시작하는 구획이 생깁니다.

## 핵심 코드

### requirements.txt

```text
# 수학 AI 튜터 — 내 PC 에서 시험한 버전으로 고정 (허깅페이스 Docker 가 이 파일로 설치합니다)
gradio==6.32.0
fastapi==0.165.0
starlette==1.10.0
uvicorn==0.54.0
PyYAML==6.0.4
sympy==1.14.0
```

| 패키지 | 쓰임 |
|---|---|
| gradio | 학생 풀이 화면(카드·입력칸·수식 표시) |
| fastapi, starlette, uvicorn | 로그인·대시보드 경로를 처리하는 웹 서버 |
| PyYAML | 단원 체계 파일 `configs/curriculum_units.yaml` 읽기 |
| sympy | 주관식 답이 수학적으로 같은지 비교 (예: $2\sqrt{3}$ 과 $\sqrt{12}$) |

`pillow`(그림 자르기·예시 그림 만들기)와 `pdfplumber`(1권 14장 EBSi PDF)는 서버에 필요 없으므로 이 파일에 넣지 않고 따로 설치합니다.

### 테스트 하나 들여다보기

`tests/test_engine.py` 의 채점 테스트입니다.

```python
    def test_single_choice(self):
        q = mc("a", ans="3")
        for r in (3, "3", "\u2462", " 3 "):
            self.assertTrue(grade(q, r), r)
        for r in (2, "", None, "1,3", "10", "6", [3, 1]):
            self.assertFalse(grade(q, r), r)

    def test_short_answer_equivalences(self):
        q = {"qtype": "short_answer", "answer": "\\frac{1}{2}", "accepted_answers": []}
        for r in ("1/2", "0.5", "$\\frac{1}{2}$", " 0.50 ", "\\dfrac{1}{2}", "x=1/2", "２/４"):
            self.assertTrue(grade(q, r), r)
        for r in ("1/3", "", "2", "0.51"):
            self.assertFalse(grade(q, r), r)
```

## 핵심 설명

- **테스트는 "이렇게 동작해야 한다"를 코드로 적은 약속**입니다. 정답이 ③ 인 객관식에 학생이 `3`, ③, ` 3 `(앞뒤 공백) 중 무엇을 내도 정답이고, `2` 나 빈칸은 오답이어야 한다는 약속입니다. 주관식 정답이 $\frac{1}{2}$ 이면 `1/2`, `0.5`, `x=1/2`, 전각 숫자 `２/４` 까지 정답으로 봅니다.
- 이 앱은 **기능을 고칠 때 테스트를 먼저 쓰는 규칙**(저장소의 `AGENTS.md`)을 따랐습니다. 그래서 491개 테스트가 앱의 거의 모든 동작을 지킵니다. 여러분이 나중에 코드를 고친 뒤 이 명령을 다시 돌리면, 무엇을 망가뜨렸는지 바로 알 수 있습니다.
- 테스트는 **인터넷·DB·계정 없이** 돕니다. 진짜 Supabase 대신 가짜 저장소를 쓰기 때문입니다. 그래서 연수장 와이파이가 약해도 결과가 같습니다.

### PowerShell 에서 한글이 깨질 때

Windows PowerShell 5.1 은 BOM(파일 맨 앞의 보이지 않는 표시)이 없는 UTF-8 `.ps1` 파일을 옛 한글 인코딩으로 읽어 泥댄뿕 紐⑤뱶 처럼 깨진 글자를 보여 줍니다. 압축파일의 `scripts\demo.ps1` 은 BOM 을 넣어 두었고, 테스트가 이것을 지킵니다.

```python
    def test_demo_ps1_has_utf8_bom(self):
        # Windows PowerShell 5.1 은 BOM 없는 UTF-8 .ps1 을 cp949 로 읽어 한글 안내가 깨진다 (12-09 연수 시험에서 발견)
        self.assertTrue((ROOT / "scripts" / "demo.ps1").read_bytes().startswith(b"\xef\xbb\xbf"))
```

직접 만든 `.ps1` 에서 한글이 깨지면, VS Code 오른쪽 아래의 `UTF-8` 을 눌러 **인코딩하여 저장 → UTF-8 with BOM** 으로 다시 저장합니다.

## 직접 해 보기

1. 테스트 파일 하나만 자세히 돌려 봅니다. 테스트 이름과 `ok` 가 한 줄씩 나옵니다.

```powershell
python -m unittest tests.test_engine -v
```

2. `tests\test_engine.py` 의 `test_single_choice` 에서 `"\u2462"` 을 `"\u2463"` 로 바꾸고 다시 돌려 보면 `FAIL:` 이 어떻게 보이는지 확인할 수 있습니다. 확인한 뒤에는 꼭 원래대로 되돌립니다(`Ctrl+Z` 후 저장).

## 1권에서 더 보기

- 1권 01-2 개발 도구 설치(가상환경), 08-1 결정형 채점, 11-3 unittest 로 자체 테스트
