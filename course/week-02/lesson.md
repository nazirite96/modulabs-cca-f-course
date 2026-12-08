# 2회차. Claude Code 설정과 작업 방식

> 다루는 과업: 3.1, 3.2, 3.3, 3.4, 3.5, 5.4 | 기준: 공식 시험 가이드 v1.1, Claude Code 2.1.318

## 학습 목표

이 회차를 마치면 수강생은 다음을 할 수 있습니다.

1. 팀 규칙, 개인 취향, 특정 디렉터리의 규칙을 각각 어느 수준의 CLAUDE.md나 규칙 파일에 두어야 하는지 판단하고, 지시가 적용되지 않을 때 `/memory`와 `/context all`로 원인을 찾을 수 있습니다.
2. 여러 디렉터리에 흩어진 파일에 적용할 규칙을 `paths` glob 패턴이 들어 있는 규칙 파일에 정의하고 그 규칙을 언제 불러오는지 설명할 수 있습니다.
3. 팀이 함께 쓰는 skill(필요할 때 불러 쓰는 작업 설명서)과 명령을 저장소에 두고, frontmatter의 `context: fork`, `allowed-tools`, `argument-hint`가 각각 무엇을 바꾸는지 설명할 수 있습니다.
4. 작업의 범위가 얼마나 넓고 얼마나 불확실한지 보고 plan mode(변경 전에 탐색과 계획만 수행하는 방식)와 직접 실행 가운데 하나를 고르고 그 근거를 말할 수 있습니다.
5. 결과가 기대와 다를 때 입력과 기대 출력의 예시, 먼저 만든 테스트, 사전 질문으로 작업을 다듬고, 긴 탐색에서 기록 파일과 subagent(별도 컨텍스트에서 일하고 요약만 돌려주는 하위 에이전트)로 사실을 잃지 않게 관리할 수 있습니다.

## 왜 중요한가

다온상점 고객지원팀은 Claude Code를 쓰기 시작한 지 한 달이 되었습니다. 그런데 같은 저장소에서 같은 요청을 해도 결과가 사람마다 다릅니다. 선임 담당자가 요청하면 날짜가 `2026-11-03`처럼 나오는데, 새로 온 팀원이 요청하면 `2026.11.03`이 섞여 나옵니다. 어떤 세션에서는 환불 정책을 확인한 뒤 코드를 고치지만 다른 세션에서는 정책 문서를 열어 보지도 않습니다.

원인은 대개 모델의 능력보다 설정을 어디에 두었는지에 있습니다. 선임 담당자의 규칙이 자기 컴퓨터의 개인 설정에만 들어 있으면 그 규칙은 다른 사람에게 전달되지 않습니다. 반대로 모든 규칙을 한 파일에 몰아 두면 환불 코드와 상관없는 작업에서도 모델이 환불 규칙을 매번 읽어 정작 중요한 지시가 묻힙니다.

작업 방식도 결과를 좌우합니다. 여러 파일에 걸친 수정을 계획 없이 시키면 되돌리는 일이 생기고 한 대화에서 탐색을 오래 이어 가면 앞서 찾은 사실이 흐려집니다. 이 회차는 무엇을 어디에 적어 두고 어떤 순서로 일을 맡길지 정하는 기준을 다룹니다. 이 결정은 코드를 직접 쓰지 않는 사람도 내려야 하는 설계 판단입니다.

## 핵심 개념

### CLAUDE.md의 계층과 적용 범위

CLAUDE.md는 Claude Code가 읽는 지시 파일입니다. 같은 이름의 파일을 여러 위치에 둘 수 있고 위치에 따라 지시를 받는 대상이 달라집니다. 집에 붙여 둔 개인 메모와 사무실 게시판의 공지를 떠올리면 쉽습니다. 개인 메모는 나만 보고 게시판 공지는 사무실에 들어오는 사람 모두가 봅니다.

| 수준 | 위치 | 지시를 받는 사람 | 다온상점의 예 |
|---|---|---|---|
| 관리형 정책 | macOS의 `/Library/Application Support/ClaudeCode/CLAUDE.md` 등 | 조직의 모든 사용자 | 회사 공통 보안 지침 |
| 사용자 | `~/.claude/CLAUDE.md` | 나 혼자, 내 모든 프로젝트 | "설명은 짧게 해 달라" 같은 개인 취향 |
| 프로젝트 | 저장소의 `./CLAUDE.md` 또는 `./.claude/CLAUDE.md` | 버전 관리로 저장소를 받은 팀 전체 | 날짜 형식, 금액 단위, 테스트 명령 |
| 로컬 | 저장소의 `./CLAUDE.local.md` | 나 혼자, 이 프로젝트에서만 | 내가 쓰는 시험용 주문 번호 |

버전 관리는 git 같은 도구로 파일의 변경 기록을 남기고 팀과 공유하는 일입니다. 로컬 파일은 `.gitignore`(버전 관리에서 제외할 파일의 목록)에 추가해서 저장소에 올라가지 않게 합니다.

이 파일은 서로 덮어쓰지 않고 모두 이어 붙은 채로 Claude의 컨텍스트(Claude가 한 번에 볼 수 있는 정보의 범위)에 들어갑니다. 따라서 두 파일에 서로 모순되는 지시가 있으면 Claude가 어느 쪽을 따를지 보장할 수 없습니다.

불러오는 시점도 다릅니다. Claude Code를 실행한 디렉터리와 그 위쪽 디렉터리의 CLAUDE.md는 시작할 때 불러옵니다. 반면 하위 디렉터리(예: `src/api/CLAUDE.md`)의 파일은 Claude가 그 디렉터리의 파일을 읽거나 쓰거나 고칠 때 비로소 불러옵니다.

