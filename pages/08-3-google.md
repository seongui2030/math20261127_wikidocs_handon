"Google로 로그인" 버튼을 누르면 학생은 구글 화면을 거쳐 다시 우리 앱으로 돌아옵니다. 그 사이에 **Supabase 가 한 번 끼어듭니다.** 이 쪽에서는 그 길을 이해하고, 두 곳에 주소를 정확히 등록합니다.

## 이 장에서 배울 것

- 구글 → Supabase → 우리 앱, 두 단계로 돌아오는 길
- Google Cloud 에 등록할 주소와 Supabase 에 등록할 주소 구분하기
- 앱 코드가 로그인을 처리하는 방법(PKCE, 서명 쿠키)

## 1. 돌아오는 길이 두 번

```
학생 ─ [Google로 로그인] ─▶ 우리 앱 /login/start
          ─▶ Supabase /auth/v1/authorize ─▶ 구글 로그인 화면
          ◀─ (1) 구글이 Supabase 로 돌려보냄:
                 https://〈프로젝트〉.supabase.co/auth/v1/callback
          ◀─ (2) Supabase 가 우리 앱으로 돌려보냄:
                 http://localhost:7860/auth/callback?code=…
우리 앱: code 를 Supabase 에 내밀어 이메일 확인 → 명단·역할 확인 → /app
```

| 어디에 등록 | 무엇을 | 주소 |
|---|---|---|
| **Google Cloud** (Authorized redirect URIs) | ① Supabase 주소 | `https://〈프로젝트〉.supabase.co/auth/v1/callback` |
| **Supabase** (Redirect URLs) | ② 우리 앱 주소 | `http://localhost:7860/auth/callback` (배포 뒤 Space 주소도) |

가장 흔한 실수는 Google Cloud 에 **우리 앱 주소**를 넣는 것입니다. 구글은 Supabase 로만 돌려보내므로, 구글에는 Supabase 주소를 넣습니다.

## 2. Google Cloud 설정

| 순서 | 누를 곳 |
|---|---|
| 1 | console.cloud.google.com → 위쪽 프로젝트 선택 → **새 프로젝트** (예: `math-tutor`) |
| 2 | **Google 인증 플랫폼**(OAuth 동의 화면) → 앱 이름·지원 이메일·개발자 연락처 입력 |
| 3 | 대상(사용자 유형): **외부(External)**. 학생이 개인 gmail 로 들어오기 때문 |
| 4 | **클라이언트(Clients) → 클라이언트 만들기 → 웹 애플리케이션** |
| 5 | **승인된 리디렉션 URI** 에 `https://〈프로젝트〉.supabase.co/auth/v1/callback` |
| 6 | 만들어진 **클라이언트 ID** 와 **클라이언트 보안 비밀번호**를 비밀번호 관리자에 저장 |

- 화면 이름은 Google Cloud 개편에 따라 자주 바뀝니다. "OAuth 클라이언트 ID 만들기"를 찾으면 됩니다.
- 앱이 요청하는 정보는 이메일과 이름뿐입니다. 민감한 권한을 요청하지 않으므로 구글 검수 없이 쓸 수 있습니다. 다만 앱이 "테스트" 상태면 등록한 테스트 사용자만 로그인되니, 시험이 끝나면 **앱 게시(프로덕션으로 푸시)** 를 누릅니다.

## 3. Supabase 설정

| 순서 | 누를 곳 |
|---|---|
| 1 | Supabase → **Authentication → Sign In / Providers → Google** |
| 2 | **Enable** 켜기, 클라이언트 ID·보안 비밀번호 붙여 넣기 → **Save** |
| 3 | **Authentication → URL Configuration → Redirect URLs** → **Add URL** → `http://localhost:7860/auth/callback` |
| 4 | **Site URL** 은 지금은 `http://localhost:7860`, 배포 뒤 Space 주소로 바꿈(08-6) |

Supabase 는 `redirect_to` 로 받은 주소가 **Redirect URLs 목록에 있을 때만** 그곳으로 돌려보냅니다. 목록에 없으면 Site URL 로 보내 버리므로, 로그인한 뒤 엉뚱한 주소로 가면 이 목록부터 확인합니다.

## 4. 핵심 코드: 로그인 시작 (app/auth.py)

```python
def make_pkce() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    challenge = _b64e(hashlib.sha256(verifier.encode("ascii")).digest())
    return verifier, challenge


def authorize_url(cfg: Config, challenge: str) -> str:
    q = urllib.parse.urlencode({
        "provider": "google",
        "redirect_to": cfg.base_url + "/auth/callback",
        "code_challenge": challenge,
        "code_challenge_method": "s256",
        "prompt": "select_account",      # 학교 공용 태블릿에서 계정을 직접 고르게 함
    })
    return f"{cfg.supabase_url}/auth/v1/authorize?{q}"
```

코드 설명

