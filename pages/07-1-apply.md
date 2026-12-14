## 07-1. 이용 신청과 내려받기

지금까지는 AI Hub 와 구조가 같은 **예시 데이터**로 실습했습니다. 이 쪽에서는 진짜 AI Hub 데이터를 신청하고, AI Hub 가 제공하는 내려받기 도구 **aihubshell** 로 받아 압축을 푸는 방법을 따라 합니다.

### 이 장에서 배울 것

- AI Hub 에서 '수학 교과 문제 풀이과정 데이터'를 찾아가는 길
- 이용 신청과 이용 조건(재배포 금지)
- aihubshell 로 파일 목록 보기와 내려받기
- 내려받은 zip 을 확인하고 필요한 것만 압축 풀기

### 1. 데이터셋 찾아가기

| 순서 | 누를 곳 |
|---|---|
| 1 | https://aihub.or.kr 접속, 로그인 |
| 2 | 위쪽 메뉴 **AI 데이터찾기** |
| 3 | 분야 **교육** 선택 → **조회** |
| 4 | 목록에서 **"수학 교과 문제 풀이과정 데이터"** |
| 5 | 데이터 화면 아래쪽 **파일 목록(API다운로드)** |
| 6 | **AI허브 shell다운로드** → `aihubshell` 내려받기 |

```
aihub.or.kr > AI 데이터찾기 > 교육 > 조회 > "수학 교과 문제 풀이과정 데이터"
            > 파일 목록(API다운로드) > AI허브 shell다운로드 > aihubshell
```

- 사이트 개편으로 메뉴 이름이 조금 바뀔 수 있습니다. 데이터 이름으로 검색하면 찾을 수 있습니다.
- 데이터 화면에서 **다운로드(이용 신청)** 를 먼저 해야 합니다. 승인까지 며칠 걸릴 수 있으니 연수 전에 신청해 두세요.

#### 이용 조건

- 원본 데이터와 원본 글이 든 결과물(`*.jsonl`, 손 보정 파일)은 **공개 저장소에 올리지 않습니다.** 저장소의 `.gitignore` 가 막아 둡니다.
- 데이터로 만든 서비스에는 출처를 표시합니다. 정확한 문구는 데이터 화면의 이용 조건을 따릅니다.

### 2. aihubshell 준비

내려받은 `aihubshell` 은 **확장자가 없는 bash 스크립트**입니다(파일을 열어 보면 첫 줄이 `#!/bin/bash`). 이 책은 필자 PC 에 있던 `aihubshell version 25.09.19 v0.6` 을 기준으로 씁니다. Windows 에서는 Git 을 설치하면 함께 들어오는 **Git Bash** 에서 실행합니다(시작 메뉴 → Git Bash).

내려받을 폴더를 만들고 aihubshell 을 그곳에 둡니다.

```bash
mkdir -p /d/AIHub_Data
cp ~/Downloads/aihubshell /d/AIHub_Data/
cd /d/AIHub_Data
chmod +x aihubshell
./aihubshell -help          # 사용법 출력 (인터넷 필요)
```

- Git Bash 에서 `D:\AIHub_Data` 는 `/d/AIHub_Data` 로 씁니다.
- 브라우저가 같은 이름의 파일을 또 받으면 `aihubshell (1)` 처럼 이름이 바뀝니다. 그때는 `cp ~/Downloads/"aihubshell (1)" /d/AIHub_Data/aihubshell` 로 이름을 맞춥니다.

#### API 키

내려받기(`-mode d`)에는 AI Hub **API 키**가 필요합니다. AI Hub 에 로그인해 마이페이지에서 발급·확인합니다(화면 이름은 사이트 개편에 따라 다를 수 있음).

```bash
export AIHUB_APIKEY='〈API 키〉'      # 이 Git Bash 창에서만 유효. 파일·채팅·GitHub 에 적지 않기
```

aihubshell 은 `-aihubapikey 〈키〉` 를 주지 않으면 환경변수 `AIHUB_APIKEY` 를 읽습니다. 명령 줄에 키를 직접 쓰면 명령 기록에 남으므로 환경변수 방식을 권합니다.

### 3. 파일 목록 보기

```bash
./aihubshell -mode l | grep "수학 교과"     # 데이터셋 목록에서 이 데이터의 키(번호) 찾기
./aihubshell -mode l 71859                 # 파일 목록(트리)과 파일마다의 파일키 보기
```

- 이 책의 앱은 문항마다 출처를 `aihub-71859` 로 기록합니다. 첫 줄 출력에서 '수학 교과 문제 풀이과정 데이터'의 키가 `71859` 인지 **직접 확인**하세요. 다르면 아래 명령의 `71859` 를 확인한 번호로 바꿉니다.
- 두 번째 출력에는 `TL_05.중학교_1학년_01.객관식.zip` 같은 파일 이름 옆에 **파일키(번호)** 가 보입니다. 필요한 파일만 고를 때 이 번호를 씁니다.

### 4. 내려받기

