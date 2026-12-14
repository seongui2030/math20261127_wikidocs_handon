"""4단계: Storage — 그림 파일은 버킷에, 데이터베이스에는 경로만.

여기서는 storage/ 폴더를 Supabase Storage 대신 씁니다. storage/figures 가 'figures' 버킷입니다.

  python step4_storage.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BUCKET_DIR = HERE / "storage" / "figures"                     # 버킷 = 맨 위 폴더
PROJECT = "https://<프로젝트>.supabase.co"                     # 실제 주소는 Supabase 설정에서
BASE_URL = PROJECT + "/storage/v1/object/public/figures"       # 앱의 FIGURE_BASE_URL 과 같은 모양


def public_url(path):
    """공개 버킷의 객체 주소 = 기본 주소 + / + 경로."""
    return BASE_URL.rstrip("/") + "/" + path.strip().lstrip("/")


rows = [json.loads(line) for line in open(HERE / "questions_sample.jsonl", encoding="utf-8") if line.strip()]
print("1) 그림이 있는 문항")
for q in rows:
    if q["figure_path"]:
        local = BUCKET_DIR / q["figure_path"]
        print(f"   {q['source_ref']}  경로(figure_path): {q['figure_path']}")
        print(f"         버킷 안에 있나: {local.exists()} ({local.stat().st_size if local.exists() else 0}바이트)")
        print(f"         공개 주소: {public_url(q['figure_path'])}")

print("2) 경로가 틀리면")
wrong = "demo/q003_1.PNG"                                     # 대소문자 하나 다름
print(f"   내 PC 에서 {wrong} 있나: {(BUCKET_DIR / wrong).exists()}  <- Windows 폴더는 대소문자를 구분하지 않음")
print("   Supabase Storage 는 대소문자를 구분하므로, 같은 경로가 실제 서비스에서는 '없는 객체' 오류(그림이 안 나옴)")

print("3) 데이터베이스에 그림을 통째로 넣지 않는 까닭")
size = (BUCKET_DIR / "demo/q003_1.png").stat().st_size
print(f"   이 그림 {size}바이트 vs 경로 글자 {len('demo/q003_1.png'.encode())}바이트")