- **PKCE** 는 "로그인을 시작한 서버와 끝내는 서버가 같다"는 것을 확인하는 방법입니다. 서버가 일회용 비밀값(`verifier`)을 만들고, 그 해시(`challenge`)만 Supabase 에 보냅니다. 돌아온 `code` 를 바꿀 때 원래 `verifier` 를 내밀어야 하므로, 중간에서 `code` 를 가로채도 쓸 수 없습니다.
- `redirect_to` 는 **`BASE_URL` + `/auth/callback`** 입니다. 그래서 Supabase 의 Redirect URLs 에는 `BASE_URL` 과 글자 하나까지 같은 주소를 넣어야 합니다.
- `prompt=select_account` 는 매번 계정을 고르게 합니다. 교실 태블릿에서 앞 학생의 계정으로 들어가는 일을 막습니다.

내 PC 에서 가짜 주소로 서버를 띄워 `/login/start` 가 보내는 주소를 풀어 보면 이렇습니다.

```
/login/start -> 303
  host: https://example-test.supabase.co/auth/v1/authorize
   provider = google
   redirect_to = http://localhost:7862/auth/callback
   code_challenge = wRPO8D_n…
   code_challenge_method = s256
   prompt = select_account
  cookie: mt_pkce | HttpOnly | SameSite=lax
```

`verifier` 는 주소에 들어가지 않고, 서명된 쿠키(`mt_pkce`, 10분 유효)에만 담겨 브라우저에 잠시 머뭅니다.

## 5. 핵심 코드: 돌아왔을 때 (app/server.py)

```python
    async def callback(request: Request):
        q = request.query_params
        if q.get("error") or q.get("error_description"):
            # 명단에 없으면 Supabase 가 가입 단계에서 거절하고 '가입 중 오류'로 알려 준다
            return fail("허용 명단에 없는 계정이거나 로그인이 취소됐어요. 선생님께 등록을 요청해 주세요.",
                        "provider_error:" + str(q.get("error_code") or q.get("error") or ""), request)
        code = q.get("code")
        pk = auth.verify(request.cookies.get(auth.PKCE_COOKIE), cfg.secret)
        if not code or not pk or not pk.get("v"):
            …
            return fail("로그인 시간이 지났거나 잘못된 접근이에요. 처음부터 다시 시도해 주세요.", why, request)
        try:
            user = auth.login_user(cfg, code, pk["v"], http)
        except auth.AuthError as e:
            return fail(e.reason, e.code, request)
        resp = RedirectResponse("/app", status_code=303)
        resp.set_cookie(auth.SESSION_COOKIE, auth.sign(user, cfg.secret, auth.SESSION_TTL),
                        max_age=auth.SESSION_TTL, httponly=True, samesite="lax", secure=cfg.secure_cookie, path="/")
```

코드 설명

- 명단에 없는 계정은 08-1 의 트리거가 가입을 취소하고, Supabase 는 `?error=…` 를 붙여 돌려보냅니다. 앱은 이것을 보고 아래 화면을 보여 줍니다.
- 성공하면 이름·역할·학급만 담은 **서명 쿠키**(`mt_session`, 12시간)를 줍니다. 구글·Supabase 토큰은 브라우저에 남기지 않습니다.
- 서명에는 `APP_SECRET` 을 씁니다. 이 값을 바꾸면 모든 사람의 로그인이 풀립니다.

![로그인 화면](../assets/08-login.png)
![명단에 없는 계정](../assets/08-login-denied.png)

거절될 때마다 서버 창(또는 Space Logs)에는 이메일 없이 이유만 남습니다.

```
[로그인 거절] 사유=provider_error:unexpected_failure 접속주소=localhost:7862
[로그인 거절] 사유=pkce_cookie_missing 접속주소=localhost:7862
```

| 사유 | 뜻 |
|---|---|
| `provider_error:…` | Supabase 가 거절. 대부분 **명단에 없는 계정** |
| `pkce_cookie_missing` | 로그인을 시작한 주소와 돌아온 주소가 다름(예: `localhost` 로 시작해 `127.0.0.1` 로 복귀). 08-4 참고 |
| `pkce_cookie_invalid_or_expired` | 구글 화면에서 10분 넘게 머묾. 다시 시도 |

## 실습

1. Google Cloud 와 Supabase 에 등록한 주소를 아래 빈칸에 직접 적어 보고, 어느 쪽이 Supabase 주소이고 어느 쪽이 우리 앱 주소인지 짝을 맞춰 보세요.
   - Google Cloud Authorized redirect URI: `______________________`
   - Supabase Redirect URLs: `______________________`
2. `app/auth.py` 의 `SESSION_TTL` 을 찾아, 학생이 한 번 로그인하면 몇 시간 동안 다시 로그인하지 않아도 되는지 확인하세요.

## 1권에서 더 보기

- 1권 10-1 구글 OAuth(PKCE)와 세션 쿠키
- 1권 10-2 서버와 보호 경로
