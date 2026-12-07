# 출처와 선행 확인 결과

이 문서는 계획서 5절의 0단계 선행 확인 결과와 교안 작성에 사용할 공식 문서 목록을 기록합니다. 모든 항목은 2026-12-02에 공식 문서를 직접 열어서 확인했고, headless 실행은 이 컴퓨터에 설치된 Claude Code 2.1.318에서 실제로 실행했습니다.

실제 실행 환경은 다음과 같습니다.

- 인증: `claude auth status`의 결과가 `authMethod: claude.ai`, `subscriptionType: team`이었고, 환경 변수 `ANTHROPIC_API_KEY`와 `CLAUDE_CODE_OAUTH_TOKEN`은 설정되어 있지 않았습니다. 이 계정의 시트가 Premium인지는 확인하지 못했습니다.
- 실행 위치: 세션 스크래치패드의 빈 디렉터리 `feasibility/`에서 `--model haiku`로 3회 실행했고, `--dangerously-skip-permissions`는 사용하지 않았습니다.
- 실행 1: `claude -p "Reply with exactly one word: OK" --model haiku --output-format json`
- 실행 2: 실행 1에 `--json-schema`(고객 문의를 `category`와 `urgency`로 분류하는 스키마)를 붙여서 실행했습니다.
- 실행 3: 실행 1의 `session_id`로 `--resume <id> --fork-session`을 붙여서 실행했습니다.

## 선행 확인 결과

