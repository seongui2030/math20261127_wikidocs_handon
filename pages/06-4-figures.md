## 06-4. 그림 문항 실습: 22_aihub_b_figures.py

04는 그림이 있어야 풀리는 문항을 B 등급으로 따로 두었습니다(06-2). 좌표평면 위의 점, 평행선과 각처럼 **그림 없이는 문제가 성립하지 않는** 문항입니다. 라벨에는 그림이 글자로 들어 있지 않고 "좌표평면 위에 … 점 P 가 표시된 그림"이라는 설명과 그림의 위치(상자 좌표)만 있습니다. `scripts/22_aihub_b_figures.py` 는 원천 그림에서 **그 상자 부분만 잘라** 문항에 붙입니다. 같은 김에 21과 같은 보정 규칙을 적용하고, 쓸 수 없는 문항은 뺍니다.

### 이 장에서 배울 것

- 22 실행과 결과 읽기 (남김 16 · 뺌 4)
- 원천 그림 아래쪽의 정답이 보이지 않게, 그림 상자만 자르기
- `--raw` · `--fig-dir` · `--units` 의 뜻
- 그림 파일 이름과 앱이 그림을 찾는 방법

### 따라 하기

```powershell
python scripts\22_aihub_b_figures.py --src practice_data\norm\aihub_B.jsonl --out practice_data\norm\aihub_B_sel.jsonl --ov practice_data\none.jsonl --units M17,M22 --raw "practice_data\aihub_sample\3.개방데이터\1.데이터" --fig-dir practice_data\figures
```

| 옵션 | 뜻 |
|---|---|
| `--src` | 04의 B 등급 파일 |
| `--out` | 결과 파일. 같은 폴더에 빠진 문항 목록 `aihub_B_sel_excluded.jsonl` 도 생김 |
| `--ov` | 손 보정 파일(06-3과 같은 형식). 없는 이름이면 건너뜀 |
| `--units` | 처리할 단원. 쉼표로 이어 씀. `all` 이면 모든 단원 |
| `--raw` | **원천 그림 zip이 있는 `1.데이터` 폴더.** 이 아래의 `Training\01.원천데이터\TS_*.zip` 등에서 PNG를 꺼냄 |
| `--fig-dir` | 잘라 낸 그림을 저장할 폴더 |

`--raw` 는 라벨 폴더가 아니라 **원천** 쪽을 가리킨다는 점에 주의합니다. 22는 B 문항의 `source_meta.zip`(예: `TL_05…객관식.zip`)에서 `TL_` 을 `TS_` 로 바꿔 원천 zip을 찾고, `json` 이름의 `.json` 을 `.png` 로 바꿔 그림을 꺼냅니다(06-1의 짝 규칙).

### 화면·결과

```
남김 16 / 뺌 4 -> practice_data\norm\aihub_B_sel.jsonl
보정·제외: {'R2_answer_label': 0, 'kept': 16, 'excluded': 4, 'R6_stem_number': 4}
빠진 사유: {'해설 없음': 4}
  M17: 하 4 중 2 상 2
  M22: 하 4 중 2 상 2
```

- **남김 16**: M17·M22 그림 문항 각 10개 중 8개씩.
- **뺌 4 (해설 없음)**: 그림 문항의 결함 3 자리(순서 3·13)에는 해설을 넣지 않았습니다(06-1). A 문항은 해설이 없어도 남겼지만(06-3), **그림 문항은 해설이 없으면 뺍니다.** 그림을 보고 푸는 문제는 틀렸을 때 해설 없이 혼자 이해하기 어렵기 때문입니다.
- **R6 4**: 결함 7 자리의 `03 다음 좌표평면 위의 점 P 의 좌표는?` 에서 원본 번호 `03` 을 지웠습니다. 21과 같은 규칙을 그대로 가져다 씁니다.

