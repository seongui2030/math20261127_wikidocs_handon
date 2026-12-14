"""downloads/data-basics/ 폴더를 downloads/data-basics.zip 으로 묶습니다 (10-10 실습용).

  python tools/make_data_zip.py

- __pycache__, *.pyc, my_questions.jsonl(실행하면 생기는 파일)은 넣지 않습니다.
- 압축 안 맨 위 폴더 이름은 data-basics 입니다.
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "downloads" / "data-basics"
OUT = ROOT / "downloads" / "data-basics.zip"
SKIP = {"my_questions.jsonl"}

n = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name not in SKIP:
            z.write(p, "data-basics/" + p.relative_to(SRC).as_posix())
            n += 1
print(f"만들었어요: {OUT} ({n}개 파일, {OUT.stat().st_size // 1024} KB)")
