# schedule-assessment — 학교 연간 일정 바이브 코딩 평가 자료 (교사용)

「수학 비서 2권」 10-9 의 선생님용 자료입니다. 학생 과제는 `../meal-card-tdd.zip` 의 `5_schedule_task` 에 있습니다.

| 파일 | 서식 | 내용 |
|---|---|---|
| `01_교육과정_학교연간일정바이브코딩` (.html/.pdf) | 인정 교과서(교육과정) | 성격(필요한 까닭)·목표, 내용 체계, 성취기준·해설·적용 시 고려 사항, 교수·학습, 평가 |
| `02_교사질문예시_명료화와성찰` | 같은 서식 | 질문 원칙, TDD 단계별 명료화·성찰 질문과 기대 응답·오개념 신호, 개념 이해 확인 질문(상·중·하), 관찰 기록 |
| `03_수행평가_이원목적분류표_채점기준` | 논술(서술)형 수행과제 | 1쪽 수행평가 표(평가기준·평가방법·평가요소·배점 100·유의사항 ①~⑬), 이원목적분류표, 논술형 3문항, 채점 방법, 채점 기준표, 체크리스트 |
| `04_교사연수_과정안내서` | 교사 연수 과정안내서 | 과정 개요, 세부 시간표 15차시(2일), 교육 장소(빈칸), 기타 안내, 이수 기준, 문의처(빈칸) |
| `teacher/schedule_solution.py` | — | 교사용 풀이 한 가지 (학생에게 주지 않음) |
| `teacher/test_hidden.py` | — | 채점용 숨은 테스트 13개(R1~R9, M1~M4) |
| `teacher/schedule_sample.json` | — | 예시 학교 20행(학생 과제의 samples 와 같음) |

- 고쳐 쓰기: HTML 을 메모장·VS Code 로 열어 ○○ 부분(학교·연수원·문의처)을 채운 뒤, Edge 로 열어 인쇄 → PDF 로 저장합니다.
- 한 번에 PDF 다시 만들기(PowerShell, 이 폴더에서):

```powershell
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
Get-ChildItem 0*.html | ForEach-Object {
  & $edge --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$($_.DirectoryName)\$($_.BaseName).pdf" $_.FullName
}
```

- 숨은 테스트 확인: `Set-Location teacher; python -m unittest test_hidden` → `Ran 13 tests … OK`
- **teacher 폴더는 공개 저장소에 올리지 않습니다**(`.gitignore` 에 등록). 위키독스·GitHub 에서 이 자료를 받은 선생님은 teacher 폴더가 없으므로, 저자에게 메일로 요청하면 교사인지 확인한 뒤 보내 드립니다(또는 2권 10-9 의 '채점 방법'과 규칙표로 직접 만드세요).