`practice_data\figures\` 에는 그림 16장이 생깁니다.

```
m1_000042_1.png  m1_000046_1.png  m1_000048_1.png … m1_000080_1.png
```

이름은 `학년 코드_문항 번호_그림 순서.png` 입니다. 문항 하나에 그림 상자가 둘이면 `_1`, `_2` 가 생깁니다.

#### 원천 그림과 잘라 낸 그림

| 원천 그림 (TS zip 안의 PNG) | 잘라 낸 그림 (`figures\m1_000042_1.png`) |
|---|---|
| ![원천: 좌표평면](../assets/06-raw-m17.png) | ![잘라 낸 그림: 좌표평면](../assets/06-fig-m17.png) |
| ![원천: 평행선](../assets/06-raw-m22.png) | ![잘라 낸 그림: 평행선](../assets/06-fig-m22.png) |

원천 그림 아래쪽에는 빨간 글씨로 **정답 ②** 와 풀이가 찍혀 있습니다. 잘라 낸 그림에는 그림 상자 부분만 있습니다. 지문과 보기는 이미 글자로 있으므로(`stem_md`, `choices`) 그림에서 다시 보여 줄 필요가 없습니다. 학생 화면에는 지문과 보기는 글자로, 그림은 잘라 낸 그림 칸에 따로 나옵니다.

#### 결과 문항 한 줄에 더해지는 것

```json
{
 "source_ref": "EX_중등_1_000042", "unit_id": "M17", "qtype": "multiple_choice",
 "stem_md": "다음 좌표평면 위의 점 P 의 좌표는?",
 "choices": ["① $(2, 3)$", "② $(2, -3)$", "③ $(-2, -3)$", "④ $(-2, 3)$", "⑤ $(-3, 2)$"],
 "answer": "2",
 "figure_description": "좌표평면 위에 눈금이 그려져 있고 한 점 P 가 표시된 그림",
 "figure_path": "aihub/b/m1_000042_1.png",
 "figure_paths": ["aihub/b/m1_000042_1.png"],
 "source_meta": { "tier": "B", "figure_boxes": [{"class": "문항(이미지)", "bbox": [40.0, 72.0, 340.0, 372.0], ...}],
                  "show_item_image": false, ... }
}
```

- `figure_path` 는 `aihub/b/파일 이름` 입니다. 앱은 이 경로를 **운영에서는 Supabase Storage의 `figures` 버킷**에서, 내 PC나 체험 모드에서는 **로컬 폴더**에서 찾습니다. 체험 모드는 `aihub/b/` 를 `practice_data\figures\` 로 연결해 둡니다(`app/demo.py`).
- `show_item_image: false` 는 "원천 그림을 통째로 보여 주지 말 것"이라는 표시입니다. 풀이 화면(`app/main.py`)은 잘라 낸 그림(`figure_paths`)이 없고 이 값이 참일 때만 원본 문항 그림 전체를 보여 줍니다.
- `figure_description` 은 라벨에 있던 그림 설명을 그대로 옮긴 것입니다. 그림 파일이 없어도 어떤 그림이 필요한 문항인지 글자로 알 수 있습니다.

### 핵심 코드: 빼기 순서와 그림 자르기 (scripts/22_aihub_b_figures.py)

```python
SKIP_FLAGS = {"choices_are_figures": "보기가 그림", "mc_without_choices": "객관식인데 보기 없음",
              "multi_answer": "답 여러 개", "solution_missing": "해설 없음", "solution_broken": "해설 깨짐"}
...
        why = o.get("exclude")                                          # ① 손 보정의 exclude
        boxes = m.get("figure_boxes") or []
        if not why:
            why = next((skip[f] for f in m.get("flags", []) if f in skip), None)     # ② 04가 남긴 표시
        if not why and (not boxes or any(b.get("class") != "문항(이미지)" for b in boxes)):
            why = "그림 상자가 문제 쪽이 아님(정답·보기 그림)" if boxes else "그림 상자 없음"   # ③ 상자 확인
        if not why and not o.get("include"):
            why = apply_rules(r, o, cnt, a.strict)                      # ④ 21과 같은 규칙 R1~R6
        ...
        if why:
            excluded.append({"source_ref": r["source_ref"], "unit_id": r["unit_id"], "reason": why})
            continue