| 번호 | 확인 항목 | 결과 | 근거 | 확인 날짜 | 실습에 미치는 영향 |
|---|---|---|---|---|---|
| 1-1 | 구독 계정(Team) 로그인 상태에서 `claude -p` 실행 | 가능 | [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md), 실행 1이 API 키 없이 종료 코드 0으로 끝났습니다. | 2026-12-02 | 3.6, 4.3의 실습을 API 키 없이 진행할 수 있습니다. 문서에 따르면 `--bare` 모드는 구독 로그인과 `CLAUDE_CODE_OAUTH_TOKEN`을 읽지 않으므로 실습 안내서에서 `--bare`를 사용하지 않습니다. |
| 1-2 | `--output-format json`의 출력 | 가능 | [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md), [CLI reference](https://code.claude.com/docs/en/cli-reference.md), 실행 1의 출력에 `type: result`, `subtype: success`, `is_error`, `result`, `session_id`, `stop_reason`, `num_turns`, `total_cost_usd`, `usage`, `permission_denials`가 들어 있었습니다. | 2026-12-02 | `stop_reason`과 `num_turns`를 관찰하는 활동으로 1.1(agentic loop)을 보조할 수 있고, `session_id`로 1.7 실습을 이어 갈 수 있습니다. `total_cost_usd`는 문서상 클라이언트 추정치이며 구독 요금과 무관하다고 안내해야 합니다. |
| 1-3 | `--json-schema`의 출력 | 가능 | [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md), [CLI reference](https://code.claude.com/docs/en/cli-reference.md), 실행 2의 출력에 `structured_output: {"category": "billing", "urgency": "medium"}`이 들어 있었고 `num_turns`는 2, `stop_reason`은 `tool_use`였습니다. | 2026-12-02 | 4.3 실습에 그대로 사용할 수 있습니다. 문서에 따르면 유효한 구조화 출력을 만들지 못하면 `structured_output` 필드가 없으므로, 4.4 실습에서 필드의 존재를 확인하는 검증 단계를 넣을 수 있습니다. 최종 `stop_reason`이 `tool_use`로 나온 점은 API의 `stop_reason` 설명과 다르게 보일 수 있으므로 교안에서 둘을 같은 것으로 설명하지 않습니다. |
| 1-4 | `-p` 실행에서 `--resume`과 `--fork-session` | 가능 | [Manage sessions](https://code.claude.com/docs/en/sessions.md), 실행 3이 이전 대화의 내용("OK")을 기억했고 새 `session_id`를 받았습니다. | 2026-12-02 | 1.7 실습을 headless 방식으로도 진행할 수 있습니다. |
| 2-1 | `.claude/agents/*.md`의 형식과 frontmatter | 가능 | [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-02 | 필수 항목은 `name`, `description`이고, 선택 항목은 `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `effort`, `isolation`, `omitClaudeMd` 등입니다. 본문이 시스템 프롬프트가 됩니다. 1.2, 1.3, 2.3 실습에 사용합니다. |
| 2-2 | subagent 정의 위치와 우선순위 | 가능 | [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-02 | 관리형 설정, `--agents`, `.claude/agents/`, `~/.claude/agents/`, plugin 순서로 우선합니다. |
| 2-3 | `--agents` 옵션 | 가능 | [CLI reference](https://code.claude.com/docs/en/cli-reference.md), [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-02 | JSON으로 세션 한정 subagent를 정의합니다. 문서로만 확인했고 실행하지는 않았으므로, 실습에 넣으려면 리허설에서 확인해야 합니다. |
| 2-4 | 내장 Explore subagent | 가능 | [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-02 | Edit, Write, NotebookEdit이 없고 Bash와 MCP 도구는 쓸 수 있는 탐색 agent이고, CLAUDE.md와 git status를 읽지 않고 시작합니다. 탐색 깊이(quick, medium, very thorough)를 지정받습니다. 5.4 실습에 사용합니다. |
| 2-5 | subagent에 컨텍스트가 전달되는 방식 | 가능 | [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md), [Subagents in the SDK](https://code.claude.com/docs/en/agent-sdk/subagents.md) | 2026-12-02 | fork가 아닌 subagent는 대화 기록 없이 시작하고, 부모가 전달하는 것은 Agent 도구의 프롬프트 문자열뿐입니다. CLAUDE.md는 로드됩니다(Explore, Plan 제외). fork는 대화를 복사합니다. 1.3의 핵심 내용과 일치합니다. |
| 2-6 | 시험 가이드 용어의 현행 이름 | 가능 | [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md), [Tools reference](https://code.claude.com/docs/en/tools-reference.md), [Subagents in the SDK](https://code.claude.com/docs/en/agent-sdk/subagents.md), [Work with sessions](https://code.claude.com/docs/en/agent-sdk/sessions.md) | 2026-12-02 | 'Task 도구'는 v2.1.63에서 `Agent` 도구로 이름이 바뀌었고 `Task(...)` 표기는 별칭으로 동작합니다. SDK에는 `AgentDefinition`이 그대로 있고, `allowedTools`(TypeScript)와 `allowed_tools`(Python), `forkSession`과 `fork_session` 옵션이 있습니다. CLI의 대응 옵션은 `--allowedTools`와 `--fork-session`입니다. `glossary.md`의 대응표에 반영해야 합니다. |
| 3-1 | settings 파일의 hooks 설정 형식과 위치 | 가능 | [Hooks reference](https://code.claude.com/docs/en/hooks.md), [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide.md) | 2026-12-02 | 이벤트, matcher 그룹, handler의 3단계로 중첩합니다. 위치는 `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, 관리형 정책, plugin, skill과 subagent의 frontmatter입니다. |
| 3-2 | `PreToolUse`와 `PostToolUse` 이벤트 | 가능 | [Hooks reference](https://code.claude.com/docs/en/hooks.md) | 2026-12-02 | 두 이벤트 모두 subagent 안의 도구 호출에서도 발생하며, 입력에 `agent_id`와 `agent_type`이 들어갑니다. |
| 3-3 | 도구 호출 차단 방법 | 가능 | [Hooks reference](https://code.claude.com/docs/en/hooks.md) | 2026-12-02 | 종료 코드 2로 끝내면 차단되고 stderr가 사유로 Claude에 전달됩니다. 종료 코드 0과 JSON의 `hookSpecificOutput.permissionDecision: "deny"`로도 차단합니다. 그 밖의 종료 코드는 차단하지 않는 오류입니다. 1.4, 1.5 실습에 사용합니다. |
| 3-4 | 도구 입력과 출력의 수정 | 가능 | [Hooks reference](https://code.claude.com/docs/en/hooks.md) | 2026-12-02 | `PreToolUse`의 `updatedInput`으로 입력 전체를 바꿀 수 있고, `PostToolUse`의 `updatedToolOutput`으로 Claude가 보는 출력을 바꿀 수 있습니다. 출력 교체는 도구가 이미 실행된 뒤라는 점을 교안에 명시해야 합니다. 1.5의 데이터 정규화 실습에 사용합니다. |
| 3-5 | Agent SDK hooks와의 차이 | 가능 | [Intercept and control agent behavior with hooks](https://code.claude.com/docs/en/agent-sdk/hooks.md) | 2026-12-02 | SDK hooks는 `options.hooks`에 등록하는 콜백 함수이고, Claude Code hooks는 settings 파일에 적는 셸 명령 등의 handler입니다. 이벤트 이름과 결정 필드(`permissionDecision` 등)는 같은 체계를 씁니다. SDK도 `settingSources`가 켜져 있으면 settings 파일의 hooks를 함께 실행합니다. 1.5를 B 분류로 두는 근거입니다. |
| 4-1 | `SKILL.md`의 frontmatter | 가능 | [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) | 2026-12-02 | `name`, `description`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `hooks`, `paths` 등이 있습니다. `allowed-tools`는 skill을 호출한 그 턴 동안만 권한 확인 없이 쓸 수 있는 도구를 지정합니다. 3.2 실습에 사용합니다. |
| 4-2 | `.claude/commands/`의 현재 지위 | 가능 | [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) | 2026-12-02 | 맞춤 명령은 skill에 통합되었습니다. `.claude/commands/` 파일은 계속 동작하고 `name`, `paths`를 제외한 같은 frontmatter를 받습니다. 같은 이름이면 skill이 우선합니다. 교안은 skill을 기본으로 가르치고 commands는 이전 형식으로 소개합니다. |
| 5-1 | 메모리 파일의 계층 | 가능 | [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) | 2026-12-02 | 관리형 정책(macOS `/Library/Application Support/ClaudeCode/CLAUDE.md` 등), 사용자(`~/.claude/CLAUDE.md`), 프로젝트(`./CLAUDE.md` 또는 `./.claude/CLAUDE.md`), 로컬(`./CLAUDE.local.md`)의 4계층입니다. 파일은 서로 덮어쓰지 않고 이어 붙여집니다. 3.1 실습에 사용합니다. |
| 5-2 | `@경로` 가져오기 | 가능 | [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) | 2026-12-02 | 상대 경로는 가져오는 파일을 기준으로 해석하고, 재귀 가져오기는 최대 4단계입니다. 프로젝트 밖의 파일을 가져오면 승인 대화상자가 나타납니다. |
| 5-3 | `.claude/rules/`의 `paths` frontmatter | 가능 | [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) | 2026-12-02 | 규칙 파일에서 읽는 frontmatter는 `paths` 하나뿐이고, glob 패턴과 일치하는 파일을 다룰 때만 규칙이 적용됩니다. 3.3 실습에 사용합니다. |
| 5-4 | `/memory`와 `/compact` 명령 | 가능 | [Commands](https://code.claude.com/docs/en/commands.md), [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) | 2026-12-02 | `/memory`는 메모리 파일을 열고 편집하며 auto memory를 켜고 끕니다. `/compact [instructions]`는 대화를 요약해서 컨텍스트를 비우고, 프로젝트 루트의 CLAUDE.md는 compaction 뒤에 다시 주입됩니다. 5.1 실습에 사용할 수 있습니다. |
| 6-1 | plan mode의 진입 방법과 용도 | 가능 | [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) | 2026-12-02 | `Shift+Tab`, 프롬프트 앞의 `/plan`, `claude --permission-mode plan`으로 진입합니다. 파일을 읽고 계획을 쓰지만 소스를 편집하지 않으며, 계획을 승인하면 편집 모드로 바뀝니다. 3.4 실습에 사용합니다. |
| 6-2 | `--continue`, `--resume`, `--fork-session`, `/branch` | 가능 | [Manage sessions](https://code.claude.com/docs/en/sessions.md), [CLI reference](https://code.claude.com/docs/en/cli-reference.md), 실행 3 | 2026-12-02 | `--continue`는 현재 디렉터리의 최근 세션을, `--resume`은 선택기나 ID, 이름으로 세션을 엽니다. `--fork-session`은 새 세션 ID로 복사본을 만들며, 세션 안에서는 `/branch`가 같은 역할을 합니다. 별도 프로세스로 fork하면 '이 세션에서 허용' 권한은 이어지지 않습니다. |
| 7-1 | `.mcp.json`의 프로젝트 범위 설정 | 가능 | [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) | 2026-12-02 | 프로젝트 루트의 `.mcp.json`을 버전 관리에 넣어 팀이 공유합니다. 대화형 세션에서는 사용 전에 승인을 묻고, `claude mcp reset-project-choices`로 선택을 초기화합니다. |
| 7-2 | `.mcp.json`의 환경 변수 확장 | 가능 | [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) | 2026-12-02 | `command`, `args`, `env`, `url`, `headers`에 `${VAR}`와 `${VAR:-default}`를 쓸 수 있습니다. 값이 없고 기본값도 없으면 경고를 내고 문자 그대로 사용합니다. |
| 7-3 | 사용자 범위와 로컬 범위 설정의 위치 | 가능 | [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) | 2026-12-02 | 사용자 범위와 로컬 범위(기본값) 모두 `~/.claude.json`에 저장됩니다. MCP의 로컬 범위가 `.claude/settings.local.json`과 다르다는 점을 교안에서 짚어야 합니다. |
| 7-4 | `claude mcp add` 명령 | 가능 | [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) | 2026-12-02 | stdio 서버는 `claude mcp add [옵션] <이름> -- <명령> [인자...]` 형식이고, `--scope local|project|user`로 범위를 정합니다. `claude mcp list`, `get`, `remove`, `/mcp`로 관리합니다. |
| 7-5 | MCP 도구 결과의 `isError` 플래그 | 가능 | [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) | 2026-12-02 | 명세는 프로토콜 오류와 도구 실행 오류를 구분하고, 도구 실행 오류를 `isError: true`로 결과에 담아 모델이 스스로 고치게 하도록 권고합니다. 2.2의 근거 문서입니다. |
| 7-6 | API 키 없이 로컬에서 실행하는 간단한 MCP 서버의 공식 권장 방법 | 조건부 가능 | [Build an MCP server (2026-07-28)](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server.md), [Build an MCP server (2025-11-25)](https://modelcontextprotocol.io/docs/2025-11-25/develop/build-server.md), [SDKs](https://modelcontextprotocol.io/docs/2026-07-28/sdk.md) | 2026-12-02 | 공식 Python SDK를 `uv add "mcp[cli]"`로 설치하고 stdio로 실행하는 방법이며, Python 3.10 이상이 필요합니다. 현행 문서(2026-07-28)는 `FastMCP` 대신 `from mcp.server import MCPServer`와 `ToolError`를 사용하고, `FastMCP`는 2025-11-25판 문서에 나옵니다. 이 방법은 3회차의 기본 실습에는 쓰지 않고 실습 3-1의 심화 과제에서만 씁니다(7-7행 참조). `ToolError`가 `isError: true`로 바뀌는지와 Claude Code 2.1.318에서 이 서버가 연결되는지는 실행하지 않아서 확인하지 못했습니다. |
| 7-7 | 표준 라이브러리만으로 만든 stdio MCP 서버의 연결 | 가능 | 3회차 실습 안내서 작성 중의 대화형 실행, [MCP 명세의 stdio 전송](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio.md) | 2026-12-03 | 강사 제공 서버가 Claude Code 2.1.318에 프로토콜 2026-07-28로 연결되었고, Python 3.9에서 추가 설치 없이 동작했습니다. 3회차 실습에는 Python 3.10과 uv가 필요하지 않으며, 두 가지는 공식 SDK를 쓰는 심화 과제에만 필요합니다. |
| 7-8 | `.mcp.json`에 등록한 서버의 승인 화면 | 가능 | 3회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 프로젝트 서버를 처음 만나면 사용 여부를 묻는 화면이 나오고, 처음 선택된 항목은 서버를 쓰지 않고 계속하는 항목입니다. 승인 기록은 작업 폴더의 `.claude/settings.local.json`에 저장됩니다. |
| 7-9 | 값이 설정되지 않은 환경 변수의 확장 | 가능 | 3회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 서버는 연결된 것으로 표시되고, `/mcp`와 `claude mcp list`에 누락된 환경 변수의 경고가 나옵니다. |
| 7-10 | `isError` 결과의 화면 표시와 전달 | 가능 | 3회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 평소에는 도구 호출이 한 줄로 접혀 보이고, `Ctrl+O`의 상세 화면에서 오류의 본문이 보입니다. 본문에 담은 오류의 종류와 재시도 가능 여부가 Claude에게 전달되어, 일시적 오류만 재시도했습니다. 과업 2.2를 방식 A로 유지하는 근거입니다. |
| 7-11 | MCP 도구 호출의 승인 질문 | 가능 | 3회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | manual 모드에서는 MCP 도구를 호출할 때마다 승인 질문이 나옵니다. 다시 묻지 않도록 하는 항목을 고르면 작업 폴더의 `.claude/settings.local.json`에 허용 규칙이 저장됩니다. |
| 7-12 | 모호한 도구 설명이 도구 선택에 미치는 영향 | 조건부 가능 | 3회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 요청에 번호의 형식이 드러나면 두 도구의 설명이 같아도 8건을 모두 맞혔습니다. 숫자만 주면 도구는 이름대로 골랐지만 입력 값을 잘못 채워서 8건이 모두 실패했습니다. 실습 3-2는 도구를 잘못 고르는 현상이 아니라 입력을 잘못 채우는 현상을 관찰하게 합니다. |
| 7-13 | `claude mcp add`의 기본 범위와 저장 위치 | 가능 | 임시 홈 폴더에서의 실행 | 2026-12-03 | 범위를 지정하지 않으면 로컬 범위에 등록됩니다. 사용자 범위와 로컬 범위는 모두 홈 폴더의 `.claude.json`에 저장됩니다. 실제 홈 폴더에서의 등록과 대화형 화면의 표시는 확인하지 못했습니다. |
| 8-1 | Agent SDK의 공식 인증 수단 | 불가 | [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview.md), [Quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart.md), [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance.md) | 2026-12-02 | Quickstart는 Claude Console의 API 키(`ANTHROPIC_API_KEY`)나 클라우드 제공자 인증을 안내하고, Legal and compliance는 Agent SDK를 쓰는 개발자가 API 키 인증을 사용해야 한다고 적습니다. API 키가 없는 이 과정에서는 SDK 코드 실습을 하지 않고 B 또는 C 분류로 유지합니다. |
| 8-2 | 본인의 구독 OAuth로 Agent SDK를 쓰는 것이 약관상 허용되는지 | 미확인 | [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance.md) | 2026-12-02 | 문서는 OAuth를 구독자의 Claude Code와 Anthropic 앱의 일반적 사용 용도로 설명하고, Pro, Max, Ultra 요금제의 사용량 한도가 "Claude Code와 Agent SDK의 일반적인 개인 사용"을 전제로 한다고 적습니다. Team 플랜 시트로 SDK를 쓰는 경우를 명시한 문장은 찾지 못했으므로 결론을 내리지 않습니다. |
| 9-1 | GitHub Actions에서 Claude Code를 실행할 때의 인증 수단 | 조건부 가능 | [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md), [Authentication](https://code.claude.com/docs/en/authentication.md) | 2026-12-02 | 저장소 secret으로 `ANTHROPIC_API_KEY` 또는 `CLAUDE_CODE_OAUTH_TOKEN`을 사용합니다. OAuth 토큰은 `claude setup-token`으로 만드는 1년짜리 토큰이며 Team 플랜에서도 쓸 수 있습니다. 다만 토큰이 만든 사람의 구독에 묶이고, 저장소 관리자 권한과 GitHub App 설치가 필요합니다. 여러 저장소가 공유할 secret에는 API 키를 권장합니다. `claude setup-token`은 실행하지 않았습니다. 3.6의 주 실습은 로컬 `claude -p`로 두고, GitHub Actions 구성은 심화 과제로 두는 것이 적절합니다. |
| 10-1 | Team 플랜 시트에 Claude Code가 포함되는지 | 가능 | [Use Claude Code with your Team or Enterprise plan](https://support.claude.com/en/articles/11845131-use-claude-code-with-your-team-or-enterprise-plan), [What is the Team plan?](https://support.claude.com/en/articles/9266767-what-is-the-team-plan), [Plans & pricing](https://claude.com/pricing) | 2026-12-02 | 도움말 문서는 Claude Code가 모든 Team 플랜 시트에 포함되고 Premium 시트가 더 많은 사용량을 제공한다고 적습니다. |
| 10-2 | Premium 시트의 사용량 한도가 회차당 실습 2개에 충분한지 | 미확인 | [What is the Team plan?](https://support.claude.com/en/articles/9266767-what-is-the-team-plan), [Plans & pricing](https://claude.com/pricing), [Manage costs effectively](https://code.claude.com/docs/en/costs.md) | 2026-12-02 | 문서는 Premium 시트가 Pro의 세션당 사용량의 6.25배(Standard는 1.25배)이고 모든 모델에 걸친 주간 한도가 있다고만 적고, 절대량은 공개하지 않습니다. 실측으로 haiku의 한 단어 응답 1회에도 입력 토큰 41,555개가 캐시 생성으로 처리되었으므로, `-p` 호출마다 기본 부담이 있습니다. 2단계 시범 회차에서 `/usage`로 실습 전후의 사용량을 측정해야 합니다. 한도 초과 시에는 관리자가 usage credits를 켤 수 있으며, Team 플랜의 월간 API 크레딧은 Claude Code에 쓸 수 없습니다. |
| 10-3 | 조직 관리자가 hooks와 MCP 서버를 제한하는 관리형 설정 | 가능 | [Configure server-managed settings](https://code.claude.com/docs/en/server-managed-settings.md), [Control MCP server access for your organization](https://code.claude.com/docs/en/managed-mcp.md), [Hooks reference](https://code.claude.com/docs/en/hooks.md), [All settings](https://code.claude.com/docs/en/settings-reference.md) | 2026-12-02 | Team 플랜에서는 Owner가 claude.ai 관리 화면의 server-managed settings로 설정을 배포할 수 있습니다. hooks는 `allowManagedHooksOnly`(사용자, 프로젝트, 로컬, plugin hooks 차단)와 `disableAllHooks`로, MCP는 `allowedMcpServers`, `deniedMcpServers`, `allowManagedMcpServersOnly`, `managedMcpServers`로 제한합니다. `managed-mcp.json`은 server-managed settings로 배포할 수 없고 장비에 직접 설치해야 합니다. |
| 10-4 | 이 컴퓨터가 로그인한 Team 조직의 현재 관리형 설정 | 가능 | 로컬 파일 `~/.claude/remote-settings.json`의 내용이 비어 있었습니다(키 0개). | 2026-12-02 | 확인한 날짜 기준으로 이 조직은 server-managed settings로 hooks나 MCP를 제한하지 않습니다. 수강생이 다른 조직에 속하거나 관리자가 설정을 바꾸면 달라지므로, 개강 전에 수강생 조직의 관리자에게 다시 확인합니다. |
| 11-1 | `stop_reason`의 근거 문서 | 가능 | [Stop reasons and fallback](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons.md) | 2026-12-02 | `end_turn`, `max_tokens`, `tool_use`, `pause_turn`, `refusal` 등의 의미와 처리 방법을 설명합니다. 1.1의 근거 문서입니다. |
| 11-2 | agentic loop의 근거 문서 | 가능 | [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works.md), [How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop.md) | 2026-12-02 | 클라이언트 도구는 애플리케이션이 루프를 돌려야 한다는 점(요청, 실행, 결과 보고의 반복)을 설명합니다. |
| 11-3 | `tool_choice`의 근거 문서 | 가능 | [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md) | 2026-12-02 | `auto`(도구가 있을 때 기본값), `any`, `tool`, `none`(도구가 없을 때 기본값)의 네 가지입니다. 일부 모델과 설정은 `any`와 `tool`을 지원하지 않는다는 문장이 있으므로 문항 해설에 반영합니다. |
| 11-4 | tool use를 통한 구조화 출력의 근거 문서 | 가능 | [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works.md), [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md), [Strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use.md) | 2026-12-02 | 도구 스키마가 출력 모양을 강제한다는 설명과 함께, 현행 API에는 `output_config.format`의 JSON outputs와 `strict: true`의 strict tool use가 별도로 있습니다. 4.3 교안은 시험 가이드의 tool use 방식과 현행 기능을 함께 소개합니다. |
| 11-5 | Message Batches API의 근거 문서 | 가능 | [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing.md) | 2026-12-02 | 모든 사용량이 표준 가격의 50%로 청구되고, 대부분 1시간 안에 끝나며, 24시간 안에 처리되지 않으면 만료되고, 결과는 생성 후 29일 동안 받을 수 있습니다. `custom_id`는 `^[a-zA-Z0-9_-]{1,64}$` 형식입니다. 4.5의 계산 문제에 사용합니다. |
| 11-6 | 프롬프트 엔지니어링(few-shot, 명시적 기준)의 근거 문서 | 가능 | [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md), [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview.md) | 2026-12-02 | 'Be clear and direct'와 'Use examples effectively' 절이 있고, 예시를 `<example>` 태그로 감싸고 3~5개를 쓰라고 권합니다. 4.1, 4.2의 근거 문서입니다. |
| R-1 | 대화형 세션이 시작하는 권한 모드 | 조건부 가능 | 2회차 대화형 리허설(`.omc/reviews/week-02-rehearsal.md`), [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) | 2026-12-02 | 리허설 계정의 대화형 세션은 auto mode로 시작했고, 이 상태에서는 파일을 만드는 단계가 승인 질문 없이 차단되었습니다. 새 Team 계정의 기본값은 확인하지 못했습니다. 모든 실습은 `claude --permission-mode default`로 시작하고 상태 표시줄의 `manual mode on`을 확인합니다. |
| R-2 | 계획 승인 화면의 선택지 | 가능 | 2회차 대화형 리허설 | 2026-12-02 | Claude Code 2.1.318의 화면에는 승인하고 auto mode로 진행, 승인하고 편집마다 직접 확인, 계획을 고치도록 지시의 세 가지가 나왔고, 공식 문서에 나오는 선택지 이름 일부는 화면에 없었습니다. 교안과 안내서는 선택지를 이름이 아니라 기능으로 안내합니다. 2026-12-04의 재확인(`.omc/reviews/week-02-rehearsal-3.md`)에서는 계획을 고치도록 지시하는 항목에 여러 줄을 한 번에 붙여 넣을 수 있었고, 고친 계획은 같은 계획 파일에 다시 쓰였으며 같은 승인 화면이 다시 나왔습니다. |
| R-3 | 경로별 규칙이 불러와졌는지 확인하는 방법 | 가능 | 2회차 대화형 리허설 | 2026-12-02 | 경로별 규칙은 불러온 뒤에도 `/context all`의 Memory files 목록에 나오지 않고, 도구 호출 아래의 `Loaded .claude/rules/...` 줄로만 확인됩니다. 시작할 때 불러오는 CLAUDE.md와 가져온 파일은 Memory files 목록에 나옵니다. |
| R-4 | Explore subagent와 팀 규칙 | 조건부 가능 | 2회차 대화형 리허설, [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-02 | 문서는 Explore가 CLAUDE.md를 읽지 않고 시작한다고 설명하지만, 리허설에서는 탐색 중에 경로별 규칙이 불러와졌고 CLAUDE.md의 내용이 요약에 인용되었습니다. 반드시 지켜야 하는 조건은 위임 지시나 skill 본문에 직접 적도록 안내합니다. |
| R-5 | 새로 만든 skill이 목록에 나타나는 시점 | 가능 | 2회차 대화형 리허설 | 2026-12-02 | 세션을 시작할 때 없던 `.claude/skills/` 폴더에 만든 skill은 `/reload-skills`를 실행한 뒤에 목록에 나타났습니다. |
| R-6 | 실습 한 개가 소모하는 구독 사용량 | 가능 | 2회차 대화형 리허설의 `/usage` 측정 | 2026-12-02 | 실습 한 개에 5시간 한도가 약 10%p, 주간 한도가 약 1~2%p 늘었습니다. 다른 작업이 같은 계정을 함께 사용한 상태에서 잰 값이므로 상한입니다. 10-2행의 미확인 항목에 대한 첫 측정값이며, 수업을 시작할 때 `/usage`로 남은 한도를 확인하도록 안내합니다. |
| R-7 | 내용 검색 도구 Grep과 파일 이름 검색 도구 Glob의 기본 제공 여부 | 조건부 가능 | [Tools reference](https://code.claude.com/docs/en/tools-reference.md), 1회차 교안 작성 중의 headless 실행 | 2026-12-03 | macOS, Linux, WSL에서는 두 도구가 기본 도구 목록에 없고 Claude가 Bash의 `grep`과 `find`로 같은 일을 합니다. Windows에서는 기본으로 들어 있습니다. Claude Code 2.1.318(macOS)의 실제 도구 목록에도 두 도구가 없었습니다. 두 도구를 `--allowedTools`로 켜더라도 화면에는 둘 다 `Search`로 표시되었습니다. 실습 1-1의 도구 사용 기록표는 도구 이름이 아니라 내용 검색, 파일 이름 검색, 파일 읽기의 구분을 기준으로 작성합니다. |
| R-8 | 세션을 재개할 때의 권한 모드와 종료 화면 | 가능 | 1회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | `claude --resume <이름> --permission-mode default`로 재개하면 manual 모드로 열렸습니다. `/exit`로 종료하면 세션 ID를 사용한 재개 명령이 화면에 안내됩니다. 재개할 때에도 권한 모드 옵션을 다시 붙이도록 안내합니다. |
| R-9 | 로그인한 계정의 종류를 확인하는 방법 | 가능 | 1회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | `/status` 화면의 `Login method`에 `Claude Team account`가 표시되었습니다. 실습 1-1의 환경 점검에서 이 값을 확인합니다. |
| R-10 | 1회차 실습 한 개가 소모하는 구독 사용량 | 가능 | 1회차 실습 안내서 작성 중의 `/usage` 측정 | 2026-12-03 | 실습 1-1과 1-2는 각각 5시간 한도의 약 3~5%p를 소모했습니다. 다른 작업이 같은 계정을 함께 사용한 상태에서 잰 값이므로 상한입니다. |
| R-11 | 사전 학습 자료의 설치, 첫 실행 설정, 로그인 화면 | 미확인 | [Authentication](https://code.claude.com/docs/en/authentication.md), [Security](https://code.claude.com/docs/en/security.md), [Advanced setup](https://code.claude.com/docs/en/setup.md) | 2026-12-03 | 제작용 컴퓨터의 계정을 로그아웃할 수 없어서 설치, 첫 실행의 설정 화면, 로그인 방식 선택 화면, 로그인과 신뢰 확인 화면의 순서는 실행으로 확인하지 못했습니다. `course/prework.md`는 공식 문서를 근거로 적었고, 신뢰 확인 화면(`No, exit`가 처음 선택됨)과 `/status`의 `Login method`는 대화형 실행에서 확인한 문구입니다. Windows의 설치와 화면도 확인하지 못했습니다. |
| R-12 | 같은 세션에서 이어지는 탐색 과제의 도구 호출 표시 | 조건부 가능 | 1회차 독립 리허설(`.omc/reviews/week-01-rehearsal.md`), 수정 뒤 대화형 재확인 | 2026-12-03 | 같은 세션에서 앞 과제가 파일 목록을 이미 받아 두면 다음 과제가 도구 없이 답했습니다. `/clear` 뒤에는 테스트 파일 목록이 `Bash(find ...)`, 내용 검색이 `Bash(grep ...)`로 실행되어 화면에서 구분할 수 있었습니다. 접힌 줄은 두 과제 모두 `Searched for 1 pattern`이어서 `Ctrl+O`의 상세 기록으로만 구분됩니다. 실습 1-1의 3단계 앞에 `/clear`를 둡니다. |
| R-13 | 세션 도중에 처음 만든 subagent 정의 파일의 반영 | 조건부 가능 | 4회차 실습 안내서 작성 중의 대화형 실행, [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) | 2026-12-03 | 공식 문서는 정의 파일이 몇 초 안에 반영된다고 설명하지만, 세션 도중에 처음 만든 `.claude/agents/`의 subagent는 같은 세션에서 찾지 못한다는 오류가 나왔고, 다시 시작한 뒤에 동작했습니다. 실습 4-1은 subagent를 만든 뒤에 Claude Code를 다시 시작합니다. 2026-12-05의 재리허설에서 실습 4-1은 다시 시작하지 않았을 때 같은 오류(`Agent type 'order-investigator' not found`)가 한 번 더 나왔습니다. 반면에 실습 6-2는 시작할 때부터 `.claude/agents/` 폴더가 있는 상태였고, 세션 도중에 만든 subagent가 다시 시작하지 않아도 호출되었습니다. 폴더가 세션을 시작할 때 있었는지에 따라 달라진다는 설명은 가설이며 확인되지 않았습니다. 두 실습 모두 subagent를 만든 뒤에 다시 시작하는 절차를 유지합니다. |
| R-14 | `/agents` 명령 | 불가 | 4회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | Claude Code 2.1.318에서는 이 명령의 설정 화면이 제거되었다는 안내만 나옵니다. subagent는 정의 파일을 직접 열어서 확인합니다. |
| R-15 | 대화형 세션에서 subagent가 실행되는 방식과 병렬 실행의 표시 | 가능 | 4회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | subagent는 기본으로 백그라운드에서 실행되고, 메인 대화가 끝날 때까지 스스로 기다립니다. 두 개를 함께 시작하면 화면에 두 subagent가 나란히 표시됩니다. subagent가 MCP 도구를 호출할 때의 승인 질문에는 어느 subagent의 호출인지가 표시됩니다. |
| R-16 | subagent의 실패와 도구 제한이 메인 대화에 전달되는 방식 | 가능 | 4회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 정의 파일에 보고 형식을 적어 두면, 실패의 종류와 재시도 횟수, 부분 결과, 도구가 없어서 하지 못한 일이 메인 대화에 전달되었습니다. |
| R-17 | PreToolUse hook이 도구 호출을 차단했을 때의 화면 | 가능 | 4회차 실습 안내서 작성 중의 대화형 실행, [Hooks reference](https://code.claude.com/docs/en/hooks.md) | 2026-12-03 | 종료 코드 2로 차단하면 manual 모드에서도 승인 질문 없이 도구가 실행되지 않았다는 표시와 hook이 돌려준 사유가 화면에 나옵니다. |
| R-18 | 세션 도중에 만든 hooks 설정의 반영 | 가능 | 4회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | 세션 도중에 처음 만든 `.claude/settings.json`의 hooks는 다시 시작하지 않아도 `/hooks` 화면에 나타나고 동작했습니다. |
| R-19 | PostToolUse hook으로 도구 결과를 바꾸는 기능 | 가능 | 4회차 실습 안내서 작성 중의 대화형 실행, [Hooks reference](https://code.claude.com/docs/en/hooks.md) | 2026-12-03 | `updatedToolOutput`으로 MCP 도구의 결과에 들어 있는 날짜 형식을 바꾸자 Claude가 바뀐 값을 받았습니다. 과업 1.5의 데이터 정규화를 실습 4-2의 기본 흐름에 넣었습니다. |
| R-20 | 지시만으로 지키게 한 환불 한도 | 조건부 가능 | 4회차 실습 안내서 작성 중의 대화형 실행 | 2026-12-03 | CLAUDE.md의 지시만 둔 상태에서 평소에는 한도가 지켜졌지만, 확인할 수 없는 승인 메시지를 대화에 붙여 넣자 한도를 넘는 환불이 실행되었습니다. hook으로 강제한 뒤에는 같은 메시지를 넣어도 차단되었습니다. 실습 4-2는 이 비교를 기본 흐름으로 사용합니다. |
| R-21 | 4회차 실습 한 개가 소모하는 구독 사용량 | 가능 | 4회차 실습 안내서 작성 중의 `/usage` 측정 | 2026-12-03 | 실습 4-1은 5시간 한도의 약 11%p, 실습 4-2는 약 8%p를 소모했습니다. 다른 작업이 같은 계정을 함께 사용한 상태에서 잰 값이므로 상한입니다. |
| R-22 | `--json-schema`에 스키마를 넘기는 방식 | 가능 | 5회차 실습 안내서 작성 중의 headless 실행, [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) | 2026-12-03 | 스키마를 JSON 문자열로 넘기는 방식이 동작했습니다. 파일 경로로 넘기는 방식은 시험하지 않았습니다. 실습 5-2는 실행 스크립트가 스키마 파일을 읽어서 인자로 넘기고, 문서의 본문은 표준 입력으로 넘깁니다. 수강생은 긴 명령을 직접 입력하지 않습니다. |
| R-23 | 내장 도구를 모두 끈 상태의 구조화 출력 | 가능 | 5회차 실습 안내서 작성 중의 headless 실행 | 2026-12-03 | `--tools ""`로 내장 도구를 모두 꺼도 `structured_output`이 돌아왔습니다. 실습 5-2의 추출 실행에 사용합니다. |
| R-24 | 모순된 스키마로 실행했을 때의 결과 | 가능 | 5회차 실습 안내서 작성 중의 headless 실행 | 2026-12-03 | `structured_output` 필드 없이 실행이 끝났습니다. 실습 5-2의 실행 스크립트는 이 필드가 없으면 결과를 저장하지 않고, 검증 스크립트의 첫 규칙은 그다음 단계로 필수 필드가 모두 있는지를 확인합니다. |
| R-25 | 필드 설명이 없는 스키마의 날짜 값 | 조건부 가능 | 5회차 실습 안내서 작성 중의 headless 실행 | 2026-12-03 | 필드 설명이 없는 스키마로는 월/일/년 순서의 날짜가 원문 그대로 나오는 일이 잦았고, 스키마를 통과했습니다. 필드에 설명을 넣거나 검증에서 발견한 오류를 되돌려 주면 `YYYY-MM-DD` 형식으로 고쳐졌습니다. 실습 5-2는 설명이 없는 스키마로 시작해서 수강생이 검증과 재시도를 겪게 합니다. |
| R-26 | 5회차 실습 한 개가 소모하는 구독 사용량 | 가능 | 5회차 실습 안내서 작성 중의 `/usage` 측정 | 2026-12-03 | 실습 5-1은 5시간 한도의 약 10%p 이내, 실습 5-2는 약 3%p를 소모했습니다. 다른 작업이 같은 계정을 함께 사용한 상태에서 잰 값이므로 상한입니다. 실습 5-2의 추출 실행은 작은 모델로 고정했습니다. |
| R-27 | 변경을 적용한 세션의 자기 리뷰와 별도 실행의 독립 리뷰 | 가능 | 6회차 실습 안내서 작성 중의 실행 | 2026-12-03 | 작성자의 실행에서 변경을 적용한 세션은 요청서를 그대로 따른 결함(환불 한도의 경계 조건)을 리뷰에서 지적하지 않았고, 기준 문서를 받은 `claude -p`의 독립 리뷰는 그 결함을 지적했습니다. 독립 리허설에서는 두 리뷰가 모두 그 문제를 언급했지만 판단이 달랐습니다. 자기 리뷰는 요청대로 구현한 것으로 받아들였고, 독립 리뷰는 정책 위반으로 판단했습니다. 두 리뷰는 대화의 맥락뿐 아니라 모델과 읽을 수 있는 자료도 달랐으므로, 차이의 원인을 맥락 하나로 단정할 수 없습니다. 자기 리뷰도 두 번의 실행에서 모두 여러 건을 지적했습니다. 실습 6-1은 같은 문제에 대한 두 리뷰의 판단 근거를 비교하게 합니다. 2026-12-04의 재리허설(`.omc/reviews/week-06-rehearsal-2.md`)에서는 자기 리뷰에도 같은 기준 문서와 심각도 기준을 주었고, 두 리뷰가 그 결함을 모두 high로 판단했습니다. 차이는 자기 리뷰가 표 아래에 덧붙인 문장(요청서를 근거로 정책 문서를 고칠 수도 있다고 한 문장)에만 남았습니다. 세 실행에서 공통으로 관찰된 것은 두 가지입니다. 변경을 적용한 직후에 Claude가 스스로 알린 문제에는 그 결함이 한 번도 없었고, 요청서를 보지 못한 독립 리뷰는 매번 정책만을 근거로 판단했습니다. 독립 리뷰의 심각도는 실행마다 medium과 high로 달랐습니다. 한 번의 실행만으로는 차이가 안정적으로 관찰되지 않으므로, 실습 6-1의 3단계는 세 실행의 기록(`review-runs.md`)과 수강생의 실행을 함께 비교하게 합니다. |
| R-28 | 파일별 패스와 파일 사이의 통합 패스 | 가능 | 6회차 실습 안내서 작성 중의 실행 | 2026-12-03 | 여러 파일을 함께 보아야 드러나는 결함 두 개가 파일별 패스에서는 낮은 확신도의 추측으로만 나오거나 나오지 않았고, 통합 패스에서는 높은 확신도로 보고되었습니다. 변경 묶음의 파일이 네 개뿐이어서 한 번에 전체를 보는 리뷰도 두 결함을 찾았으며, 안내서는 이 점을 그대로 밝힙니다. |
| R-29 | 이전 리뷰 결과를 넘겨서 하는 추가 변경의 리뷰 | 가능 | 6회차 실습 안내서 작성 중의 실행 | 2026-12-03 | 이전 결과를 함께 넘기자 해결된 지적, 남아 있는 지적, 새로 생긴 지적이 구분되어 나왔습니다. |
| R-30 | 파일 읽기 도구만 가진 subagent에 대한 위임 | 조건부 가능 | 6회차 실습 안내서 작성 중의 실행 | 2026-12-03 | 위임 지시에 폴더의 이름만 주면 subagent가 파일의 목록을 볼 수 없어서 자료를 찾지 못했습니다. 위임 지시에 파일의 경로를 명시해야 합니다. |
| R-31 | 출처에 관한 지시가 없는 종합 보고서 | 가능 | 6회차 실습 안내서 작성 중의 실행 | 2026-12-03 | 출처에 관한 지시 없이 만든 보고서는 기준 기간이 달라서 생긴 수치의 차이를 한 값으로 줄이고 두 자료가 서로 맞는다고 적었습니다. 출처와 기준 기간, 발행 날짜를 요구한 뒤에는 두 값이 모두 출처와 함께 남았습니다. 실습 6-2는 이 비교를 사용합니다. 2026-12-05의 재리허설(`.omc/reviews/week-06-rehearsal-3.md`)까지 합치면, 출처 지시가 없는 보고서에서 값이 한 개로 줄어든 것은 네 번의 실행 가운데 세 번입니다. 값이 줄지 않은 실행에서도 하위 에이전트의 보고에는 두 값이 모두 있었고, 값이 줄어든 곳은 메인 대화가 보고서를 종합하는 단계였습니다. 실습 6-2는 값이 줄지 않은 수강생에게 강사가 다른 실행의 보고서를 보여 주는 절차를 둡니다. |
| R-32 | 6회차 실습 한 개가 소모하는 구독 사용량 | 가능 | 6회차 실습 안내서 작성 중의 `/usage` 측정 | 2026-12-03 | 실습 6-1은 5시간 한도의 약 15%p, 실습 6-2는 약 7%p를 소모했습니다. 다른 작업이 같은 계정을 함께 사용한 상태에서 잰 값이므로 상한입니다. 리뷰 실행은 작은 모델로 고정했습니다. |
| R-33 | hook이 실패했을 때의 차단(`onFailure`) | 가능 | 4회차 재리허설(`.omc/reviews/week-04-rehearsal-2.md`) | 2026-12-04 | Claude Code 2.1.318에서 PreToolUse hook의 handler에 `"onFailure": "block"`을 적은 상태로 세 가지 실패를 시험했습니다. `"command"`의 프로그램을 찾지 못한 경우와 스크립트가 종료 코드 1로 끝난 경우에는 승인 질문 없이 `PreToolUse:Bash hook error: failed; blocking because onFailure is "block"`으로 호출이 막혔습니다. `"args"`의 스크립트 경로가 틀린 경우에는 Python이 종료 코드 2로 끝나므로 이 설정과 상관없이 막혔습니다. 이 설정이 없을 때 실패한 hook이 호출을 통과시키는지는 실행하지 않았고, 공식 문서의 설명을 근거로 합니다. |
| R-34 | 상세 기록 화면(`Ctrl+O`)의 이동 키와 응답의 경계 | 조건부 가능 | 1회차 재리허설(`.omc/reviews/week-01-rehearsal-2.md`) | 2026-12-05 | Claude Code 2.1.318의 상세 기록 화면에서 `?`를 누르면 키 목록이 나옵니다. tmux에서 시험한 결과, `{`와 `}`는 바로 위나 아래의 프롬프트 줄로 이동했고, `PageUp`과 `Ctrl+U`는 반 화면씩, `b`와 `Ctrl+B`는 한 화면씩, `↑`와 `k`는 한 줄씩 움직였으며, `g`와 `Home`은 맨 위로 갔습니다. `Shift+↑`와 `Alt+↑`는 움직이지 않았습니다. 실제 맥북의 터미널 앱과 한글 입력 상태에서 이 키들이 동작하는지는 확인하지 못했습니다. 이 화면의 시각 표시는 프롬프트마다 마지막 답 위에 한 번만 나오므로, 한 응답에 함께 든 도구 호출과 여러 응답에 걸친 도구 호출을 화면으로 구분할 수 없습니다. 실습 1-1의 5단계는 이 점을 반영해서 바퀴 수를 범위로 적게 합니다. |
| R-35 | 한국어 프롬프트에 대한 영어 응답 | 조건부 가능 | 3회차와 4회차의 재리허설(`.omc/reviews/week-03-rehearsal-2.md`, `week-04-rehearsal-3.md`) | 2026-12-05 | 2026-12-05의 재리허설 네 건은 모두 Claude Code의 시작 화면에 `Opus 5.5`가 표시된 세션에서 실행했고, 그 가운데 두 건에서 응답의 일부가 영어로 나왔습니다. 실습 3-2의 5단계에서는 서버 파일을 읽은 뒤의 설명과 마지막 보고가 영어였고, 실습 4-1의 2단계에서는 subagent 보고의 첫 줄이 영어였습니다. `Fable 5.2`로 표시된 2026-12-03의 실행에서는 관찰되지 않았지만, 모델의 차이가 원인인지는 확인하지 못했습니다. "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력하자 승인 질문 없이 한국어 보고가 나왔습니다. 모든 실습 안내서의 문제 해결 표에 이 대응을 넣었습니다. |

## 출처 목록

| 번호 | 자료 | URL | 종류 | 라이선스 | 확인 날짜 |
|---|---|---|---|---|---|
| S01 | Claude Code Docs 색인 | https://code.claude.com/docs/llms.txt | 공식 문서 | 해당 없음 | 2026-12-02 |
| S02 | Run Claude Code programmatically | https://code.claude.com/docs/en/headless.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S03 | CLI reference | https://code.claude.com/docs/en/cli-reference.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S04 | Create custom subagents | https://code.claude.com/docs/en/sub-agents.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S05 | Run agents in parallel | https://code.claude.com/docs/en/agents.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S06 | Tools reference | https://code.claude.com/docs/en/tools-reference.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S07 | Hooks reference | https://code.claude.com/docs/en/hooks.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S08 | Automate actions with hooks | https://code.claude.com/docs/en/hooks-guide.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S09 | Extend Claude with skills | https://code.claude.com/docs/en/skills.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S10 | Commands | https://code.claude.com/docs/en/commands.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S11 | How Claude remembers your project | https://code.claude.com/docs/en/memory.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S12 | Choose a permission mode | https://code.claude.com/docs/en/permission-modes.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S13 | Manage sessions | https://code.claude.com/docs/en/sessions.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S14 | Common workflows | https://code.claude.com/docs/en/common-workflows.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S15 | Interactive mode | https://code.claude.com/docs/en/interactive-mode.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S16 | Glossary | https://code.claude.com/docs/en/glossary.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S17 | Connect Claude Code to tools via MCP | https://code.claude.com/docs/en/mcp.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S18 | Settings files and precedence | https://code.claude.com/docs/en/settings.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S19 | All settings | https://code.claude.com/docs/en/settings-reference.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S20 | Authentication | https://code.claude.com/docs/en/authentication.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S21 | Claude Code GitHub Actions | https://code.claude.com/docs/en/github-actions.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S22 | Deploy managed settings | https://code.claude.com/docs/en/managed-settings.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S23 | Configure server-managed settings | https://code.claude.com/docs/en/server-managed-settings.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S24 | Control MCP server access for your organization | https://code.claude.com/docs/en/managed-mcp.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S25 | Manage costs effectively | https://code.claude.com/docs/en/costs.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S26 | Legal and compliance | https://code.claude.com/docs/en/legal-and-compliance.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S27 | Agent SDK overview | https://code.claude.com/docs/en/agent-sdk/overview.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S28 | Agent SDK Quickstart | https://code.claude.com/docs/en/agent-sdk/quickstart.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S29 | How the agent loop works | https://code.claude.com/docs/en/agent-sdk/agent-loop.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S30 | Subagents in the SDK | https://code.claude.com/docs/en/agent-sdk/subagents.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S31 | Intercept and control agent behavior with hooks | https://code.claude.com/docs/en/agent-sdk/hooks.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S32 | Work with sessions (Agent SDK) | https://code.claude.com/docs/en/agent-sdk/sessions.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S33 | Get structured output from agents | https://code.claude.com/docs/en/agent-sdk/structured-outputs.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S34 | Configure permissions (Agent SDK) | https://code.claude.com/docs/en/agent-sdk/permissions.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S35 | MCP 문서 색인 | https://modelcontextprotocol.io/llms.txt | 공식 문서 | 해당 없음 | 2026-12-02 |
| S36 | Tools (MCP 명세 2026-07-28) | https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S37 | Build an MCP server (2026-07-28) | https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S38 | Build an MCP server (2025-11-25) | https://modelcontextprotocol.io/docs/2025-11-25/develop/build-server.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S39 | MCP SDKs | https://modelcontextprotocol.io/docs/2026-07-28/sdk.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S40 | Claude Developer Platform 문서 색인 | https://platform.claude.com/llms.txt | 공식 문서 | 해당 없음 | 2026-12-02 |
| S41 | Stop reasons and fallback | https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S42 | How tool use works | https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S43 | Tool use with Claude | https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S44 | Define tools | https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S45 | Handle tool calls | https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S46 | Strict tool use | https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S47 | Structured outputs | https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S48 | Batch processing | https://platform.claude.com/docs/en/build-with-claude/batch-processing.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S49 | Prompt engineering overview | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S50 | Prompting best practices | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S51 | Plans & pricing | https://claude.com/pricing | 공식 문서 | 해당 없음 | 2026-12-02 |
| S52 | What is the Team plan? | https://support.claude.com/en/articles/9266767-what-is-the-team-plan | 공식 문서 | 해당 없음 | 2026-12-02 |
| S53 | Use Claude Code with your Team or Enterprise plan | https://support.claude.com/en/articles/11845131-use-claude-code-with-your-team-or-enterprise-plan | 공식 문서 | 해당 없음 | 2026-12-02 |
| S54 | CCA-F 공식 시험 가이드 v1.1 | `sources/official/exam_guide_sjcdn.pdf` | 공식 가이드 | 해당 없음 | 2026-12-02 |
| S55 | Best practices for Claude Code | https://code.claude.com/docs/en/best-practices.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S56 | Explore the context window | https://code.claude.com/docs/en/context-window.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S57 | How Claude Code works | https://code.claude.com/docs/en/how-claude-code-works.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S58 | Set up Claude Code in a monorepo or large codebase | https://code.claude.com/docs/en/large-codebases.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S59 | Security | https://code.claude.com/docs/en/security.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S60 | Explore the .claude directory | https://code.claude.com/docs/en/claude-directory.md | 공식 문서 | 해당 없음 | 2026-12-02 |
| S61 | Intro to Claude | https://platform.claude.com/docs/en/intro | 공식 문서 | 해당 없음 | 2026-12-03 |
| S62 | Using the Messages API | https://platform.claude.com/docs/en/build-with-claude/working-with-messages | 공식 문서 | 해당 없음 | 2026-12-03 |
| S63 | What is the Model Context Protocol (MCP)? | https://modelcontextprotocol.io/docs/getting-started/intro | 공식 문서 | 해당 없음 | 2026-12-03 |
| S64 | Context windows | https://platform.claude.com/docs/en/build-with-claude/context-windows | 공식 문서 | 해당 없음 | 2026-12-03 |
| S65 | Terminal guide for new users | https://code.claude.com/docs/en/terminal-guide.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S66 | Advanced setup | https://code.claude.com/docs/en/setup.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S67 | Installing uv (uv 저장소는 MIT와 Apache-2.0의 이중 라이선스입니다) | https://docs.astral.sh/uv/getting-started/installation/ | 제3자 | MIT | 2026-12-03 |
| S68 | Architecture overview (MCP) | https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S69 | MCP 명세 2026-07-28: 버전과 호환성 | https://modelcontextprotocol.io/specification/2026-07-28/basic/lifecycle.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S70 | MCP 명세 2026-07-28: Discovery | https://modelcontextprotocol.io/specification/2026-07-28/server/discover.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S71 | MCP 명세 2026-07-28: 기본 프로토콜 개요 | https://modelcontextprotocol.io/specification/2026-07-28/basic/index.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S72 | MCP 명세 2025-11-25: Lifecycle | https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S73 | Define success criteria and build evaluations | https://platform.claude.com/docs/en/test-and-evaluate/develop-tests.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S74 | Reduce hallucinations | https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S75 | Code Review | https://code.claude.com/docs/en/code-review.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S76 | Review locally with /code-review | https://code.claude.com/docs/en/code-review-local.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S77 | Read and request reviews on a pull request | https://code.claude.com/docs/en/code-review-pull-requests.md | 공식 문서 | 해당 없음 | 2026-12-03 |
| S78 | Citations | https://platform.claude.com/docs/en/build-with-claude/citations.md | 공식 문서 | 해당 없음 | 2026-12-03 |

제3자 자료는 아직 교안에 활용하지 않았으므로 이 표에 없습니다. 활용할 때마다 MIT, Apache-2.0, CC-BY-4.0, CC0 가운데 해당하는 라이선스와 함께 추가합니다.

## 실습 방식 분류에 대한 권고

선행 확인 결과, 계획서 3.2절의 분류는 대부분 유지할 수 있습니다. 구독 계정으로 `claude -p`, `--output-format json`, `--json-schema`, `--resume --fork-session`이 모두 실행되었으므로 B 분류의 대체 실습은 계획대로 진행할 수 있습니다. Agent SDK의 공식 인증 수단이 API 키이므로 SDK 코드를 직접 실행하는 실습은 두지 않습니다. 다만 아래 과업은 분류를 바꾸는 것이 사실에 더 맞습니다.

| 과업 | 현재 | 권고 | 이유 |
|---|---|---|---|
| 2.1 | B | A | 수강생이 Claude Code로 만드는 로컬 MCP 서버의 도구 이름, 설명, 입력 스키마가 Claude가 실제로 읽는 도구 인터페이스입니다. SDK나 API의 개념을 다른 기능으로 대신하는 것이 아니라 같은 대상을 직접 설계하는 실습이 됩니다(7-4, 7-6). |
| 2.2 | B | A | MCP 명세의 `isError`는 Claude Code가 연결하는 MCP 서버에 그대로 적용되므로, 2.4의 로컬 서버에서 오류 응답을 직접 구현하고 관찰할 수 있습니다(7-5). 단, `ToolError`가 `isError: true`로 바뀌는지는 리허설에서 확인해야 하고, 확인에 실패하면 B로 되돌립니다. |
| 2.3 | C | B | 에이전트별 도구 배분은 subagent의 `tools`와 `disallowedTools`로 체험할 수 있습니다(2-1). `tool_choice` 자체는 Claude Code에 대응 옵션이 없으므로 교안에서 개념으로 설명합니다. |
| 5.1 | C | B | 긴 대화의 핵심 정보 보존은 `/compact [instructions]`, `/context`, compaction 뒤에도 다시 주입되는 프로젝트 CLAUDE.md로 체험할 수 있습니다(5-4). API에서 대화 기록을 직접 관리하는 방식과의 차이는 `## 대신하는 개념` 절에 적습니다. |

아래 과업은 분류를 유지하되 실습 설계에 반영할 사항이 있습니다.

- 1.1(C 유지): `--output-format json`의 `stop_reason`과 `num_turns`를 관찰하는 짧은 시연을 개념 설명에 붙일 수 있습니다. 실행 2처럼 구조화 출력을 쓸 때 최종 `stop_reason`이 `tool_use`로 나오는 경우가 있어서 API의 루프 종료 조건과 혼동할 수 있으므로, B로 바꾸지 않고 C로 유지합니다.
- 2.4(A 유지): 3회차의 실습은 표준 라이브러리만으로 동작하는 강사 제공 서버를 쓰므로 추가 설치가 필요하지 않습니다(7-7행). Python 3.10 이상과 uv는 공식 SDK를 쓰는 심화 과제에만 필요합니다.
- 3.6(B 유지): 주 실습은 로컬 `claude -p`와 `--json-schema`로 진행하고, `CLAUDE_CODE_OAUTH_TOKEN`을 쓰는 GitHub Actions 구성은 저장소 관리 권한이 있는 개발 직군의 심화 과제로 둡니다(9-1).
- 1.5(B 유지): Claude Code hooks는 셸 명령 handler이고 SDK hooks는 콜백 함수라는 차이를 `## 대신하는 개념` 절에 적습니다(3-5).
- 4.5(C 유지): Message Batches API는 API 키가 필요하므로 계획대로 50% 비용과 24시간 처리 기한을 사용하는 계산 문제로 다룹니다(11-5).
- 사용량: Premium 시트의 한도가 실습 2개에 충분한지는 확인하지 못했습니다(10-2). 2단계 시범 회차에서 `/usage`로 실제 소모량을 측정한 뒤 회차별 실습 분량을 조정합니다.
