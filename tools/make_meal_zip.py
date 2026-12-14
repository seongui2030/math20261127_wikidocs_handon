"""downloads/meal-card-tdd/ 폴더를 downloads/meal-card-tdd.zip 으로 묶습니다 (10-8 실습용).

  python tools/make_meal_zip.py

- __pycache__, *.pyc, preview.html(실행하면 생기는 파일)은 넣지 않습니다.
- 압축 안 맨 위 폴더 이름은 meal-card-tdd 입니다(Expand-Archive 로 풀면 폴더가 한 번만 생김).
- 파일 이름은 UTF-8 로 기록됩니다(한글 이름이 있어도 Expand-Archive 에서 깨지지 않음).
- 인증키·실제 학교 코드가 들어가지 않았는지 간단히 검사합니다.
"""
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "downloads" / "meal-card-tdd"
OUT = ROOT / "downloads" / "meal-card-tdd.zip"
SKIP_DIRS = {"__pycache__"}
SKIP_FILES = {"preview.html"}
# 예시 값(X00:0000000)이 아닌 '영문1+숫자2 : 숫자7' 학교 코드, KEY= 뒤의 실제 키를 찾아 막음
SUSPECT = [re.compile(r"\b(?!X00)[A-Z]\d{2}[:'\", ]+\s*'?(?!0000000)\d{7}\b"), re.compile(r"KEY=[A-Za-z0-9]{16,}")]


def files():
    for p in sorted(SRC.rglob("*")):
        if p.is_file() and not (set(p.relative_to(SRC).parts) & SKIP_DIRS) and p.name not in SKIP_FILES \
                and p.suffix != ".pyc":
            yield p


def main():
    bad = []
    for p in files():
        if p.suffix in {".py", ".md", ".json"}:
            text = p.read_text(encoding="utf-8")
            bad += [f"{p.relative_to(SRC)}: {m.group(0)}" for rx in SUSPECT for m in rx.finditer(text)]
    if bad:
        print("[중단] 실제 학교 코드나 키로 보이는 값:", *bad, sep="\n  ")
        sys.exit(1)
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files():
            z.write(p, "meal-card-tdd/" + p.relative_to(SRC).as_posix())
            n += 1
    print(f"만들었어요: {OUT} ({n}개 파일, {OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