```bash
mkdir -p /d/AIHub_Data/download
cd /d/AIHub_Data/download
../aihubshell -mode d -datasetkey 71859                          # 모든 파일 (약 870 MB)
../aihubshell -mode d -datasetkey 71859 -filekey 〈파일키,파일키〉   # 고른 파일만 (쉼표로 여러 개)
```

aihubshell 이 하는 일 (스크립트 코드 기준):

1. `download.tar` 로 받는다(중간에 끊기면 같은 명령으로 이어 받음, `curl -C -`).
2. `tar -xvf download.tar` 로 폴더 구조째 푼다.
3. 큰 파일을 나눈 조각(`*.part0`, `*.part1` …)을 찾아 **하나로 합친다**(조각 파일은 지움).
4. `download.tar` 를 지운다. 이미 `download.tar` 가 있으면 `download_날짜시각.tar` 로 옮겨 둔다.

#### 무엇을 받을까

| 하려는 일 | 필요한 파일 | 크기(어림) |
|---|---|---|
| 정규화·보정(04·21) | 라벨링데이터 `TL_*`, `VL_*` | 약 20 MB |
| 그림 문항(22) | 위 + 원천데이터 `TS_*`, `VS_*` | 약 850 MB 더 |
| 중·고등만 | 파일 이름 번호 `05~08` | |
| 초등만 | 파일 이름 번호 `01~04` | |

처음에는 **라벨링데이터만** 받아 04·21 을 돌려 보고, 그림 문항이 필요할 때 원천데이터를 받는 것을 권합니다.

#### 받은 뒤 폴더 모양

```
D:\AIHub_Data\download\
└─ 〈데이터 이름 폴더〉\3.개방데이터\1.데이터\
    ├─ Training\
    │   ├─ 01.원천데이터\    TS_05.중학교_1학년_01.객관식.zip …   (문항 이미지)
    │   └─ 02.라벨링데이터\  TL_05.중학교_1학년_01.객관식.zip …   (JSON)
    └─ Validation\
        ├─ 01.원천데이터\    VS_…
        └─ 02.라벨링데이터\  VL_…
```

- 웹 화면에서 내려받은 경우에는 파일 이름이 `….zip.part0` 일 수 있습니다. 조각이 하나뿐이면 그 자체로 완전한 zip 입니다. 이 책의 04·22 스크립트는 `.zip` 과 `.zip.part0` 을 모두 찾습니다(1권 03-2).
- 조각이 여러 개(`part0`, `part1` …)인데 합쳐지지 않았다면, PowerShell 에서 순서대로 이어 붙입니다.

```powershell
cmd /c copy /b "TS_07.중학교_3학년_01.객관식.zip.part0"+"TS_07.중학교_3학년_01.객관식.zip.part1" "TS_07.중학교_3학년_01.객관식.zip"
```

### 5. 압축 해제: 필요한 것만

**정규화(04)와 그림 자르기(22)는 zip 을 풀지 않고 안의 파일을 바로 읽습니다.** 전부 풀면 파일이 수십만 개가 되어 탐색기가 느려지므로, 눈으로 확인할 zip 하나만 풉니다.

받은 파일 수와 크기 확인:

```powershell
$D = "D:\AIHub_Data\download\〈데이터 이름 폴더〉\3.개방데이터\1.데이터"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "{0}개, {1:N0} MB" -f $_.Count, ($_.Sum / 1MB) }
```

zip 하나만 풀어 보기 (`Expand-Archive` 는 `.zip` 확장자만 받으므로 `.zip.part0` 이면 복사하며 이름을 바꿉니다):

```powershell
$src = Get-ChildItem "$D\Validation\01.원천데이터" -Filter "VS_05*객관식*" | Select-Object -First 1
Copy-Item $src.FullName "$env:TEMP\sample.zip"
Expand-Archive "$env:TEMP\sample.zip" -DestinationPath "D:\AIHub_Data\unzipped\VS_05_중1_객관식"
Remove-Item "$env:TEMP\sample.zip"
```

`D:\AIHub_Data\unzipped\VS_05_중1_객관식\` 에서 문항 이미지(PNG)를 열어 보면, 아래쪽에 정답·풀이가 찍혀 있는 것을 볼 수 있습니다. 22번이 그림 부분만 잘라 쓰는 이유입니다(06-4).

### 6. 다음 단계

받은 폴더를 예시 데이터 대신 `--root` 로 주면 6장과 같은 명령이 그대로 돌아갑니다(07-2).

```powershell
python scripts\04_normalize_aihub.py --root $D --out data\aihub_normalized --limit 500 --school 중학교
```

- 결과는 `data\` 아래에 저장됩니다. `data\` 는 `.gitignore` 로 GitHub 에 올라가지 않습니다.
- `D:\AIHub_Data\download` 의 원본은 **고치지 않고** 그대로 둡니다. 문제가 생기면 언제든 처음부터 다시 만들 수 있습니다.

### 1권에서 더 보기

- 1권 03-1 데이터 신청과 내려받기, 03-2 원천데이터와 라벨링데이터, zip.part0
