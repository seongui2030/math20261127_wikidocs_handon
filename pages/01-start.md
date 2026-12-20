이 책의 실습은 압축파일 `math-ai-tutor-2022.zip` 하나에서 시작합니다. 압축을 풀면 나오는 `math-ai-tutor-2022` 폴더가 곧 여러분의 GitHub 저장소 이름이 되고, VS Code 로 그 폴더를 열면 책의 모든 명령을 그대로 따라 할 수 있습니다.

## 전체 흐름도

책 전체에서 하는 일을 한 장으로 그리면 다음과 같습니다. 왼쪽 번호는 그 일을 다루는 장입니다.

```
[준비]
  01장     압축파일 math-ai-tutor-2022.zip
           Expand-Archive → VS Code 로 폴더 열기 → pip install → 테스트 491개 OK
           → git init · push (내 GitHub 저장소)
   │
   ▼
[체험]
  02장     scripts\demo.ps1 → 가상 학교 (3개 반 75명 · 담임 3 · 관리자 1, 3개월)
  02·03장  학생: 카드 풀이 → 학습 사다리·재도전 → 띠 → 멘토 신청·배웠어요
  03·04장  담임: 학급 현황 → 반복 오답 → 상담 메모 → 멘토 연결 켜기/끄기
  05장     관리자: 학년·반·월 통계 그래프 → 멘토링 효과 검정
   │
   ▼
[데이터]
  06장     AI Hub 구조 예시 데이터 (practice_data\aihub_sample)
           04 정규화 → 21 보정 → 22 그림 문항 → 문항 JSONL + 그림 PNG
  07장     실제 데이터: aihubshell 로 내려받기 → 같은 명령에 --root 만 바꿈
   │
   ▼
[배포]
  08장     Supabase: SQL 001~011 → 허용 명단 → 구글 로그인 연결
           내 PC 로그인 시험 → 06 문항 적재 · Storage 그림 → Hugging Face Space
   │
   ▼
[운영]
  09장     오류 신고 처리 → 문항 수정 반영(재시작) → 학년도 전환
           → 다시 [체험]의 통계 화면으로 효과 점검
```

데이터가 어디에서 어디로 움직이는지도 함께 봐 둡니다.

```
내 PC
  AI Hub zip ─(04·21·22)─▶ 문항 JSONL ─(06 적재)──▶ Supabase DB
                           그림 PNG ─(업로드)──▶ Supabase Storage

인터넷
  Supabase DB ──▶ 앱(Hugging Face Space) ──▶ 학생·담임·관리자 브라우저
  Supabase Storage ──(그림)──▶ 브라우저
  브라우저 ──(풀이 기록·멘토링·신고)──▶ 앱 ──▶ Supabase DB

체험 모드: 위 인터넷 부분 없이 내 PC 에서 practice_data + 가상 학교(메모리)로만 동작
```

- 체험 모드와 데이터 실습은 **내 PC 만으로** 할 수 있습니다(계정·키 불필요).
- 배포부터는 Supabase·Google Cloud·Hugging Face 계정이 필요합니다(8장).

## 이 장의 구성

- [01-1. 이 책의 사용법과 1권과의 관계](https://wikidocs.net/516638)
- [01-2. 압축 풀기와 VS Code 열기: Expand-Archive](https://wikidocs.net/516639)
- [01-3. 패키지 설치와 자체 테스트](https://wikidocs.net/516640)
- [01-4. 내 GitHub 저장소로 만들기](https://wikidocs.net/516641)
- [01-5. 환경변수와 설정 위치 한눈에 보기](https://wikidocs.net/516642)

## 이 장에서 배울 것

- 압축파일을 풀어 VS Code 로 여는 방법(`Expand-Archive`)
- 패키지를 설치하고 자체 테스트로 준비가 끝났는지 확인하는 방법
- 실습 폴더를 내 GitHub 저장소로 만드는 방법
- 앱이 쓰는 환경변수와 설정 위치
