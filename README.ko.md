<p align="center"><img src="assets/icon.svg" width="88" alt="guardmeerkat"></p>
<h1 align="center">guardmeerkat</h1>
<p align="center"><b>출시 전에 누군가는 보초를 서야 합니다.</b><br>
AI로 만든 앱을 위한 출시 전 보안 점검. 명령어 하나, GO / NO-GO 판정, 그리고 코드에서 실제로 확인된 문제만 알려 줍니다.</p>

<p align="center"><a href="README.md">English</a></p>

---

Claude Code, Cursor, Lovable, Bolt, v0로 앱을 만들었다면 링크를 올리기 전에 에이전트에게 한 가지만 물어보세요.

```
> 내 앱 출시해도 안전해?
```

## 설치

**Claude Code**

```bash
claude plugin install guardmeerkat --marketplace KooEric/guardmeerkat
```

**Codex, Cursor, Gemini CLI, Copilot 등** ([skills CLI](https://skills.sh) 사용)

```bash
npx skills add KooEric/guardmeerkat
```

**Codex 플러그인 마켓플레이스**

```bash
codex plugin marketplace add KooEric/guardmeerkat
```

**에이전트 없이** (스캐너는 의존성 없는 파이썬 파일 하나입니다)

```bash
curl -fsSLO https://raw.githubusercontent.com/KooEric/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

## 무엇을 점검하나요

| | 문제 |
|---|---|
| 🔑 | 코드나 커밋된 `.env`에 들어 있는 API 키 (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role 등) |
| 🌐 | `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_` 뒤에 둔 비밀 값 (이 접두사는 곧 공개입니다) |
| 🗄️ | Row Level Security가 꺼진 Supabase 테이블, `using (true)` 정책 |
| 🔥 | 열려 있거나 테스트 모드인 Firebase 규칙 |
| 💳 | 서명을 검증하지 않는 Stripe 웹훅 |
| 🤖 | 브라우저에 노출된 LLM 키, 인증과 호출 제한이 없는 AI 엔드포인트 (요금 폭탄) |
| 🧨 | 클라이언트에서 닿는 service role 키, 문자열로 조립한 SQL, 기본값이 있는 인증 시크릿, 열린 CORS, 디버그 모드 |
| 🧠 | 에이전트가 코드를 읽고 확인하는 로직 버그: 남의 데이터 조회(IDOR), 클라이언트가 보낸 가격·권한 신뢰, 보호되지 않은 관리자·크론 경로 |

## 왜 믿을 수 있나요

대부분의 AI 보안 리뷰는 무서운 "발견" 40개를 쏟아내고 그중 다수가 틀립니다. Guardmeerkat는 반대로 동작합니다.

1. **스캔**: 빠르고 단순한 스캐너(`scan.py`, 설치와 네트워크 불필요)가 의심 지점을 찾습니다.
2. **검증**: 에이전트가 의심 지점을 하나씩 열어 파일, 줄 번호, 한 문장짜리 공격 경로로 확인하거나 기각합니다. 증거가 없으면 보고하지 않습니다.
3. **판정**: GO 또는 NO-GO, 먼저 고칠 것, 점검해서 문제없던 것, 점검하지 않은 것을 알려 줍니다.

읽기 전용입니다. 앱을 실행하지 않고, 찾은 키가 살아 있는지 시험하지 않으며, 키 전체를 출력하지 않습니다.

## 한계

Guardmeerkat는 작은 앱을 위한 출시 전 점검이지 모의 해킹이 아닙니다. 코드만 읽으며, 실제 Supabase 대시보드나 클라우드 설정, 의존성은 보지 않습니다. GO는 "흔한 출시 초기 실수가 발견되지 않았다"는 뜻이지 "이 앱은 안전하다"는 뜻이 아닙니다.

## 라이선스

MIT