```mermaid
flowchart TD
    A[세션 시작] --> B[시작할 때 불러옴]
    B --> B1[관리형 정책 CLAUDE.md]
    B --> B2[사용자 ~/.claude/CLAUDE.md]
    B --> B3[프로젝트 CLAUDE.md와 paths 없는 규칙 파일]
    B --> B4[로컬 CLAUDE.local.md]
    A --> C[필요할 때 불러옴]
    C --> C1[하위 디렉터리의 CLAUDE.md: 그 디렉터리의 파일을 다룰 때]
    C --> C2[paths가 있는 규칙 파일: 일치하는 파일을 다룰 때]
```

마지막으로 CLAUDE.md는 Claude가 읽고 따르려는 지침을 담은 파일이며 그 지침을 반드시 지키게 만드는 설정은 아닙니다. "환불은 5만 원을 넘지 않는다"처럼 예외 없이 지켜야 하는 규칙은 4회차에서 다룰 hooks(정해진 시점에 스크립트를 자동으로 실행하는 장치)로 강제해야 합니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)

### 가져오기로 CLAUDE.md 나누기

CLAUDE.md 안에 `@경로`를 적으면 그 파일의 내용을 함께 불러옵니다. 이것을 가져오기(import)라고 부릅니다. 다온상점에는 이미 `docs/policies/`에 정책 문서가 있으므로 같은 내용을 다시 쓰지 않고 가져오기로 연결합니다.

```markdown
# 다온상점 고객지원 도구
- 테스트 실행: python3 -m unittest discover -s tests
- 날짜는 YYYY-MM-DD 문자열로 저장하고 출력합니다.
- 금액은 원 단위 정수로 다룹니다.
- 환불 정책: @docs/policies/refund-policy.md
```

- 1행은 사람이 읽도록 붙인 파일의 제목입니다.
- 2행은 Claude가 자기 작업을 확인할 때 쓸 테스트 명령을 알려 줍니다.
- 3행과 4행에는 코드만 읽어서는 알 수 없는 팀의 결정을 적었습니다.
- 5행의 `@docs/policies/refund-policy.md`는 환불 정책 문서를 이 파일과 함께 불러오라는 뜻입니다.

가져오기는 디렉터리마다 필요한 문서만 고르는 데에도 씁니다. 예를 들어 API 담당자는 `src/api/CLAUDE.md`에 환불 정책만, 추출 기능 담당자는 `src/extraction/CLAUDE.md`에 개인정보 지침만 연결합니다.

```markdown
- 환불 금액을 다루는 코드는 다음 정책을 따릅니다: @../../docs/policies/refund-policy.md
```

- 이 한 줄은 `src/api/CLAUDE.md`에 적는 예이며 `../../`는 `src/api/`에서 두 단계 위인 저장소 최상위를 가리킵니다.

위 예처럼 상대 경로는 작업 디렉터리가 아니라 가져오기를 적은 파일의 위치를 기준으로 해석합니다. 가져온 파일 안에서 다시 다른 파일을 가져올 수 있는데 최대 네 단계까지입니다. 가져온 파일도 함께 불러오므로 가져오기로 파일을 정리해도 컨텍스트 사용량은 줄지 않습니다. 공식 문서는 CLAUDE.md 하나를 200줄 이하로 유지하고 일부 경로에만 필요한 지시는 경로별 규칙으로 옮기라고 안내합니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)

### 지시가 적용되지 않을 때 진단하기

"규칙을 적었는데 따르지 않는다"는 문제는 두 경우로 나눠서 봅니다. 파일을 불러오지 않은 경우와, 불러왔지만 지시가 모호하거나 충돌하는 경우입니다.

| 확인 순서 | 사용하는 명령 | 확인하는 것 |
|---|---|---|
| 1 | `/context all` | 출력의 Memory files 목록에 시작할 때 불러와야 할 CLAUDE.md가 들어 있는지 확인합니다. 그런 파일이 목록에 없으면 Claude는 그 파일을 볼 수 없습니다. 경로별 규칙과 하위 디렉터리의 CLAUDE.md는 이 목록이 아니라 `Loaded` 줄로 확인합니다(아래 문단). |
| 2 | `/memory` | 사용자 수준과 프로젝트 수준의 CLAUDE.md 위치를 나열하고 고른 파일을 편집기로 엽니다. 아직 없는 파일도 목록에 나오며 고르면 그 파일이 새로 만들어집니다. |
| 3 | `/memory`의 auto memory 폴더 | auto memory(Claude가 사용자의 정정과 선호를 스스로 적어 두는 메모)는 로컬 세션에서 기본으로 켜져 있고 컴퓨터마다 따로 저장됩니다. 이 컴퓨터에만 있는 메모 때문에 동작이 달라지지 않았는지 확인합니다. |
| 4 | 파일 위치 점검 | 지시가 개인 파일(`~/.claude/CLAUDE.md`, `CLAUDE.local.md`)에 있는지, 팀이 받는 프로젝트 파일에 있는지 확인합니다. |
| 5 | 내용 점검 | "깔끔하게"처럼 확인할 수 없는 표현이나 다른 파일과 모순되는 지시가 있는지 확인합니다. |

Memory files 목록에는 시작할 때 불러온 CLAUDE.md와 그 파일이 가져온 파일이 나타납니다. 하위 디렉터리의 CLAUDE.md는 시작할 때 불러오지 않으므로 이 목록에 나오지 않습니다. `paths`가 있는 경로별 규칙도 마찬가지이며 Claude Code 2.1.318에서는 규칙을 불러온 뒤에도 Memory files 목록이 바뀌지 않았습니다. Claude가 일치하는 파일을 읽으면 그 도구 호출 줄 바로 아래에 `Loaded .claude/rules/api-policy.md` 같은 줄이 표시됩니다. 이런 파일을 불러왔는지는 이 줄로 확인합니다.