```

```python
        # 그림 자르기 (좌표가 이미지 밖·거꾸로·너무 작으면 뺌)
        z = open_zip((m.get("zip") or "").replace("TL_", "TS_").replace("VL_", "VS_"), zips)
        im = Image.open(io.BytesIO(z.read((m.get("json") or "").replace(".json", ".png")))).convert("RGB")
        crops, pad = [], 4
        for b in boxes:
            x1, y1, x2, y2 = b["bbox"]
            box = (max(0, int(x1) - pad), max(0, int(y1) - pad), min(im.width, int(x2) + pad), min(im.height, int(y2) + pad))
            if box[2] - box[0] < 20 or box[3] - box[1] < 20:
                break
            crops.append(box)
        ...
        for k, box in enumerate(crops, 1):
            name = fig_name(r, k)
            im.crop(box).save(FIG_DIR / name)
            paths.append(f"aihub/b/{name}")
```

**핵심 설명**

- **빼는 이유를 하나라도 찾으면 거기서 멈춥니다.** 순서는 ① 사람이 뺀 것 ② 04가 남긴 표시(해설 없음, 보기가 그림 등) ③ 그림 상자가 문제 쪽인지 ④ 보정 규칙입니다. 빠진 문항은 사유와 함께 `aihub_B_sel_excluded.jsonl` 에 남습니다.
- **③이 정답 유출을 막는 두 번째 장치입니다.** 라벨의 그림 상자가 `문항(이미지)` 가 아니라 `정답(이미지)`·`해설(이미지)` 이면 그 그림에는 정답이 들어 있을 수 있습니다. 그런 문항은 자르지 않고 뺍니다.
- **`bbox` 는 `[왼쪽, 위, 오른쪽, 아래]` 픽셀 좌표**입니다. 상자보다 4픽셀(`pad`)씩 넓게 잘라 선 끝이 잘리지 않게 합니다. `max(0, …)`, `min(im.width, …)` 는 그림 밖으로 나가지 않게 막습니다. 자른 결과가 20픽셀보다 작으면 좌표가 잘못된 것으로 보고 뺍니다.
- **원본 zip은 읽기만 합니다.** 압축을 풀지 않고 zip 안의 PNG를 메모리에서 바로 엽니다. 실제 AI Hub 원천 zip은 수십 GB라서 풀어 두면 디스크를 많이 차지합니다.
- 기본 단원(`UNITS`)은 실제 데이터에서 A 문항만으로는 카드가 비던 단원들입니다(`M17,M22,M23,…`). 예시 데이터에는 M17·M22만 있으므로 `--units M17,M22` 로 줍니다. 초등은 `--units all --strict` 로 씁니다(1권 07-5).

### 직접 해 보기

1. `practice_data\figures\` 의 그림을 몇 장 열어, 아래쪽에 정답이나 풀이가 남아 있지 않은지 확인합니다.
2. `practice_data\norm\aihub_B_sel_excluded.jsonl` 을 열어 빠진 4문항의 번호를 확인합니다. 그중 하나(`EX_중등_1_000044`)에 손 보정 파일(06-3 형식)로 `solution_md` 를 적고 22를 `--ov` 로 다시 실행해 봅니다. 남김이 **16 그대로**입니다. 22는 04가 남긴 `solution_missing` 표시를 손 보정보다 먼저(② 단계) 보기 때문입니다. 지금의 22는 해설 없는 그림 문항을 손 보정으로 살릴 수 없습니다. 손 보정에 `solution_md` 가 있으면 ② 단계의 '해설 없음'을 건너뛰도록 고치는 것은 앞으로의 개선 거리입니다.
3. `--units M17` 로 실행해 M17만 처리되는 것을 확인합니다. 실행이 끝나면 위의 원래 명령으로 다시 실행해 결과를 되돌려 둡니다(체험 모드가 M17·M22 결과를 함께 씁니다).

### 1권에서 더 보기

- 1권 05-3 그림 문항(B) 고르기와 그림 자르기: 22_aihub_b_figures.py
- 1권 09-3 그림 불러오기: images.py (로컬 폴더와 Storage)
- 1권 15-1 그림이 안 나옴: Storage 400 오류
