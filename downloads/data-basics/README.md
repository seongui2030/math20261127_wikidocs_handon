# data-basics — JSON·JSONL, 관계형 데이터베이스, Storage 손으로 해 보기

「수학 비서 2권」 10-10 실습 파일입니다(개념 설명은 「수학 비서 1권」 15-9).
추가 설치 없이 Python 3.10 이상만 있으면 됩니다. 인터넷·Supabase 계정도 필요 없습니다.

| 파일 | 내용 |
|---|---|
| `step1_json.py` | JSON 텍스트 ↔ 파이썬 값, 값의 종류 6가지, 자주 하는 실수 3가지 |
| `step2_jsonl.py` | JSONL 한 줄씩 읽기, 고장 난 줄 건너뛰기, 한 줄 덧붙이기 |
| `step3_tables.py` | 표·기본 키·외래 키·CHECK·NOT NULL, SELECT·JOIN·GROUP BY, UPSERT (SQLite 로 연습) |
| `step4_storage.py` | 버킷·경로·공개 주소, 경로가 틀리면 생기는 일 |
| `units.json` | 단원 3개 (JSON 배열) |
| `questions_sample.jsonl` | 예시 문항 5개 (실제 앱 문항 파일과 같은 형식, 내용은 예시) |
| `broken.jsonl` | 일부러 고장 낸 줄이 든 파일 |
| `storage/figures/demo/q003_1.png` | 'figures' 버킷 대신 쓰는 폴더 속 그림 |

## 실행 (PowerShell)

```powershell
Expand-Archive -Path "$HOME\Downloads\data-basics.zip" -DestinationPath D:\실습 -Force
Set-Location D:\실습\data-basics
$env:PYTHONIOENCODING = "utf-8"
python step1_json.py
python step2_jsonl.py
python step3_tables.py
python step4_storage.py
```

`step2_jsonl.py` 는 `my_questions.jsonl` 을 새로 만듭니다(지워도 됩니다).