다온상점의 사례에서 두 사람이 `/context all`을 비교했더니, 둘 다 프로젝트 CLAUDE.md는 불러왔지만 날짜 규칙은 선임 담당자의 `~/.claude/CLAUDE.md`에만 있었습니다. 그 규칙을 프로젝트 CLAUDE.md로 옮겨 저장소에 올리면 해결됩니다. 각자의 사용자 파일에 복사하게 하면 규칙이 바뀔 때마다 사람마다 다시 맞춰야 합니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-02)

### 규칙 디렉터리와 경로별 규칙

CLAUDE.md가 길어지면 주제별 파일로 나눠 `.claude/rules/` 디렉터리에 둘 수 있습니다. 예를 들어 `testing.md`, `api-conventions.md`처럼 한 파일에 한 주제를 담습니다. `paths`가 없는 규칙 파일은 프로젝트 CLAUDE.md와 똑같이 세션을 시작할 때 불러옵니다.

규칙 파일 맨 위의 frontmatter(파일 첫머리에 `---`로 감싸서 적는 설정 항목)에 `paths`를 적으면 그 규칙은 경로가 일치하는 파일을 다룰 때만 불러옵니다. 이것을 경로별 규칙이라고 부릅니다. `paths`에는 glob 패턴(별표로 여러 경로를 한꺼번에 가리키는 표기법)을 적습니다.

```markdown
---
paths:
  - "**/test_*.py"
---
# 테스트 작성 규칙
- 날짜가 들어가는 테스트에는 2026-11-20처럼 고정된 날짜를 씁니다.
- 실패 메시지에 기대값과 실제값을 함께 보여 줍니다.
```

- 1행과 4행의 `---`는 frontmatter의 시작과 끝을 표시합니다.
- 2~3행은 저장소 어디에 있든 이름이 `test_`로 시작하는 파이썬 파일을 다룰 때만 이 규칙을 적용하라는 뜻입니다.
- 5행부터는 Claude가 읽는 규칙의 본문입니다.

| 패턴 | 가리키는 파일 |
|---|---|
| `src/api/**/*` | `src/api/` 아래의 모든 파일(하위 폴더 포함) |
| `src/api/*.py` | `src/api/` 바로 아래의 `.py` 파일(하위 폴더 제외) |
| `**/test_*.py` | 어느 디렉터리에 있든 `test_`로 시작하는 `.py` 파일 |

불러오는 시점은 정확히 알아 두어야 합니다. 현행 문서에 따르면 경로별 규칙은 Claude가 일치하는 파일에 Read, Write, Edit 도구를 쓸 때 불러오며, `cat`처럼 파일 하나를 읽는 명령도 읽기로 셉니다. 즉 파일을 고칠 때뿐 아니라 읽기만 해도 규칙을 불러옵니다. 규칙 파일의 frontmatter에서는 `paths` 하나만 읽습니다. YAML(설정을 `이름: 값` 형태로 적는 문법)이 깨지면 `paths`가 없는 규칙처럼 항상 불러옵니다.

하위 디렉터리의 CLAUDE.md는 그 디렉터리 담당자가 코드 옆에서 관리하기 좋습니다. 경로별 규칙은 루트의 `.claude/rules/`에 모아 두며 테스트 파일처럼 여러 디렉터리에 흩어진 파일에 같은 규칙을 적용할 때 알맞습니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)
> 출처: [Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases.md) (확인: 2026-12-02)

### 명령과 skill

skill은 특정 작업의 절차와 지시를 `SKILL.md` 파일로 묶어 둔 것입니다. CLAUDE.md는 세션마다 읽지만 skill은 이름과 설명만 컨텍스트에 두고 사용할 때 본문 전체를 불러옵니다. 매번 필요한 사실은 CLAUDE.md에, 가끔 실행하는 여러 단계의 절차는 skill에 둡니다.

시험 가이드는 사용자 정의 슬래시 명령(`.claude/commands/`)과 skill(`.claude/skills/`)을 따로 설명합니다. 현행 Claude Code에서는 사용자 정의 명령이 skill로 통합되었습니다. 기존 명령 파일은 계속 동작하며 frontmatter도 `name`과 `paths`를 뺀 나머지 항목을 똑같이 받습니다. 공식 문서는 새로 만들 때는 skill을 권합니다. 두 위치에 같은 이름이 있으면 skill이 실행됩니다.

| 위치 | 경로 | 사용할 수 있는 범위 |
|---|---|---|
| 프로젝트 skill | `.claude/skills/<이름>/SKILL.md` | 이 저장소의 세션에서 사용합니다. 저장소에 올리면 팀 전체가 사용합니다. |
| 개인 skill | `~/.claude/skills/<이름>/SKILL.md` | 내 컴퓨터의 모든 프로젝트 |
| 이전 형식의 프로젝트 명령 | `.claude/commands/<이름>.md` | 이 저장소의 세션에서 사용합니다. 파일 이름이 명령 이름입니다(`classify.md`는 `/classify`). |
| 이전 형식의 개인 명령 | `~/.claude/commands/<이름>.md` | 내 컴퓨터의 모든 프로젝트 |

같은 이름이 개인 위치와 프로젝트 위치에 모두 있으면 개인 skill이 실행되므로 팀 skill을 내 방식대로 바꿔 쓸 때는 개인 위치에 다른 이름으로 만듭니다. skill은 사람이 `/이름`으로 실행할 수도 있고 Claude가 설명을 보고 스스로 불러올 수도 있습니다. 일괄 환불처럼 부작용이 있는 절차에 `disable-model-invocation: true`를 적으면 사람이 입력할 때만 실행됩니다.

> 출처: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) (확인: 2026-12-02)
> 출처: [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory.md) (확인: 2026-12-02)

### skill의 frontmatter: 실행 격리와 도구 권한

다온상점의 새 담당자를 위해 저장소 구조를 요약하는 skill을 만든다고 해 봅시다. 이 작업에서는 파일을 많이 읽고 출력도 깁니다.

