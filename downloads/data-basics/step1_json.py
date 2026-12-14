"""1단계: JSON — 글자로 쓴 데이터 한 덩어리.

  python step1_json.py
"""
import json

# 단원 하나를 JSON 텍스트로 (실제 앱의 units 표 한 줄과 같은 내용)
text = '{"unit_id": "M23", "name_ko": "삼각형의 작도", "keywords": ["작도", "삼각형"], "pilot": true, "sort_order": 23, "memo": null}'

data = json.loads(text)                     # JSON 텍스트 -> 파이썬 값 (역직렬화)
print("1) json.loads 결과의 종류:", type(data).__name__)
print("   이름:", data["name_ko"], "/ 첫 키워드:", data["keywords"][0], "/ 시범:", data["pilot"], "/ 메모:", data["memo"])

print("2) JSON 값의 종류 -> 파이썬 종류")
for key, value in data.items():
    print(f"   {key:<10} {type(value).__name__}")

print("3) 다시 JSON 텍스트로 (직렬화)")
print("  ", json.dumps(data, ensure_ascii=False))
print("   ensure_ascii 를 빼면:", json.dumps({"name_ko": "작도"}))

print("4) 자주 하는 실수")
for bad in ["{'unit_id': 'M23'}",            # 작은따옴표
            '{"unit_id": "M23",}',            # 끝에 쉼표
            '{"unit_id": M23}']:              # 문자열인데 따옴표 없음
    try:
        json.loads(bad)
    except json.JSONDecodeError as e:
        print(f"   {bad:<22} -> {e.msg} (위치 {e.pos})")
