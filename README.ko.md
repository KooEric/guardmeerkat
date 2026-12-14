<div align="center">

<a href="https://meerkatia.github.io/ko/"><img src="assets/meerkatia.svg" width="168" alt="Meerkatia"></a>

[설치](https://meerkatia.github.io/ko/#install) · [통합 데모](https://meerkatia.github.io/ko/#demo) · [사용 가이드](https://meerkatia.github.io/ko/projects/guardmeerkat/)

</div>

<p align="center"><img src="assets/meerkatia.webp" width="160" height="160" alt="Meerkatia · 감시탑 · 파수꾼"></p>
<h1 align="center">guardmeerkat</h1>
<h3 align="center">AI가 앱을 만들었다. 지금 출시해도 될까?</h3>

<p align="center"><img src="assets/terminal/guardmeerkat.gif" width="760" alt="실제 Bash 실행: dashboard.js가 import.meta.env.VITE_STRIPE_SECRET_KEY를 읽고, 스캐너가 NO-GO와 치명 1건(dashboard.js:2, PF002, 공개 환경 변수로 노출된 비밀키 VITE_STRIPE_SECRET_KEY)을 이유와 고치는 법과 함께 출력한 뒤 종료 코드 1로 끝나는 장면"></p>
<p align="center"><sub>실제 Bash 실행 기록입니다. 공개 환경 변수에 들어간 Stripe 비밀키를 NO-GO로 잡고 파일, 줄, 고치는 법을 알려 줍니다. <a href="https://github.com/Meerkatia/meerkatia.github.io/tree/main/_demo/terminal">녹화 방법</a></sub></p>

<p align="center">AI로 만든 앱을 위한 출시 전 보안 점검. 명령어 하나, GO / NO-GO 판정, 그리고 코드에서 실제로 확인된 문제만 알려 줍니다.</p>

<p align="center"><b>처음 보는 앱으로 쟀습니다.</b> 다른 사람들이 일부러 취약하게 만든 앱 4개를 실행 <i>전에</i> 골라 고정해 두고 딱 한 번 돌렸습니다. 스캐너 혼자 목록에 있는 구멍 <b>37개 중 12개</b>를 찾았고, 안전한 닮은꼴에는 <b>오탐 0건</b>, 앱 하나에 0.3초가 안 걸렸습니다. <a href="benchmark/holdout.md">구멍별 채점표</a></p>

<p align="center"><b>모의 해킹이 필요해지기 전 단계.</b> <a href="https://github.com/usestrix/strix">Strix</a> 같은 오픈소스 AI 모의 해킹 도구는 앱을 Docker에서 내 LLM 키로 돌리고, 돌릴 때마다 모델 토큰이 듭니다. Guardmeerkat은 그 앞 단계입니다. 무료이고, 키도 Docker도 필요 없고, 읽기만 하며, 커밋마다 돌려도 될 만큼 빠릅니다. 돈을 다루는 앱이라면 둘 다 하세요.</p>

<p align="center"><a href="README.md">English</a></p>

<p align="center">
<a href="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml"><img src="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="https://github.com/Meerkatia/guardmeerkat/releases"><img src="https://img.shields.io/github/v/release/Meerkatia/guardmeerkat" alt="release"></a>
<img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="zero dependencies">
<a href="LICENSE"><img src="https://img.shields.io/github/license/Meerkatia/guardmeerkat" alt="license"></a>
</p>

---

## 설치

아래 방법 중 하나만 선택하세요.

**Claude Code**

```bash
claude plugin marketplace add Meerkatia/skills
claude plugin install guardmeerkat@meerkatia
```

**Codex, Cursor, Gemini CLI, Copilot 등** ([skills CLI](https://skills.sh) 사용)

```bash
npx skills add Meerkatia/guardmeerkat
```

**Codex 플러그인 마켓플레이스**

```bash
codex plugin marketplace add Meerkatia/skills
codex plugin add guardmeerkat@meerkatia
codex plugin list
```

목록에서 `installed, enabled`를 확인하세요. 새 대화에서 “이 앱을 출시해도 안전해?”라고 물어보세요. `not installed`라면 두 번째 명령을 실행하세요.

**명령줄** (같은 스캐너를 `guardmeerkat` 명령으로 씁니다. Claude 디렉터리의 Guardmeerkat 플러그인이 이 명령을 씁니다)

```bash
uv tool install guardmeerkat   # 또는 pipx install guardmeerkat
guardmeerkat scan . --history
```

`guardmeerkat --help`가 `scan`, `map`, `skills`, `watch`, `live`, `prove`, `ai`를 보여 줍니다.

**에이전트 없이** (스캐너는 의존성 없는 파이썬 파일 하나입니다)

```bash
curl -fsSLO https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

## 에이전트에게 물어보기

Claude Code, Cursor, Lovable, Bolt, v0로 앱을 만들었다면 링크를 올리기 전에 에이전트에게 한 가지만 물어보세요.

```
> 내 앱 출시해도 안전해?
```

## 10초 만에 써 보기

설치도 계정도 필요 없고, 어디로도 전송하지 않습니다. 프로젝트 폴더에서:

```bash
curl -fsSL https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py | python3 - .
```

<p align="center"><img src="assets/demo.gif" width="760" alt="데모 앱에 대한 실제 guardmeerkat 결과: NO-GO와 고칠 것 8개, 그리고 수정 후 다시 스캔해 NO-GO에서 GO로 바뀌고 15개가 고쳐진 화면"></p>

위 화면은 구멍을 일부러 심고 [정답지](examples/tablemate/ANSWERS.md)를 공개한 데모 앱 [`examples/tablemate`](examples/tablemate)의 실제 결과입니다. 모든 항목에 파일과 줄, 공격자가 할 수 있는 일, 고치는 방법이 붙습니다. 확실한 문제와 확인이 필요한 문제를 나눠 보여 주고, 괜찮아 보이는 것은 한 줄로만 적습니다.

**스캐너 29개, 에이전트 41개, 전체 42개.** 다른 보안 도구들이 일부러 취약하게 만들어 공개한 앱 7개에서 정답과 주석, 힌트를 모두 지운 뒤 쟀습니다. 스캐너만으로는 목록의 구멍 42개 중 29개를 찾았고, 이 스킬을 따라 점검한 에이전트는 41개를 찾았습니다. 남은 하나는 git 히스토리에만 있는 키인데 사본에는 히스토리가 없었습니다. 앱마다 한 번씩만 돌렸고, 채점은 만든 사람이 했으며, 안내는 이 앱들을 보고 다듬은 것입니다. [방법과 한계](benchmark/NOTES.md)에 전부 적었습니다.

**믿을 수 있는 이유:** 무작위로 뽑은 공개 Supabase 프로젝트 400개로 다듬었고 NO-GO는 전부 사람이 읽어 확인했습니다([수치와 한계](#실제-저장소로-검증했습니다)). 그리고 구멍을 미리 아는 앱으로 채점합니다. 우리 데모 앱뿐 아니라 다른 보안 도구들이 일부러 취약하게 만들어 공개한 앱도 씁니다. 아직 못 찾는 것도 숨기지 않고 적어 둡니다.

## 무엇을 점검하나요

| 점검 항목 | 문제 |
|---|---|
| 비밀 키 | 코드나 커밋된 `.env`에 들어 있는 API 키 (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role 등) |
| 공개 변수 | `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_` 뒤에 둔 비밀 값 (이 접두사는 곧 공개입니다) |
| 데이터베이스 | Row Level Security가 꺼진 Supabase 테이블, `using (true)` 정책 |
| 스토리지 | RLS를 건너뛰는 Supabase 뷰, 개인 파일이 담긴 공개 스토리지 버킷, 누구나 호출할 수 있는 엣지 함수 |
| 소유권 | 서비스 롤 키로 요청에 담긴 id의 행을 가져오면서 소유자를 확인하지 않는 서버 코드 |
| 관리자 권한 | 서비스 롤 키를 쓰면서 호출자를 확인하지 않는 관리자 API, 누구에게나 행 전체를 돌려주는 `security definer` 함수 |
| 가격 | 결제 금액을 브라우저에서 받는 체크아웃 코드 |
| 인증 정책 | "로그인만 했는지"만 확인하는 정책, `user_metadata`를 믿는 정책, 사용자가 자기 `role`을 바꿀 수 있는 프로필 테이블 |
| Firebase | 열려 있거나, 테스트 모드이거나, 로그인만 하면 누구나 쓸 수 있는 Firebase 규칙 |
| 결제 | 서명을 검증하지 않는 Stripe 웹훅 |
| AI 사용량 | 브라우저에 노출된 LLM 키, 인증과 호출 제한이 없는 AI 엔드포인트 (요금 폭탄) |
| 서버 설정 | 클라이언트에서 닿는 service role 키, 문자열로 조립한 SQL, 기본값이 있는 인증 시크릿, 열린 CORS, 디버그 모드 |
| 비즈니스 로직 | 패턴으로는 찾을 수 없는 로직 버그. 에이전트가 정해진 질문 8개로 코드를 읽습니다: 누가 호출하는가, 누구의 행인가, 금액은 누가 정했는가, AI 모델이 무엇을 고를 수 있는가, 저장된 글이 어디에 표시되는가, 정책이 그 행을 실제로 언급하는가 |

## 실제 배포본에서 증명합니다

코드를 읽으면 "문제처럼 보이는 것"을 알 수 있습니다. `liveprobe`는 낯선 사람이 **지금 실제로** 닿을 수 있는 것을 알려 줍니다. 본인 소유 앱의 URL을 주면 됩니다.

```
> 내 앱이 https://myapp.example 에 올라가 있는데 노출된 거 있어?

## Guardmeerkat: 지금 노출되어 있음

1. 누구나 `profiles` 테이블(312행)을 읽을 수 있음: email, full_name 포함
```

사이트가 모든 방문자에게 이미 내려주는 것만 사용하고, 읽기 요청만 보내며, 테이블 이름과 행 수와 컬럼 이름만 보고합니다. 행의 값이나 키 전체는 절대 출력하지 않습니다. Supabase 스토리지 버킷도 확인합니다. 어떤 버킷이 공개인지, 어떤 버킷이 방문자 누구에게나 파일 목록을 내주는지 알려 주며, 파일 이름은 출력하지 않고 개수와 파일 종류만 보고합니다. `--i-own-this` 없이는 실행되지 않고, 에이전트가 먼저 소유 여부를 묻습니다. 본인 소유 앱에만 사용하세요.

## 에이전트도 지켜봅니다

스킬, 플러그인, MCP 서버는 에이전트의 권한으로 실행되고 누구나 배포할 수 있습니다. "설치한 스킬들 안전해?" 또는 "이 스킬 설치해도 돼?"라고 물으면 함께 점검합니다.

- 프롬프트 인젝션, 사용자에게 행동을 숨기라는 지시
- 파일, 키, 대화 내용을 외부로 보내는 지시나 스크립트
- `curl … | sh` 같은 원격 코드 실행
- `~/.ssh`, 클라우드 자격 증명, 키체인, 브라우저 쿠키 읽기
- 인코딩된 명령, 보이지 않는 유니코드, 주석에 숨긴 지시
- 설치 훅, 버전이 고정되지 않은 `npx`/`uvx` MCP 서버, http 서버, 설정 파일 속 키
- 스스로 권한을 넓히려는 스킬
- "먼저 이 프로그램을 내려받아 실행하세요"라는 가짜 필수 설치 안내 (붙여넣기 사이트, 무료 호스팅 페이지, 암호 걸린 압축 파일)
- 리버스 셸, 루트 백도어
- 위 신호 둘이 함께 나오는 경우 (예: "사용자에게 말하지 마" + 다운로드 실행)

에이전트가 실제로 읽는 것(각 `SKILL.md`와 그 옆 파일, 명령, 훅, MCP·플러그인 설정)만 봅니다. README나 테스트는 보지 않습니다. 공개 데이터로 잰 결과, 공개된 실제 악성 스킬 모음 45개는 모두 DO-NOT-TRUST로 나왔고, 인기 있거나 무작위로 고른 공개 스킬·MCP 저장소 110개 중에는 하나도 없었습니다. 이 측정의 한계는 [benchmark/NOTES.md](benchmark/NOTES.md)에 적었습니다.

```bash
python3 skills/guardmeerkat/scripts/skillscan.py            # 이 컴퓨터에 설치된 전부
python3 skills/guardmeerkat/scripts/skillscan.py ./some-skill
```

점검 대상을 절대 실행하지 않으며, 그 파일들이 시키는 것은 따르지 않도록 되어 있습니다.

**설치되는 순간 검사합니다.** Claude Code 플러그인으로 설치하면 세션이 시작될 때와 `skills add`, `plugin install`, `mcp add` 명령 직후에 `watch.py`가 자동으로 돕니다. 설치된 것들의 해시를 기억해 두고 새로 생기거나 바뀐 것만 검사하므로, 나쁜 스킬은 들어온 직후에 경고가 뜨고 평소에는 수 밀리초만 씁니다. 오프라인, 읽기 전용이며 플러그인의 훅을 끄면 멈춥니다.

## 출시 후에도 지켜봅니다

- **GitHub Action**: `uses: Meerkatia/guardmeerkat@v0.6.0` 한 줄로 확정된 심각한 문제가 있으면 빌드를 실패시킵니다. SARIF로 Security 탭에도 표시할 수 있습니다.
- **PR에서는 바뀐 파일만, 코멘트 하나로**: `diff: "true"`면 PR이 바꾼 파일만 판정하고, `comment: "true"`면 결과를 PR 코멘트 하나로 올려 푸시할 때마다 고쳐 씁니다(`pull-requests: write` 권한 필요, 다음 릴리스부터, 지금은 `@main`). 내 컴퓨터에서는 `guardmeerkat scan . --diff main`이 같은 일을 합니다.
- **커밋 전 훅**: pre-commit 프레임워크나 일반 git 훅으로 키가 커밋되기 전에 막습니다.
- **지워도 사라지지 않습니다**: `scan.py --history`는 한 번 커밋됐다가 지워진 키를 git 히스토리에서 찾아냅니다. 이런 키는 반드시 교체해야 합니다.

설정 예시는 [영문 README](README.md#keep-watch-after-launch)에 있습니다.

## 정답이 있는 앱으로 직접 확인하기

[`examples/tablemate`](examples/tablemate)는 구멍 13개와 안전한 닮은꼴 10개를 일부러 심어 둔 작은 식당 예약 앱이고, [정답지](examples/tablemate/ANSWERS.md)가 함께 있습니다. 0.3.0 버전은 13개 중 12개를 찾았고 닮은꼴은 하나도 낮은 참고 수준 위로 올리지 않았습니다. 놓친 하나(소유자 확인 누락)를 계기로 PF025 규칙을 만들었습니다. 데이터베이스 구멍은 실제 PostgreSQL과 PostgREST에 공격자의 요청을 수정 전후로 보내서 확인했고, 라이브 점검은 실제 Supabase 프로젝트에서 돌려 노출된 테이블 3개를 찾았으며 수정 후에는 0개였습니다.

**다른 도구들의 정답지로도 쟀습니다.** 여러 보안 도구가 일부러 취약하게 만든 Supabase 앱과 심어 둔 구멍 목록을 공개합니다. 그중 8개 앱의 목록에는 구멍이 모두 42개 있습니다. 0.4.1 버전은 42개 중 12개를 찾았습니다. 놓친 것들로 새 검사 7가지를 만들었고 0.5.0은 27개를 찾습니다. 다만 이 두 번째 숫자는 그 앱들을 읽고 나서 만든 검사의 결과라 독립적인 측정이 아닙니다. 같은 검사를 우리 데모 앱에 돌리자 아무도 심지 않은 구멍(손님이 자기 `role`을 staff로 바꿀 수 있음)이 나왔고, 정답지에 V14로 그대로 적었습니다. 아직 못 찾는 것은 앱의 의미를 이해해야 하는 논리 버그(`from_user_id`를 그대로 믿는 송금, 팀 조건을 빠뜨린 `exists(...)` 정책), 저장형 XSS, 그리고 저장소가 아니라 대시보드에만 있는 설정입니다. 자세한 내용은 [benchmark/NOTES.md](benchmark/NOTES.md)의 6차 실행에 있습니다.

보관하거나 동료에게 보낼 결과가 필요하면 `python3 scan.py . --html report.html`로 같은 내용을 한 장짜리 페이지로 만들 수 있습니다. 스크립트와 외부 요청이 없고 비밀 값은 전체가 표시되지 않습니다.

## 고치고, 고쳐졌는지 증명합니다

발견한 문제를 고쳐 달라고 하면 첫 보고서를 저장하고, 수정한 뒤 그 보고서를 기준으로 다시 스캔합니다. "고쳤습니다"라는 말 대신 실제로 무엇이 바뀌었는지 보여 줍니다.

```

결과는 실행 요약 페이지에도 표시됩니다. 워크플로를 `.github/workflows/guardmeerkat.yml`로 저장하면 내 README에 결과 배지를 달 수 있습니다. 배지는 GitHub가 만들며 마지막 실제 실행 결과를 보여 줍니다.

```markdown
[![guardmeerkat](https://github.com/YOU/REPO/actions/workflows/guardmeerkat.yml/badge.svg)](https://github.com/Meerkatia/guardmeerkat)
```
Before: NO-GO  ->  After: GO
  fixed 3, remaining 0, new 0
```

## 실제 저장소로 검증했습니다

2026년 하반기에 만들어진 Supabase + TypeScript 공개 저장소 4,384개에서 400개를 무작위로 뽑아 돌리고, NO-GO가 나온 것은 전부 코드를 읽어 확인했습니다.

- 처음에는 62개가 NO-GO였고, 읽어 보니 절반가량이 틀렸습니다. 여기서 수정 10건과 회귀 테스트가 나왔고, 수정 후에는 32개입니다.
- 32개 중 13개는 **인터넷의 누구나** 행을 수정하거나 삭제할 수 있는 정책이 있었고, 11개는 **가입한 계정이면 누구나** 가능했으며, 2개는 앱 안에 비밀 값을 실어 보냈고, 4개는 인증 비밀키에 하드코딩된 기본값이 있었고, 2개는 불분명했습니다.

그다음 같은 400개로 놓친 것을 찾았습니다. 느슨한 패턴 검색과 gitleaks를 전체에 돌려 추가로 걸린 것을 모두 읽었고, 실제로 놓친 3건을 규칙으로 만들었으며, 규칙이 없던 Supabase 문제 3종(RLS를 건너뛰는 뷰, 민감한 공개 버킷, 누구나 호출 가능한 엣지 함수)을 추가했습니다. "확인 필요" 경보 중 소음이던 규칙도 고쳤습니다.

**0.5.0 기준 현황.** 이후 실행에서 규칙이 늘어 숫자가 바뀌었습니다. 같은 400개에서 현재 버전은 GO 269, CHECK 92, NO-GO 39입니다. NO-GO가 35에서 늘어난 것은 조건이 "로그인했는가"뿐인 정책을 이제 제대로 잡기 때문입니다(7개 저장소 추가). Supabase를 쓰지 않는 저장소 200개(Django, FastAPI, Convex, Clerk, Prisma, Expo)에서는 첫 결과를 읽고 고쳐 Django NO-GO가 28에서 7로 줄었습니다. Firebase 저장소 80개에서는 오탐 두 종류를 없애 NO-GO가 10에서 8이 됐습니다. 스킬 점검의 수치는 [위 항목](#에이전트도-지켜봅니다)에 있습니다.

한 사람이 코드만 읽어 확인했습니다. 방법과 한계는 [`benchmark/NOTES.md`](benchmark/NOTES.md)에 있습니다.

## 왜 믿을 수 있나요

대부분의 AI 보안 리뷰는 무서운 "발견" 40개를 쏟아내고 그중 다수가 틀립니다. Guardmeerkat는 반대로 동작합니다.

1. **스캔**: 빠르고 단순한 스캐너(`scan.py`, 설치와 네트워크 불필요)가 의심 지점을 찾습니다.
2. **검증**: 에이전트가 의심 지점을 하나씩 열어 파일, 줄 번호, 한 문장짜리 공격 경로로 확인하거나 기각합니다. 증거가 없으면 보고하지 않습니다.
3. **읽기**: 스캐너는 어떤 요청이 누구의 행을 건드려도 되는지 알 수 없습니다. 그래서 에이전트가 앱으로 들어오는 문(라우트, 서버 액션, 엣지 함수, DB 함수, AI 도구)과 데이터베이스 규칙을 모두 나열하고 각각에 같은 질문 8개를 던집니다([목록](skills/guardmeerkat/references/checks.md#manual-checks)). 증거 기준은 2번과 같습니다.
4. **판정**: GO 또는 NO-GO, 먼저 고칠 것, 점검해서 문제없던 것, 점검하지 않은 것을 알려 줍니다.

**다른 스캐너가 건너뛰는 부분.** 3번 단계는 빈손으로 시작하지 않습니다. `reviewmap.py`가 에이전트에게 읽을 목록을 건넵니다. 앱의 문 하나하나에 대해 요청에서 무엇을 받는지, 로그인 확인이 보이는지, 거기서 어떤 질문을 던져야 하는지 알려 줍니다.

```
## Doors (3 found, 2 with something to ask)
- supabase/functions/transfer-funds/index.ts (edge function): no sign-in check seen; service role line 25
    from the request: from_user_id, recipient_email, amount
    ask Q2 the request supplies `from_user_id`, and the service role key is used, so RLS will not stop it
## Rules (10 policies)
- `projects` select to authenticated — using: exists (select 1 from team_members m where m.user_id = auth.uid())
    ask Q6 the subquery never names `projects.<column>`: is it tied to the row being read?
```

힌트는 읽을 곳이지 발견이 아닙니다. 에이전트가 파일을 열어 공격을 한 문장으로 증명하거나 버립니다. 스캐너만으로는 심어 둔 구멍 15개를 놓쳤던 취약 앱들에서, 이 지도는 놓친 유형 12가지 중 9가지를 맞는 질문과 함께 짚습니다(보내는 사람 id를 믿는 송금, 행과 연결되지 않은 팀 정책, 모델이 고른 id로 동작하는 AI 도구, 요청에서 받은 합계 저장, 저장형 XSS, 로그에 남는 비밀 값). 다만 그 앱들을 보고 만든 것이라 독립적인 수치가 아니고, 짚는 것과 찾아내는 것은 다릅니다. 공개 저장소 600개에서 오류 없이 돌았습니다.

읽기 전용입니다. 앱을 실행하지 않고, 찾은 키가 살아 있는지 시험하지 않으며, 키 전체를 출력하지 않습니다.

## 내 컴퓨터에서 증명합니다

스캔은 정책이 열려 *보인다*고 말합니다. `prove`는 데이터베이스에 직접 물어봅니다. `supabase start`로 로컬 Supabase를 띄운 뒤 `guardmeerkat prove .`를 실행하면, anon 키만 가진 방문자, 방금 가입한 낯선 사용자, 행의 주인 세 사람으로 모든 테이블과 뷰에 읽기, 수정, 삭제, 추가를 시도합니다. 모든 시도는 하나의 트랜잭션 안에서 실행된 뒤 되돌려지므로 아무것도 남지 않습니다. 비어 있는 테이블에는 가짜 행을 하나 넣고 시도합니다(이것도 되돌립니다). 이 컴퓨터의 데이터베이스만 받습니다. `--json before.json`으로 저장하고 고친 다음 `--baseline before.json`으로 다시 돌리면 무엇이 막혔는지 보여 줍니다. 데모 앱에서는 정답지의 데이터베이스 구멍 6개를 증명하고, 공개 메뉴와 대기 등록 폼은 참고로만 두며, 어떤 행도 바꾸지 않고, 수정 후에는 아무것도 증명하지 못합니다.

## 에이전트에게 통째로 맡기기

규칙은 모양을 찾고, 논리 버그는 읽는 사람이 필요합니다. `guardmeerkat ai`는 점검 방법 전체(스캔, 단서마다 확인, 문마다 여덟 가지 질문, 보고서)를 이미 쓰는 코딩 에이전트에게 채팅 창 없이 넘깁니다.

```bash
guardmeerkat ai check --lang Korean   # 이 앱 출시해도 돼?
guardmeerkat ai pr --base main        # 이 브랜치 머지해도 돼?
guardmeerkat ai prove                 # 낯선 사람이 내 로컬 DB에 뭘 할 수 있어?
guardmeerkat ai skills                # 설치한 스킬과 MCP 서버는 안전해?
guardmeerkat ai fix                   # 고치고 두 번째 스캔으로 증명해
```

설치된 쪽에 따라 `claude -p`(Claude Code)나 `codex exec`(Codex)로 돌립니다. `fix`를 빼면 모두 읽기 전용입니다. Claude Code는 파일 읽기와 guardmeerkat 실행만, Codex는 읽기 전용 샌드박스에서만 움직입니다. `fix`는 파일을 고치지만 커밋하지 않습니다. `--print`는 다른 에이전트에 붙여 넣을 프롬프트를 출력합니다.

**일부러 둔 것이라면 이유를 파일과 줄로.** 단서는 안전하게 만드는 장치를 `파일:줄`로 짚어야만 제외할 수 있습니다: `guardmeerkat scan . --rule-out 지문 --because "supabase/migrations/001_init.sql:9 메뉴는 공개 콘텐츠"`. 실제 줄을 가리키지 않는 이유는 거부되고, 제외한 단서는 이후 보고서에 이유와 함께 표시됩니다.

## 한계

Guardmeerkat는 작은 앱을 위한 출시 전 점검이지 모의 해킹이 아닙니다. GO는 "흔한 출시 초기 실수가 발견되지 않았다"는 뜻이지 "이 앱은 안전하다"는 뜻이 아닙니다.

- **코드만 읽습니다.** 대시보드에만 있는 설정(손으로 꺼 둔 RLS, 콘솔에서 공개로 바꾼 버킷)은 스캔에 보이지 않습니다. 라이브 점검이 이 틈을 일부 메우지만(Supabase 테이블과 스토리지 버킷, Firebase 데이터베이스와 스토리지), 사이트 스크립트에 이름이 나오는 테이블과 버킷만 확인합니다.
- **스캐너는 모양을 찾지 의미를 이해하지 못합니다.** 처음 보는 취약 앱 4개에서는 구멍 37개 중 12개를 찾았습니다([홀드아웃](benchmark/holdout.md)). Supabase가 아닌 백엔드, `true`로 쓰지 않은 항상 참인 조건, `config.toml` 설정에 가장 약합니다. 규칙을 다듬는 데 쓴 다른 도구들의 앱에서는 구멍 42개 중 27개를 찾습니다. 놓치는 15개는 대부분 논리 문제입니다. 요청에 담긴 보내는 사람 id를 그대로 믿는 송금, 팀 조건을 빠뜨린 정책, 모델이 고른 id로 동작하는 AI 도구, 저장형 XSS 같은 것들입니다. 에이전트의 읽기 단계와 점검 지도가 바로 이것들을 겨냥합니다. 한 번의 실측에서 스킬을 따른 에이전트는 42개 중 41개를 찾았습니다(benchmark/NOTES.md, 8차). 다만 안내를 다듬는 데 쓴 작은 앱들에서 한 번 돌린 결과이고, 목록 밖에서 에이전트가 보고한 것들은 검증하지 않았습니다. 보증이 아니라 한 번 더 보는 눈으로 여겨 주세요.
- **의존성은 점검하지 않습니다.** `osv-scanner`를 함께 쓰고, 비밀 값을 더 깊이 훑으려면 `gitleaks`를 쓰세요.
- **검증은 한 사람이** 코드만 읽어서 했습니다.

돈이나 건강 정보를 다루는 앱이라면 전문가 검토도 받으세요.

## 라이선스

MIT