```markdown
---
name: repo-summary
description: 저장소의 디렉터리별 역할과 진입점을 요약합니다. 저장소를 처음 볼 때 사용합니다.
argument-hint: [디렉터리]
context: fork
agent: Explore
allowed-tools: Read Grep Glob
---
$ARGUMENTS 디렉터리의 하위 폴더마다 역할을 한 줄로 쓰고,
scripts/의 스크립트가 어떤 모듈을 부르는지 20줄 이내로 정리합니다.
```

- `name`은 입력할 명령 이름(`/repo-summary`)을 정합니다.
- Claude는 `description`을 보고 이 skill을 언제 불러올지 판단합니다.
- `argument-hint`는 명령을 입력할 때 자동 완성 목록에 보이는 인수 안내입니다.
- `context: fork`를 적으면 이 skill이 별도의 subagent에서 실행됩니다.
- `agent: Explore`는 subagent의 종류를 정하는 설정입니다. 여기서는 기본 제공 Explore subagent를 고릅니다. Explore에는 파일을 고치는 Edit, Write 도구가 없지만 셸 명령(Bash)은 쓸 수 있습니다.
- `allowed-tools`에 적은 Read, Grep, Glob은 이 skill을 실행한 턴(메시지를 보내고 Claude가 그 응답을 마칠 때까지) 동안 승인 질문 없이 쓸 수 있습니다.
- 본문의 `$ARGUMENTS`는 `/repo-summary src`처럼 명령 뒤에 입력한 내용으로 바뀝니다.

`context: fork`의 핵심은 격리입니다. skill 본문이 subagent의 작업 지시가 되고 긴 탐색 결과는 subagent 안에 남으며 메인 대화에는 요약만 돌아옵니다. subagent는 메인 대화의 기록을 보지 못하므로 "아까 말한 디렉터리" 같은 지시는 통하지 않습니다. Explore는 CLAUDE.md를 미리 받지 않고 시작합니다. 다만 탐색하면서 파일을 읽으면 그 경로의 규칙이 불러와질 수 있고 CLAUDE.md 파일 자체를 읽을 수도 있어서, 결과에 팀 규칙이 반영되기도 하고 빠지기도 합니다. 반드시 지켜야 하는 조건은 skill 본문에 직접 적습니다. 이름은 비슷하지만 지금까지의 대화를 물려받는 fork subagent와는 다른 기능입니다. 기본값으로는 백그라운드에서 실행되어 결과가 나중에 도착하며 `background: false`를 적으면 결과를 기다립니다.

`allowed-tools`는 시험 가이드와 현행 문서가 서로 다르게 설명합니다. 현행 문서에 따르면 이 항목은 나열한 도구를 승인 질문 없이 쓰도록 미리 허락할 뿐 다른 도구를 쓰는 것은 막지 않습니다. 나열하지 않은 도구에는 평소의 권한 설정(다음 소절의 권한 모드와 권한 규칙)이 적용되며 미리 허락한 권한은 다음 메시지를 보내면 사라집니다. skill이 실행되는 동안 특정 도구를 아예 못 쓰게 하려면 `disallowed-tools`를 쓰고 모든 작업에서 막으려면 권한 설정의 거부 규칙을 씁니다.

> 출처: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) (확인: 2026-12-02)
> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-02)

### 권한 모드

권한 모드는 Claude가 사람에게 묻지 않고 어디까지 행동할 수 있는지를 정하는 설정입니다. plan mode도 권한 모드의 하나이므로, plan mode를 쓰기 전에 전체 모드를 알아 둡니다.

| 모드(설정 값) | 묻지 않고 실행하는 것 | 상태 표시줄 |
|---|---|---|
| manual(`default`) | 작업 디렉터리 안의 파일을 읽는 등의 작업을 합니다. 파일 편집과 대부분의 셸 명령은 먼저 묻습니다. | `⏸ manual mode on` |
| accept edits(`acceptEdits`) | 읽기, 파일 편집, `mkdir` 같은 흔한 파일 명령 | `⏵⏵ accept edits on` |
| plan(`plan`) | 읽기와 탐색을 합니다. 소스 편집은 계획을 승인할 때까지 막힙니다. | `⏸ plan mode on` |
| auto(`auto`) | 대부분의 행동을 실행합니다. 별도의 분류 모델이 위험해 보이는 행동을 검토하고 막습니다. | `⏵⏵ auto mode on` |

공식 문서에 따르면 Claude Code 2.1.283 이상에서 터미널의 대화형 세션은 auto mode로 시작하고(Team 플랜은 관리자가 끄지 않는 한 사용 가능), `claude -p` 실행은 manual로 시작합니다. auto mode는 승인 질문을 줄일 뿐 안전을 보장하지 않으므로, 이 회차의 실습처럼 Claude의 행동을 하나씩 보고 판단할 때는 `claude --permission-mode default`로 시작합니다. 대화 중에 `Shift+Tab`을 누르면 auto에서 manual, accept edits, plan 순서로 모드가 바뀌고 다시 auto로 돌아옵니다. Claude Code 2.1.318에서 확인한 순서도 같았으므로, manual로 시작한 세션에서는 `Shift+Tab`을 두 번 누르면 plan mode가 됩니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-02)

### plan mode와 직접 실행

plan mode에서는 Claude가 파일을 읽고 탐색해 변경 계획만 제안합니다. 사람이 승인하기 전에는 소스를 고치지 않습니다. 직접 실행은 계획 단계 없이 바로 변경하는 방식입니다. 집 공사에 비유하면 plan mode는 견적서를 먼저 받는 것이고 직접 실행은 전구를 바로 가는 것입니다.

plan mode로 들어가는 방법은 세 가지입니다. 상태 표시줄에 `⏸ plan mode on`이 나올 때까지 `Shift+Tab`을 누르거나, 프롬프트 앞에 `/plan`을 붙이거나, `claude --permission-mode plan`으로 처음부터 plan mode에서 시작합니다. 계획 단계에서 Claude는 Plan subagent에 조사를 맡겨 탐색 출력으로 메인 대화가 가득 차지 않게 합니다.

계획이 준비되면 Claude가 진행 방법을 묻습니다. 기능에 따라 선택지는 세 가지로 나뉩니다. 계획을 승인한 뒤 편집마다 묻지 않고 자동으로 진행하는 선택지, 계획을 승인하되 편집마다 직접 확인하는 선택지, 계획을 고치도록 지시하는 선택지입니다. 선택지의 이름은 버전과 계정 설정에 따라 달라질 수 있습니다. 공식 문서는 계획을 고치는 선택지를 "No, keep planning"으로 소개하지만, Claude Code 2.1.318의 리허설 화면에는 이 이름이 없었고 같은 자리에 "Tell Claude what to change"가 나왔습니다. 같은 화면에서 자동으로 진행하는 선택지는 "Yes, and use auto mode", 편집마다 확인하는 선택지는 "Yes, manually approve edits"였습니다. 이름보다 기능을 보고 고릅니다. 계획에 고칠 점이 있으면 계획을 고치도록 지시하는 선택지를 골라 바꿀 내용을 말하거나, `Ctrl+G`로 계획을 편집기에서 직접 고칩니다. 승인 질문이 떠 있을 때 `Shift+Tab`을 누르면 계획이 승인되므로, 빠져나가려면 먼저 `Esc`를 누릅니다.

계획은 파일로 저장되며 압축(대화가 길어지면 Claude Code가 앞부분을 요약해서 공간을 비우는 일) 뒤에도 다시 주입됩니다. 계획 파일은 대화 기록보다 오래 남으므로 여러 모듈에 걸친 긴 작업에서는 이 파일이 기준점이 됩니다.

```mermaid
flowchart TD
    T[작업을 받음] --> Q1{고칠 위치와 방법이 분명한가}
    Q1 -- 예 --> Q2{한두 파일 안에서 끝나는가}
    Q2 -- 예 --> D[직접 실행]
    Q2 -- 아니요 --> P[plan mode]
    Q1 -- 아니요 --> P
    P --> R[계획 검토: 영향 범위, 바꿀 파일, 확인 방법]
    R --> A{계획을 승인하는가}
    A -- 아니요 --> P
    A -- 예 --> E[승인한 계획대로 실행하고 테스트로 확인]
```

실습 2-2에서는 이 판단을 두 작업에 적용합니다. 실패 메시지가 구체적이고 정책 문서에 기준이 있는 실패 테스트 1개는 직접 실행으로 고칩니다. `src/api/`와 `src/extraction/`의 여러 파일에서 날짜 형식이 다르게 나오는 문제는 어디를 바꿀지, 원문을 남길지 같은 결정이 남아 있으므로 plan mode로 영향 범위를 먼저 확인합니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-02)
> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-02)
> 출처: [Explore the context window](https://code.claude.com/docs/en/context-window.md) (확인: 2026-12-02)

### 반복 정제: 예시, 테스트, 사전 질문

첫 결과가 기대와 다를 때 같은 설명을 더 길게, 더 강하게 반복해도 효과가 크지 않습니다. 공식 문서는 Claude가 알 수 없는 정보를 구체적으로 건네라고 권합니다.

첫째, 입력과 기대 출력의 예시를 줍니다. "날짜를 표준 형식으로 바꿔 달라"는 서술은 해석의 여지가 있지만 예시는 그렇지 않습니다. 공식 프롬프트 문서는 출력 형식을 제어할 때 예시가 가장 확실한 방법에 속한다고 소개하고, 일반적인 경우와 경계가 되는 경우를 섞어서 3~5개를 쓰라고 권합니다.

```text
아래처럼 바꾸도록 parse_date와 format_date를 고쳐 줘.
"2026.11.03" -> "2026-11-03"
"2026년 11월 3일" -> "2026-11-03"
"2026-11-03 14:20" -> "2026-11-03"
"11/03/2026" -> "2026-11-03"
```

- 1행에서는 고칠 함수를 이름으로 지정합니다.
- 2~5행에서는 점 구분, 한글 표기, 시각이 붙은 값, 월이 앞에 오는 값을 하나씩 보여 줍니다.

둘째, 테스트처럼 통과와 실패로 답이 나오는 확인 수단을 먼저 만들게 하고 "이 테스트가 통과할 때까지 고쳐 달라"고 합니다. 그러면 Claude가 실패 메시지를 읽고 다시 고치는 과정을 스스로 반복합니다. 일을 마쳤다고 보고할 때는 실행한 명령과 출력을 증거로 함께 달라고 요청합니다.

셋째, 원하는 것이 아직 분명하지 않으면 "명세를 쓸 수 있을 때까지 나에게 질문하고 결과를 SPEC.md에 적어 달라"고 요청해서 먼저 질문을 받습니다. 명세가 완성되면 새 세션에서 그 파일을 기준으로 구현을 맡깁니다.

마지막으로, 공유하는 함수와 그 호출 위치를 함께 바꾸는 것처럼 서로 얽힌 수정은 한 세션에서 한꺼번에 맡기고 관계없는 문제는 하나씩 처리합니다. 같은 내용을 두 번 바로잡았는데도 또 틀리면 `/clear`로 대화를 비우고 알게 된 내용을 담은 새 프롬프트로 다시 시작합니다.

> 출처: [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices.md) (확인: 2026-12-02)
> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-02)
> 출처: [Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases.md) (확인: 2026-12-02)

### 큰 코드베이스를 탐색할 때의 컨텍스트 관리

컨텍스트에는 대화 기록, 읽은 파일, 명령 출력, CLAUDE.md가 모두 들어갑니다. 컨텍스트가 차오르면 Claude Code는 대화를 자동으로 압축합니다. 요약에는 요청과 핵심 코드가 남지만 대화 초반에 준 세부 지시는 사라질 수 있습니다. 시험 가이드는 긴 탐색 세션에서 Claude가 앞서 찾은 구체적인 이름 대신 일반론을 말하기 시작하는 현상을 컨텍스트 저하의 신호로 설명합니다. 아래는 그 모습을 보여 주려고 꾸민 대화입니다.

```text
(탐색 초반) 사용자: 주문 요약의 날짜는 어디서 만들어져?
Claude: src/api/orders.py의 to_display_date가 DISPLAY_DATE_FORMAT으로 만듭니다.
(두 시간 뒤) 사용자: 주문 요약의 날짜 형식은 어디서 정해져?
Claude: 보통 이런 프로젝트에서는 공통 날짜 모듈에서 형식을 정합니다.
```

- 1~2행에서는 파일, 함수, 상수의 이름을 정확히 답합니다.
- 3~4행에서는 같은 질문에 이름 없이 일반론으로 답합니다. 이런 변화가 보이면 대응을 시작할 때입니다.

| 수단 | 하는 일 | 다온상점에서 쓰는 방법 |
|---|---|---|
| subagent 위임 | 별도 컨텍스트에서 탐색하고 요약만 돌려받습니다. | "subagent로 `parse_date`를 부르는 곳을 모두 찾아 파일과 줄 번호만 돌려 달라" |
| 기록 파일 | 주요 결과를 파일에 적어 두고 이후 질문에서 다시 봅니다. | 날짜 출력 위치를 `notes/date-survey.md`에 표로 적게 합니다. |
| `/compact [지시]` | 대화를 요약해서 공간을 비웁니다. 어떤 내용을 중심으로 남길지 지시할 수 있습니다. | `/compact 날짜 출력 위치와 승인한 수정 계획을 남겨 줘` |
| `/clear` | 대화를 비우고 새로 시작합니다. | 날짜 작업을 마치고 배송 정책 작업으로 넘어갈 때 |

subagent는 메인 대화의 기록을 보지 못하므로, 무엇을 찾고 어떤 형식으로 돌려줄지를 위임 지시에 명시합니다. Explore subagent는 CLAUDE.md를 미리 받지 않고 시작합니다. 탐색 중에 읽은 파일에 따라 경로별 규칙이 불러와지거나 CLAUDE.md 파일 자체를 읽을 수는 있지만, 그렇게 되리라고 기대할 수는 없으므로 "`data/`는 제외한다"처럼 반드시 지켜야 하는 조건은 위임 지시에 직접 적습니다. 대화형 세션에서는 Claude가 부르는 subagent가 기본으로 백그라운드에서 실행되어 결과가 나중에 도착하므로, 기록 파일이 생기고 보고가 도착한 뒤에 다음 단계로 넘어갑니다. subagent는 따로 요청을 보내 같은 사용량 한도를 쓰므로, 짧은 조회까지 맡길 필요는 없습니다.

압축 뒤에는 프로젝트 루트의 CLAUDE.md, `paths`가 없는 규칙, 계획 파일을 디스크에서 다시 불러옵니다. 대화로만 준 지시는 요약에 섞이고 경로별 규칙은 해당 파일을 다시 다룰 때까지 빠집니다. 그래서 오래 유지할 지시와 사실은 파일에 둡니다.

같은 원리를 단계 사이의 인계와 장애 복구에도 적용합니다. 이는 특정 기능에 얽매이지 않는 설계 원칙입니다.

- 단계 사이의 인계: 한 단계의 핵심 결과를 요약해서 다음 단계의 지시에 넣습니다. 실습 2-2가 그 예입니다. 탐색 단계에서 `notes/date-survey.md`에 결과를 남기고 계획 단계의 프롬프트는 그 파일을 바탕으로 작성합니다. 다음 단계를 맡은 subagent도 대화를 물려받지 않으므로 이 요약을 지시에 직접 넣습니다.
- 장애 복구: 사용량 한도나 오류로 작업이 멈출 수 있다면 끝낸 항목, 남은 항목, 결정 사항을 정해진 위치의 파일(예: `notes/date-progress.md`)에 계속 기록하게 합니다. 작업을 다시 시작할 때는 그 파일을 먼저 읽게 합니다. 공식 프롬프트 문서도 새 컨텍스트에서 작업을 이어 갈 때 진행 기록 파일과 git 기록부터 확인하게 하라고 권합니다. 여러 에이전트의 상태를 코디네이터가 모아 작업을 재개하는 구조는 4회차의 멀티 에이전트 설계에서 다시 다룹니다.

> 출처: [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md) (확인: 2026-12-02)
> 출처: [Explore the context window](https://code.claude.com/docs/en/context-window.md) (확인: 2026-12-02)
> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-02)
> 출처: [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices.md) (확인: 2026-12-02)
> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-02)

## 판단 기준

### 지시를 어디에 둘 것인가

| 지시의 성격 | 둘 곳 | 이유 |
|---|---|---|
| 팀 모두가 모든 작업에서 지켜야 하는 사실 | 프로젝트 CLAUDE.md | 저장소와 함께 공유되며 세션마다 불러옵니다. |
| 나만의 취향, 모든 프로젝트 공통 | `~/.claude/CLAUDE.md` | 다른 사람에게 영향을 주지 않습니다. |
| 나만의 취향, 이 프로젝트에서만 | `CLAUDE.local.md` | 저장소에 올리지 않습니다. |
| 한 디렉터리에만 해당하고 그 담당자가 관리 | 하위 디렉터리의 CLAUDE.md | 코드 옆에서 함께 관리합니다. |
| 여러 디렉터리에 흩어진 같은 종류의 파일에 해당 | `paths`가 있는 `.claude/rules/` 파일 | 한 파일로 여러 경로를 가리킵니다. |
| 가끔 실행하는 여러 단계의 절차 | `.claude/skills/`의 skill | 쓸 때만 본문을 불러옵니다. |
| 예외 없이 지켜야 하는 규칙 | hooks나 권한의 거부 규칙(4회차) | CLAUDE.md와 skill만으로는 규칙을 강제하지 못합니다. |

### plan mode와 직접 실행

| 상황 | 고를 방식 |
|---|---|
| 오류 메시지가 고칠 위치를 가리키는 한 파일의 버그 | 직접 실행 |
| 함수 하나에 검증 조건 하나 추가 | 직접 실행 |
| 여러 모듈에 걸친 형식 통일, 고칠 파일의 목록을 아직 모름 | plan mode로 영향 범위 확인 뒤 실행 |
| 방법이 여러 가지이고 어느 쪽이 나은지 판단이 필요 | plan mode로 대안 비교 |
| 변경 전에 사람이 검토하고 승인해야 하는 작업 | plan mode |

### 긴 탐색에서 쓰는 수단

| 신호 | 대응 |
|---|---|
| 넓은 검색이나 테스트 전체 실행처럼 출력이 길 것으로 예상됨 | 시작 전에 subagent에 맡기고 요약 형식을 지정합니다. |
| 짧게 끝나는 조회이거나 이미 대화에 있는 내용으로 답할 수 있음 | 위임하지 않고 메인 대화에서 처리합니다. subagent에 맡기면 사용량이 따로 들고 답이 더 좋아지지는 않습니다. |
| 앞서 찾은 구체적인 이름 대신 일반론으로 답하기 시작함 | 핵심 결과를 기록 파일에 적게 하고 무엇에 초점을 둘지 지정해서 `/compact`를 실행합니다. |
| 다음 작업이 지금 작업과 관계없음 | 필요한 내용을 파일에 남긴 뒤 `/clear`로 새로 시작합니다. |
| 같은 정정을 두 번 했는데도 틀림 | `/clear`를 실행하고 그동안 알게 된 내용을 새 프롬프트에 담아 다시 시작합니다. |

## 흔한 오해

| 잘못 알기 쉬운 내용 | 올바른 내용 |
|---|---|
| 프로젝트 CLAUDE.md가 사용자 CLAUDE.md를 덮어쓴다. | 모든 수준의 파일을 이어 붙입니다. 서로 모순되는 지시가 있으면 어느 쪽을 따를지 보장할 수 없으므로 충돌하는 지시를 없애야 합니다. |
| 내 컴퓨터에서 잘 되면 팀원에게도 같은 설정이 적용된다. | `~/.claude/`, `CLAUDE.local.md`, auto memory의 내용은 다른 사람에게 전달되지 않습니다. |
| `@import`로 나누면 컨텍스트 사용량이 줄어든다. | 가져온 파일은 함께 불러오므로 사용량이 그대로입니다. 줄이려면 경로별 규칙이나 skill로 옮깁니다. |
| 경로별 규칙은 파일을 고칠 때만 적용된다. | 현행 문서에 따르면 일치하는 파일을 읽기만 해도 규칙을 불러옵니다. |
| skill의 `allowed-tools`에 적지 않은 도구는 쓸 수 없다. | `allowed-tools`는 승인 없이 쓸 도구를 미리 허락할 뿐입니다. 도구를 막으려면 `disallowed-tools`나 거부 규칙을 씁니다. |
| `context: fork`는 지금까지의 대화를 복사해서 실행한다. | 대화 기록 없이 skill 본문만 받는 subagent에서 실행합니다. |
| `.claude/commands/`는 더 이상 동작하지 않는다. | 계속 동작합니다. 다만 skill로 통합되었고 새로 만들 때는 skill을 권장합니다. |
| Claude Code는 편집하기 전에 항상 승인을 묻는다. | 대화형 세션은 기본적으로 auto mode로 시작하며 대부분의 행동을 승인 요청 없이 실행합니다. 하나씩 승인하려면 manual 모드로 시작합니다. |
| CLAUDE.md에 "반드시"를 강조해서 적으면 규칙이 강제된다. | CLAUDE.md에 적은 내용은 참고하는 맥락일 뿐입니다. 예외 없는 규칙은 hooks로 강제합니다. |

## 시험 가이드와의 연결

### 과업별 요지

- 3.1: 지시를 받을 사람과 범위를 기준으로 사용자, 프로젝트, 디렉터리 수준의 CLAUDE.md를 고르고, 가져오기와 `.claude/rules/`로 긴 지시를 나누며, 적용되지 않는 지시는 불러온 파일 목록을 확인해서 진단합니다.
- 3.2: 팀이 쓰는 절차를 저장소의 skill이나 명령으로 공유하고, 출력이 긴 skill은 `context: fork`로 격리하며, frontmatter로 인수 안내와 도구 권한을 정합니다.
- 3.3: 흩어진 파일에 같은 관례를 적용할 때는 `paths` glob 패턴을 넣은 규칙 파일을 써서 관련 파일을 다룰 때만 규칙을 불러오도록 합니다.
- 3.4: 범위가 넓거나 방법이 여러 가지인 작업은 plan mode로 계획을 먼저 받고, 범위가 분명한 작은 변경은 바로 실행하며, 둘을 이어서 쓸 수도 있습니다.
- 3.5: 글로 쓴 지시가 일관되게 해석되지 않으면 입력과 기대 출력의 예시를 주고, 테스트를 먼저 만들어 실패한 결과를 보며 고쳐 나가고 낯선 영역에서는 구현 전에 질문을 받습니다.
- 5.4: 긴 탐색은 subagent에 맡겨 요약만 받고, 핵심 결과는 기록 파일에 남겨 다음 단계에 인계하며, 진행 상태를 파일로 남겨 중단 뒤에 이어 가고, 컨텍스트가 무거워지면 초점을 정해서 압축합니다.

### 가이드의 서술과 현행 동작이 다른 지점

이 교안의 본문은 현행 동작을 기준으로 썼습니다. 시험 문제는 가이드의 관점에 맞춰 나올 수 있으므로 두 서술을 모두 알아 둡니다. 이 표는 퀴즈와 정리 시간에 다루거나 자습 자료로 읽습니다.

| 항목 | 시험 가이드의 서술 | 현행 Claude Code 문서 | 이 과정에서 다루는 방식 |
|---|---|---|---|
| skill의 `allowed-tools` | skill 실행 중 도구 접근을 제한하는 설정 | 나열한 도구를 그 턴 동안 승인 없이 허락하는 설정이며 다른 도구를 막지 않습니다. 막는 설정은 `disallowed-tools`입니다. | 현행 의미로 설명하고 도구 제한이 목적이면 `disallowed-tools`나 거부 규칙을 고르게 합니다. |
| 경로별 규칙을 불러오는 시점 | 일치하는 파일을 편집할 때 | 일치하는 파일에 Read, Write, Edit 도구를 쓸 때 불러옵니다. 읽기만 해도 불러옵니다. | 실습 2-1에서 파일을 읽기만 했을 때도 규칙이 들어오는지 확인합니다. |
| 명령과 skill | `.claude/commands/`의 명령과 `.claude/skills/`의 skill을 별개로 설명 | 명령은 skill로 통합되었고 기존 명령 파일은 계속 동작합니다. 같은 이름이면 skill이 우선합니다. | 두 위치를 모두 보여 주고 새로 만들 때는 skill을 씁니다. |
| `argument-hint` | 인수 없이 호출하면 필요한 값을 묻게 하는 설정 | 자동 완성 목록에 보이는 인수 안내 | 인수 안내로 설명하고 값이 없을 때 어떻게 할지는 skill 본문에 지시로 적게 합니다. |
| 컨텍스트 관리의 동기 | 컨텍스트 창이 고갈되지 않도록 subagent와 `/compact`를 사용 | 큰 컨텍스트 창과 자동 압축 때문에 공간이 바닥나는 일은 드물다고 설명합니다. 긴 출력을 메인 대화 밖에 두려면 여전히 subagent를 권장하고 관계없는 작업 사이에는 `/clear`를 권합니다. | 공간 부족보다 대화의 초점과 사실 보존을 기준으로 수단을 고르게 합니다. |
| 입출력 예시의 개수 | 2~3개의 구체적인 예시 | 프롬프트 문서는 3~5개를 권합니다. | 일반적인 예시 몇 개로 시작하고 경계 사례가 빠졌으면 예시를 늘립니다. 실습 2-2의 5단계는 일반적인 표기와 함께 모호한 표기, 읽을 수 없는 표기, 날짜가 없는 문서를 넣어 6개를 씁니다. |

> 출처: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) (확인: 2026-12-02)
> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)
> 출처: [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices.md) (확인: 2026-12-02)
> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-02)

### 이 회차의 기능과 가이드 용어의 대응

| 가이드의 용어 | 이 회차에서 사용한 Claude Code 기능 |
|---|---|
| CLAUDE.md 계층 | 관리형 정책, 사용자, 프로젝트, 로컬 CLAUDE.md와 하위 디렉터리 CLAUDE.md |
| `@import` | CLAUDE.md 안의 `@경로` 가져오기 |
| `.claude/rules/`와 glob 패턴 | 규칙 파일의 `paths` frontmatter |
| `.claude/commands/`, `.claude/skills/`, SKILL.md frontmatter | skill과 이전 형식의 명령, `context: fork`, `agent`, `allowed-tools`, `disallowed-tools`, `argument-hint` |
| plan mode, 직접 실행 | 권한 모드, `Shift+Tab`, `/plan`, `--permission-mode plan`과 계획 승인 |
| Explore subagent | 기본 제공 Explore subagent, plan mode의 Plan subagent |
| 스크래치패드 파일, 상태 보존 | 탐색 기록 파일(`notes/date-survey.md`)과 진행 상태 파일 |
| `/memory`, `/compact` | `/memory`, `/context all`, `/compact [지시]`, `/clear` |

## 요약

CLAUDE.md는 위치에 따라 지시를 받는 사람이 정해지며 각 수준의 파일은 서로 덮어쓰지 않고 내용이 이어 붙습니다. 여러 곳에 흩어진 파일의 관례는 `paths`가 있는 규칙 파일로, 가끔 쓰는 절차는 skill로 옮겨서 필요할 때만 불러오게 합니다. skill에 `context: fork`를 적으면 긴 출력이 격리됩니다. 시험 가이드의 서술과 달리 `allowed-tools`는 도구를 제한하지 않고 승인만 생략합니다. 범위가 넓거나 방법이 여러 가지인 작업은 plan mode로 계획을 먼저 검토하고 결과가 어긋나면 서술 대신 예시와 테스트로 다듬습니다. 긴 탐색은 subagent와 기록 파일, 초점을 정한 `/compact`로 관리하고 다음 단계에 넘기거나 작업을 다시 시작할 때 필요한 사실은 파일로 남깁니다.

## 다음 회차 예고

3회차의 주제는 도구 설계와 MCP(외부 시스템의 기능을 AI 도구에 연결하는 공개 표준 규약)입니다. 다온상점의 주문 조회와 환불 기능을 MCP 서버로 연결하고 Claude가 비슷한 도구를 혼동하지 않도록 도구 설명과 오류 응답을 설계합니다. 실습 2-1에서 만든 프로젝트 CLAUDE.md와 `.claude/` 디렉터리가 3회차의 시작 상태가 되므로 지우지 말고 보관합니다. 3회차 실습은 Python 3.9 이상만 있으면 됩니다. 공식 SDK를 쓰는 심화 과제를 할 수강생만 `course/prework.md` 9절의 Python 3.10과 uv 설치를 미리 마쳐 둡니다.
