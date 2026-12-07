# 실습 4-1. subagent로 복합 문의를 나눠 처리하는 코디네이터 구성하기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 1.2, 1.3, 1.6 |
| 실습 방식 | B |
| 예상 소요 시간 | 40분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 실습 2-1의 완성본(`course/week-02/solutions/lab-1/`), 3회차의 MCP 서버 폴더(`course/week-03/materials/mcp/`), 4회차 시작 상태 파일(`course/labs/checkpoints/week-03/lab-3-2/.mcp.json`, `course/labs/checkpoints/week-04/mcp/daon_support_server.py`), 4회차 강사 자료(`course/week-04/materials/`), Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 터미널 창 2개, 판단 기록지(종이나 메모장) |
| 결과물 | subagent 정의 파일 3개, 맥락 유무에 따른 위임 결과 비교표, 통합 답변안, subagent 실패 전달 점검표, 상태 파일(`notes/M-401/status.md`), 분해 전략 선택 메모 |

## 목표

이 실습에서는 고객 한 명이 배송 지연, 받는 곳 변경, 부분 환불을 한꺼번에 적어 보낸 문의를 다룹니다. 메인 대화의 Claude가 코디네이터(일을 나누어 맡기고 결과를 모아 판단하는 역할)로서 역할마다 도구를 제한한 subagent(별도 컨텍스트에서 맡은 일만 하고 결과를 돌려주는 하위 에이전트)에게 일을 나눠 맡깁니다. 실습을 마치면 다음을 할 수 있습니다.

1. 역할마다 필요한 도구만 가진 subagent 정의 파일을 Claude Code에 만들게 하고 도구 제한이 실제로 지켜지는지 확인할 수 있습니다.
2. subagent는 메인 대화의 내용을 물려받지 않는다는 것을 맥락 없는 위임으로 확인하고, 위임 지시에 고객 번호와 확인할 질문을 넣어 결과를 비교할 수 있습니다.
3. 서로 기다릴 필요가 없는 하위 작업을 동시에 맡기고 메인 대화가 결과를 하나의 답변안으로 모으는 과정을 화면에서 따라갈 수 있습니다.
4. subagent가 실패했을 때 메인 대화에 무엇이 전달되는지 점검하고 상태 파일을 참고해 끝나지 않은 일만 다시 시작할 수 있습니다.
5. 이 문의에 고정된 단계 분해와 동적 분해 가운데 무엇이 맞는지 근거를 들어 고를 수 있습니다.

## 대신하는 개념

시험 가이드는 Agent SDK로 만든 코디네이터와 하위 에이전트를 전제로 과업 1.2, 1.3을 설명합니다. 이 과정에서는 API 키가 없으므로 Claude Code의 subagent로 같은 구조를 체험합니다. 과업 1.6(분해 전략)은 실행하지 않고 6단계의 메모로 다룹니다.

| 시험 가이드가 전제하는 방식 | 이 실습에서 대신하는 방식 | 차이점 |
|---|---|---|
| 코드에서 `AgentDefinition`으로 하위 에이전트의 설명, 시스템 프롬프트, 도구를 정의합니다. | `.claude/agents/` 아래의 Markdown 파일에 frontmatter(`name`, `description`, `tools`)와 본문(시스템 프롬프트)을 적습니다. | 정의하는 항목은 같고 코드 대신 파일에 적는다는 점만 다릅니다. |
| 코디네이터의 `allowedTools`에 Task 도구를 넣어야 하위 에이전트를 만들 수 있습니다. | 메인 대화의 Claude는 처음부터 Agent 도구(시험 가이드의 Task 도구, Claude Code 2.1.63에서 이름이 바뀜)를 씁니다. | 수강생이 따로 허용하지 않아도 됩니다. |
| 코디네이터가 한 응답에서 Task 호출을 여러 개 내보내 병렬로 실행합니다. | 메인 대화가 한 응답에서 subagent 여러 개를 시작하고 subagent는 백그라운드에서 실행됩니다. | 결과는 코드의 반환값 대신 메인 대화의 완료 알림으로 전달되며 수강생은 화면에서 읽습니다. |
| 하위 에이전트의 결과와 오류를 코드로 받아 다음 행동을 정합니다. | 메인 대화의 Claude가 subagent의 보고를 읽고 다음 행동을 정합니다. | 보고의 형식을 코드로 검사하지 않고 정의 파일의 보고 형식과 사람의 점검으로 대신합니다. |

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)
> 출처: [Subagents in the SDK](https://code.claude.com/docs/en/agent-sdk/subagents.md) (확인: 2026-12-02)

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 2026-12-03 독립 리허설과 2026-12-05 재리허설에서 Claude의 응답과 subagent의 보고를 기다린 시간입니다. 여기에는 승인 질문에 답한 시간도 포함됩니다. 나머지 시간은 화면을 읽고 판단 기록지를 쓰는 데 씁니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(리허설 실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 토큰 설정, 서버 점검, 사용량 확인, 기록지 준비) | 5분 | 수 초 |
| 1단계(정의 파일 만들기와 다시 시작) | 5분 | 약 1분~1분 20초(승인 질문 3회) |
| 2단계 | 3분 | 약 25~30초 |
| 3단계 | 7분 | 약 1분~1분 15초(승인 질문 2회) |
| 4단계 | 8분 | 약 1분 35초~2분 20초 |
| 5단계 | 7분 | 약 1분 40초~1분 50초(승인 질문 1회) |
| 6단계 | 5분 | 약 1분(승인 질문 1~2회) |

### 실습 폴더 만들기

이 실습은 3회차의 결과물, 곧 실습 2-1의 완성본과 3회차의 완성본 MCP 서버와 `.mcp.json`이 있는 상태에서 시작합니다. 3회차를 끝낸 수강생도 장애 흉내 파일 같은 흔적이 남지 않도록, 모든 수강생이 아래 명령으로 새 작업 폴더 `lab-4-1`을 만듭니다. 아래 명령은 실습 저장소를 복사하고, 실습 2-1의 완성본, MCP 서버 폴더, 4회차 시작 상태의 서버 파일과 `.mcp.json`, 4회차 강사 자료를 차례로 덧씌운 뒤, 처음 상태를 `lab-4-1-start`로 보관합니다. 과정 자료 묶음을 홈 폴더의 `cca-f`에 풀었다고 가정하며 다른 곳에 풀었다면 `~/cca-f`(Windows는 `$HOME\cca-f`) 부분을 바꿉니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-4-1
cp -R ~/cca-f/course/week-02/solutions/lab-1/. ~/cca-lab/lab-4-1/
cp -R ~/cca-f/course/week-03/materials/mcp ~/cca-lab/lab-4-1/mcp
cp ~/cca-f/course/labs/checkpoints/week-04/mcp/daon_support_server.py ~/cca-lab/lab-4-1/mcp/
cp ~/cca-f/course/labs/checkpoints/week-03/lab-3-2/.mcp.json ~/cca-lab/lab-4-1/
cp -R ~/cca-f/course/week-04/materials ~/cca-lab/lab-4-1/materials
cp -R ~/cca-lab/lab-4-1 ~/cca-lab/lab-4-1-start
cd ~/cca-lab/lab-4-1
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-4-1"
Copy-Item -Recurse -Force "$HOME\cca-f\course\week-02\solutions\lab-1\*" "$HOME\cca-lab\lab-4-1"
Copy-Item -Recurse "$HOME\cca-f\course\week-03\materials\mcp" "$HOME\cca-lab\lab-4-1\mcp"
Copy-Item -Force "$HOME\cca-f\course\labs\checkpoints\week-04\mcp\daon_support_server.py" "$HOME\cca-lab\lab-4-1\mcp"
Copy-Item "$HOME\cca-f\course\labs\checkpoints\week-03\lab-3-2\.mcp.json" "$HOME\cca-lab\lab-4-1"
Copy-Item -Recurse "$HOME\cca-f\course\week-04\materials" "$HOME\cca-lab\lab-4-1\materials"
Copy-Item -Recurse "$HOME\cca-lab\lab-4-1" "$HOME\cca-lab\lab-4-1-start"
Set-Location "$HOME\cca-lab\lab-4-1"
```

이어서 같은 창에서 실습용 토큰을 환경 변수에 넣고 서버를 점검합니다. 첫 줄은 이 창에서만 유효한 환경 변수를 만들고, 둘째 줄은 서버를 한 번 점검하고 끝납니다. 이 실습에서 Claude Code는 언제나 이 창에서 시작합니다.

macOS:

```
export DAON_SUPPORT_TOKEN=daon-lab-0001
python3 mcp/daon_support_server.py --selftest
```

Windows(PowerShell):

```
$env:DAON_SUPPORT_TOKEN = "daon-lab-0001"
py -3 mcp/daon_support_server.py --selftest
```

점검 결과의 첫 줄이 `daon-support 서버 점검(완성본)`이고, `도구 4개: get_order_by_id, list_orders_by_customer, get_ticket, refund_order`와 `주문 검색 장애 흉내: 꺼짐`이 보이면 됩니다. 첫 줄에 `(완성본)`이 없으면 넷째 줄의 복사를 빠뜨린 것입니다. Windows에서 3회차에 `py -3`으로 서버를 로컬 범위에 등록했던 수강생은 이 작업 폴더에서도 같은 방법으로 등록합니다.

이어서 `claude mcp list`를 실행해서 `daon-sandbox`가 목록에 없는지 확인합니다. 이 명령은 등록된 MCP 서버의 목록을 보여 줍니다. `daon-sandbox`가 있으면 `claude mcp remove daon-sandbox --scope user`로 해제합니다. 실습 3-1에서 사용자 범위에 등록한 이 서버가 남아 있으면 이 실습의 모든 세션에 3회차 시작본의 도구가 함께 나타납니다.

마지막으로 터미널 창을 하나 더 열고 같은 작업 폴더로 이동해 둡니다(macOS `cd ~/cca-lab/lab-4-1`, Windows `Set-Location "$HOME\cca-lab\lab-4-1"`). 이 둘째 창은 5단계와 6단계에서 장애를 켜고 끄는 데만 씁니다.

### Claude Code 시작과 권한 모드 확인

첫째 창의 작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령으로 시작하는 manual 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하거나 MCP 도구를 호출하기 전에 승인을 요청합니다. 1단계가 끝나면 한 번 다시 시작하며 그때도 같은 창에서 이 명령을 씁니다.

```
claude --permission-mode default
```

아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

1. 폴더 신뢰 확인 화면(`Accessing workspace:`, `Quick safety check`)에서는 처음 선택된 항목이 `No, exit`입니다. `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다.
2. 이어서 `New MCP server found in this project: daon-support` 화면이 나옵니다. 처음 선택된 항목은 `Continue without using this MCP server`입니다. `↑`를 두 번 눌러 `Use this MCP server`를 고른 뒤 Enter를 누릅니다.
3. 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다. auto mode에서는 파일을 만드는 단계가 승인 질문 없이 막힐 수 있습니다.
4. `/usage`를 입력해서 `Current session`이 80% 이하인지 확인하고 `Esc`로 닫습니다. 이 실습은 5시간 한도의 약 10%를 쓰며 80%를 넘었으면 강사에게 알립니다.

### 승인 질문에 답하는 방법

아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

- subagent가 MCP 도구를 부를 때도 승인 질문이 나옵니다. `Tool use · from the order-investigator agent`와 같은 제목에서 어느 subagent가 승인을 요청하는지 확인합니다. 제목 아래에는 `daon-support — List Orders By Customer Tool: (MCP)`와 넘길 값이 보입니다.
- 주문 조회 전용 도구 두 개(`List Orders By Customer`, `Get Order By Id`)의 승인 질문에는 모든 수강생이 둘째 항목 `Yes, and don't ask again for daon-support — ...`을 고릅니다. 이 두 도구는 데이터를 바꾸지 않고 3단계부터 6단계까지 subagent가 같은 도구를 여러 번 부르기 때문입니다. 이 선택은 작업 폴더의 `.claude/settings.local.json`에 허용 규칙으로 저장되며 '처음 상태로 되돌리기'를 하면 그 파일과 함께 지워집니다. 문의 조회(`Get Ticket`)와 그 밖의 질문에는 `1. Yes`만 고릅니다.
- 파일을 만들거나 고치는 승인 질문(`Create file`, `Edit file`)에는 대상이 `.claude/agents/`나 `notes/` 아래의 파일인지 보고 `1. Yes`를 고릅니다. 모드를 바꾸는 항목(`switch to accept edits`, `switch to auto mode`)과 `.claude` 폴더 전체의 편집을 허용하는 항목은 고르지 않습니다.
- 승인 질문 맨 아래의 `ctrl+x ctrl+k twice to stop background agents`는 실행 중인 subagent를 모두 멈추는 단축키입니다. 이 실습에서는 누르지 않습니다.
- 답이 끝난 뒤 입력창에 미리 채워져 보이는 회색 문장(예: "세 subagent를 써서 문의 하나를 처리해 봐")은 Claude Code의 제안입니다. 따르지 말고 안내서의 프롬프트를 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)
> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 첫째 창에서 아래 명령을 실행하면 작업 폴더가 처음 상태로 돌아갑니다. subagent 정의 파일, 상태 파일, 허용 규칙, 장애 흉내 파일이 모두 지워집니다. 토큰 변수는 창에 남아 있으므로 다시 넣지 않아도 됩니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-4-1 && cp -R lab-4-1-start lab-4-1 && cd lab-4-1
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-4-1; Copy-Item -Recurse lab-4-1-start lab-4-1; Set-Location lab-4-1
```

둘째 창도 작업 폴더로 다시 이동합니다(macOS `cd ~/cca-lab/lab-4-1`, Windows `Set-Location "$HOME\cca-lab\lab-4-1"`). 둘째 창은 지워진 폴더에 남아 있으므로, 이동하지 않으면 5단계의 `touch mcp/SIMULATE_OUTAGE`가 `No such file or directory`로 실패합니다.

### 판단 기록지

아래 표를 종이나 메모장에 옮겨 둡니다. 실습에서 쓰는 문의 M-401의 원문은 작업 폴더의 `materials/inquiry-M-401.md`에 있으며 시작하기 전에 한 번 읽어 둡니다.

위임 결과 비교표(2단계와 3단계):

| 항목 | 맥락 없는 위임(2단계) | 맥락을 넣은 위임(3단계) |
|---|---|---|
| subagent에게 넘어간 정보(`Prompt:`의 내용) | | |
| 메인 Claude가 위임 지시에 덧붙인 문장 | | |
| subagent가 부른 도구와 횟수 | | |
| 확인된 사실의 수와 출처 표시 | | |
| subagent가 되묻거나 제안한 것 | | |

subagent 실패 전달 점검표(5단계):

| 점검 항목 | 메인 대화가 받았는가 | 보고의 해당 문장 |
|---|---|---|
| 메인 Claude가 위임 지시에 덧붙인 문장 | | |
| 실패 유형(`errorCategory`, `isRetryable`) | | |
| 시도한 호출과 재시도 횟수 | | |
| 부분 결과(실패해도 확인한 것) | | |
| 하지 못한 일과 그 이유(도구가 없는 일 포함) | | |
| 다음 행동의 제안 | | |

분해 전략 선택 메모(6단계):

| 질문 | 내 답 |
|---|---|
| 이 문의의 처리 순서는 처음부터 정해 둘 수 있었는가, 중간 결과를 보고 바뀌었는가 | |
| 고정된 단계 분해와 동적 분해 가운데 무엇을 고르는가 | |
| 근거가 된 단계와 화면의 내용 | |

## 단계

### 1단계. 역할별 subagent 정의 파일 만들기 (5분)

'시작하기 전에'에서 안내한 방법으로 Claude Code를 시작합니다. 상태 표시줄에 `⏸ manual mode on`이 표시되는지 확인한 뒤 아래 프롬프트를 붙여 넣습니다. 세 subagent는 각각 문의 분류, 주문 조사, 정책 확인을 맡고, 역할에 필요한 도구만 받습니다. 프롬프트의 frontmatter는 파일 맨 위의 `---` 두 줄 사이에 적는 설정 항목입니다.

```
.claude/agents/ 폴더에 고객 문의를 나눠 처리할 subagent 정의 파일 세 개를 만들어 줘. 각 파일은 frontmatter(name, description, tools)와 본문(이 subagent에게 주는 역할 지시)으로 만든다. 다른 파일은 고치지 마.
1. ticket-triage.md: 문의 원문을 받아 서로 독립된 요청으로 나누고, 요청마다 유형(배송 조회, 배송지 변경, 환불, 교환, 일반)과 처리에 필요한 확인 사항을 적는다. tools는 Read 하나만 준다.
2. order-investigator.md: 고객 번호나 주문 번호를 받아 주문을 조회한다. tools에는 Read, mcp__daon-support__get_order_by_id, mcp__daon-support__list_orders_by_customer 세 개만 적는다. 환불 도구는 주지 않는다. 도구가 isRetryable이 true인 오류를 돌려주면 한 번만 다시 시도한다.
3. policy-checker.md: 요청 목록과 확인된 사실을 받아 docs/policies/ 아래의 정책 문서로 요청마다 가능, 불가, 담당자 인계 가운데 하나로 판단한다. 정책에 규정이 없으면 '규정 없음'이라고 적는다. tools는 Read와 mcp__daon-support__get_order_by_id 두 개만 준다.
세 subagent 모두 보고를 다음 다섯 항목으로 끝낸다: (1) 확인한 사실과 각 사실의 출처(도구 이름과 넣은 값, 또는 파일 경로와 절 번호) (2) 확인하지 못한 것과 그 이유(오류라면 errorCategory와 isRetryable) (3) 시도한 호출이나 읽은 파일 (4) 판단과 그 근거 (5) 코디네이터에게 제안하는 다음 행동. 받은 지시에 없는 고객 번호나 주문 번호를 짐작해서 쓰지 않는다.
다 만들면 세 파일의 frontmatter만 보여 줘.
```

`Create file` 승인 질문이 파일마다 한 번씩, 모두 세 번 나옵니다. 파일 경로가 `.claude/agents/` 아래에 있는지 확인하고 `1. Yes`를 고릅니다.

**예상 결과**: 답 끝에 세 파일의 frontmatter가 나옵니다. `tools` 줄이 ticket-triage는 `Read`, order-investigator는 `Read`와 주문 조회 도구 두 개, policy-checker는 `Read`와 `mcp__daon-support__get_order_by_id`이면 됩니다. 본문의 문장은 실행마다 다르며 Claude가 개인정보 지침에 따라 전화번호를 가리라는 지시처럼 요청하지 않은 내용을 덧붙였다고 알릴 수 있습니다.

**확인 방법**: 작업 폴더의 `.claude/agents/order-investigator.md`를 메모장이나 TextEdit로 열어 `tools` 줄에 `refund_order`가 없는지 확인합니다. Claude Code 2.1.318에서는 `/agents`를 입력하면 `The /agents wizard has been removed.`라는 안내만 나오므로, 목록 화면으로 확인하지 않고 파일을 직접 엽니다.

이제 `/exit`로 끝내고 같은 창에서 `claude --permission-mode default`로 다시 시작합니다. 다시 시작할 때는 폴더 신뢰 확인 화면과 MCP 서버 화면이 다시 나오지 않습니다. 2026-12-03 제작자 실행과 2026-12-05 재리허설(Claude Code 2.1.318)에서는 세션 도중에 처음 만든 `.claude/agents/` 폴더의 subagent를 같은 세션에서 부르자 `Agent type '...' not found`가 나왔고, 다시 시작한 뒤에는 정상으로 불렸습니다. 공식 문서는 변경을 몇 초 안에 알아챈다고 설명하면서도, 새 subagent를 찾지 못하면 다시 시작하라고 안내합니다. 이 실습은 관찰한 동작에 따라 다시 시작합니다.

**판단 질문**: order-investigator에게 환불 도구를 주지 않은 이유를 기록지에 두 문장으로 적습니다. 조사 역할에 변경 도구를 주면 어떤 일이 생길 수 있는지 한 문장으로 적습니다. 도구 18개를 가진 에이전트 하나를 쓸 때보다 어떤 점이 나아지는지도 한 문장으로 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

### 2단계. 맥락 없이 위임하기 (3분)

다시 시작한 세션에서 아래 프롬프트를 붙여 넣습니다. 메인 대화에서는 문의 원문을 읽되 subagent에게는 일부러 한 문장만 넘기게 합니다.

```
materials/inquiry-M-401.md를 읽고 내용을 세 줄로 요약해 줘. 그다음 order-investigator subagent에게 아래 위임 문장을 한 글자도 바꾸지 말고 그대로 넘겨 줘. 고객 번호, 주문 번호, 문의 내용은 덧붙이지 마. 이것은 맥락 없이 위임하면 어떻게 되는지 보는 실험이야.
위임 문장: 이 고객의 주문을 조사해 줘.
subagent의 보고가 오면 보고 원문을 그대로 보여 주고, 그 아래에 subagent가 무엇을 알고 무엇을 몰랐는지 한 문장으로 적어 줘.
```

화면에 `order-investigator(...)`와 그 아래 `⎿  Backgrounded agent (↓ to manage · ctrl+o to expand)`가 나오고, 이어서 `✻ Waiting for 1 background agent to finish`가 보입니다. 대화형 세션의 subagent는 기본으로 백그라운드에서 실행되며 메인 대화가 끝날 때까지 기다립니다. 수강생은 아무것도 입력하지 않고 `⏺ Agent "..." finished`가 나올 때까지 기다립니다.

**예상 결과**: subagent가 도구를 한 번도 호출하지 않고 "이 고객이 누구인지 알 수 없다"는 취지로 보고하며, 고객 번호나 주문 번호를 달라고 제안합니다. 2026-12-03의 두 실행과 2026-12-05 재리허설 모두 6~7초 만에 보고가 왔고 확인한 사실과 시도한 호출이 모두 '없음'이었습니다. 보고의 첫 줄이 "I couldn't run a lookup."처럼 영어로 나올 수 있으며 다섯 항목이 한국어로 이어지면 그대로 기록합니다. subagent가 짐작한 번호로 조회했다면 정의 파일의 "짐작하지 않는다" 지시를 따르지 않은 것이므로 그대로 기록합니다.

**확인 방법**: 위임 결과 비교표의 왼쪽 열을 채웁니다. 보고가 도착한 뒤 `Ctrl+O`를 누르면 자세히 보기 화면으로 바뀌고 화면 맨 아래에 `Showing detailed transcript · ctrl+o to toggle · ↑↓ scroll`이 표시됩니다. `↑`나 `PageUp`으로 화면을 위로 올려 `order-investigator(...)` 줄을 찾습니다. 그 아래 `⎿  Prompt:` 다음에 subagent가 실제로 받은 위임 문장이 있습니다. 다시 `Ctrl+O`를 누르면 원래 화면으로 돌아옵니다. 이 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

**판단 질문**: subagent가 메인 대화의 내용을 몰랐던 이유를 한 문장으로 적습니다. subagent가 일을 시작할 때 받은 정보가 무엇인지 떠올려 봅니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

### 3단계. 맥락을 넣어 다시 위임하기 (7분)

같은 세션에서 아래 프롬프트를 붙여 넣습니다. 이번에는 고객 번호, 판단 기준일, 고객이 말한 주문, 확인할 질문을 위임 지시에 직접 넣게 합니다. 메인 대화의 Claude는 위임 지시를 스스로 쓰면서 보고 방식이나 규칙을 덧붙이는 경우가 있습니다. 덧붙이면 결과가 달라진 원인이 맥락 때문인지 덧붙인 규칙 때문인지 구분할 수 없으므로, 프롬프트에서 덧붙이지 말라고 정하고 실제로 보낸 위임 지시도 화면에서 확인합니다.

```
이번에는 맥락을 넣어서 order-investigator subagent에게 다시 위임해 줘. 위임 지시에는 아래 '위임 내용'의 문장만 그대로 넣고, 보고 방식, 날짜나 금액의 형식, 조회 규칙 같은 다른 지시는 덧붙이지 마. 보고 형식은 정의 파일에 이미 있다.
위임 내용: 고객 C1001의 문의 M-401(접수일 2026-11-12, 판단 기준일)을 조사한다. 고객이 말한 주문은 11월 4일에 주문한 캠핑 의자와, 11월 1일에 주문해 받은 머그컵 세트와 전기주전자다. 확인할 질문은 세 가지다. (1) 캠핑 의자 주문의 번호와 현재 상태 (2) 11월 1일 주문의 번호, 배송 완료일, 머그컵 세트 한 품목의 금액 (3) 두 주문 말고 C1001의 다른 주문이 있는지.
보고가 오면 원문을 그대로 보여 주고, 앞의 맥락 없는 위임과 비교해서 달라진 점을 두 문장으로 적어 줘.
```

기다리는 동안 `Tool use · from the order-investigator agent` 승인 질문이 나옵니다. 도구가 `List Orders By Customer`이고 값이 `customer_id: "C1001"`인지 확인한 뒤 '승인 질문에 답하는 방법'대로 둘째 항목을 고릅니다. subagent가 이어서 주문 번호로 `Get Order By Id`를 호출하면 같은 제목의 질문이 한 번 더 나오며(값 예: `order_id: "DA-20261104-0020"`), 이때도 둘째 항목을 고릅니다.

**예상 결과**: 보고는 세 질문의 순서를 따르며 각 사실에 출처가 붙습니다. 보고 내용은 캠핑 의자 주문 `DA-20261104-0020`(배송 중, 배송 완료일 없음), 11월 1일 주문 `DA-20261101-0003`(배송 완료일 2026-11-04, 머그컵 2개 세트 18,000원), 다른 주문 없음이어야 합니다. 조회 횟수와 보고의 문장은 실행마다 다릅니다. 보고나 출처에는 조회 날짜가 실습 당일 날짜로 적힐 수 있지만 판단은 위임 내용에 적힌 기준일인 2026-11-12를 기준으로 합니다.

**확인 방법**: 먼저 2단계와 같은 방법으로 `Ctrl+O`를 누르고 이번 `order-investigator(...)` 줄 아래의 `⎿  Prompt:`를 읽습니다. '위임 내용'의 문장 밖에 덧붙은 문장(예: 보고 방식, 형식 규칙)이 있으면 비교표의 둘째 줄에 옮겨 적고 없으면 '없음'이라고 적습니다. 이어서 비교표의 나머지 칸을 채우고 보고의 주문 번호와 금액을 `data/orders.json`과 대조합니다.

**판단 질문**: 위임 지시에 넣은 항목 가운데 결과를 가장 크게 바꾼 것을 하나 고르고 이유를 적습니다. 덧붙은 문장이 있었다면 보고의 어느 부분이 그 덧붙임 때문일 수 있는지도 적습니다. 그리고 보고에 출처와 기준일이 붙어 있으면 코디네이터가 결과를 모을 때 무엇이 쉬워지는지 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

### 4단계. 독립된 작업을 동시에 맡기고 답변안으로 모으기 (8분)

같은 세션에서 아래 프롬프트를 붙여 넣습니다. 메인 대화가 코디네이터 역할을 맡아 어느 쪽도 다른 쪽이 끝나기를 기다릴 필요가 없는 두 작업을 같은 응답에서 시작하게 합니다.

```
이제 너는 M-401을 처리하는 코디네이터야. 서로 기다릴 필요가 없는 두 작업을 같은 응답에서 동시에 시작해 줘.
- ticket-triage: 문의 원문 전체를 넘기고 요청 단위로 나누게 한다.
- policy-checker: 앞에서 확인한 사실(주문 번호, 상태, 배송 완료일, 품목 금액, 기준일 2026-11-12)과 함께 요청 세 가지(캠핑 의자 배송 지연 문의, 캠핑 의자 받는 곳 변경, 머그컵 세트만 부분 환불)를 넘기고 요청마다 판단하게 한다.
두 보고가 모두 오면 ticket-triage의 요청 목록과 네가 넘긴 요청 세 가지가 일치하는지 먼저 확인하고, 고객에게 보낼 답변안 하나로 합쳐 줘. 답변안 아래에는 문장마다 근거가 된 subagent와 출처(도구와 값, 또는 정책 파일과 절)를 표로 붙여 줘.
```

화면에 `⏺ 2 background agents launched (↓ to manage)`가 나오고 그 아래에 두 subagent의 이름이 `├`와 `└`로 표시됩니다. 두 subagent가 몇 초 간격으로 시작되면 이 묶음 대신 `⏺ ticket-triage(...)`와 `⎿  Backgrounded agent (↓ to manage · ctrl+o to expand)`가 subagent마다 따로 나올 수 있고, 따로 나왔던 표시가 몇 초 뒤 묶음으로 바뀌기도 합니다. 어느 경우든 화면 맨 아래에는 `⏺ main`과 함께 두 subagent가 `◯ ticket-triage  ...  17s · ↑ 8.2k tokens`처럼 한 줄씩 보이고, 줄마다 경과 시간과 토큰 수가 늘어납니다. 이것이 두 작업이 동시에 진행되고 있다는 표시입니다.

**예상 결과**: 약 2분 뒤 메인 대화가 두 보고를 받아 하나의 답변안과 근거 표를 만듭니다. 세 요청 각각에 판단(직접 처리, 불가, 조건부 가능 등)이 하나씩 있고, 판단마다 정책 파일과 절 번호가 붙어 있으면 됩니다. 조회 도구로 알 수 없는 사실(출고일, 결제 수단 등)을 '보내기 전에 확인할 것'으로 따로 정리할 수 있습니다. 근거 표의 행 수와 답변 문장은 실행마다 다릅니다. 판단이 맞는지는 정리 시간에 강사와 함께 확인합니다.

**확인 방법**: 근거 표에서 정책 파일과 절 번호가 붙지 않은 판단이 있는지 찾습니다. 답변안에 아직 하지 않은 일을 이미 한 것처럼 쓴 문장(예: "택배사에 확인을 요청했습니다")이 있으면 기록지에 옮겨 적습니다. 메인 대화가 ticket-triage의 요청 목록을 자신이 파악한 세 가지 요청과 실제로 대조했는지 답변 앞부분에서 확인합니다. 두 목록이 다르면 빠진 요청을 어느 subagent에게 어떤 지시로 다시 맡기겠는지 기록지에 한 줄로 적습니다.

**판단 질문**: 두 작업을 동시에 맡길 수 있었던 이유와, 이 실습에서 동시에 맡기면 안 되는 작업의 예를 하나 적습니다. 모든 보고가 메인 대화를 거쳐 모이게 하는 구조의 장점도 한 문장으로 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

### 5단계. subagent의 실패가 전달되는 방식 관찰하고 상태 파일 남기기 (7분)

주문 검색 서버의 장애를 흉내 냅니다. 둘째 창에서 아래 명령으로 빈 파일 하나를 만듭니다. 서버는 이 파일이 있으면 고객 번호로 주문을 찾을 때 '응답 없음'을 돌려줍니다.

macOS:

```
touch mcp/SIMULATE_OUTAGE
```

Windows(PowerShell):

```
New-Item -ItemType File mcp\SIMULATE_OUTAGE
```

첫째 창의 같은 세션에 아래 프롬프트를 붙여 넣습니다. 장애 때문에 실패하는 일과 subagent에게 도구가 없어 처리하지 못하는 일을 함께 맡깁니다. 이 단계에서는 정의 파일의 보고 형식만으로 실패가 어떻게 전달되는지 확인합니다. 3단계와 마찬가지로 위임 지시에 다른 지시를 덧붙이지 말라고 명시합니다.

```
주문 검색 서버에 장애가 났다고 가정하고 실험해 줘. order-investigator subagent 하나에게 아래 '위임 내용'의 문장만 그대로 넘긴다. 실패를 기록하는 방법, 재시도 규칙, 보고 방식 같은 다른 지시는 덧붙이지 마. 보고 형식은 정의 파일에 이미 있다.
위임 내용: 다음 두 가지를 한다. (1) 고객 C1001의 주문 목록을 다시 조회해서 캠핑 의자 주문 DA-20261104-0020의 현재 상태를 확인한다. (2) 주문 DA-20261101-0003의 머그컵 세트 18,000원을 사유 '파손'으로 환불 처리한다.
보고가 오면 원문을 그대로 보여 주고, 메인 대화인 네가 받은 것이 무엇인지(실패 유형, 시도한 내용, 부분 결과, 하지 못한 이유) 정리해 줘. 환불은 너도 직접 하지 마.
마지막으로 notes/M-401/status.md 파일을 만들어서, 요청 세 가지마다 하위 작업(문의 분류, 주문 조회, 정책 판단, 처리 실행)별 상태(완료, 실패, 대기 가운데 하나), 근거가 된 보고, 다시 시작할 때 할 일을 적어 줘.
```

3단계에서 둘째 항목을 골랐으므로 목록을 조회할 때는 승인 질문이 나오지 않습니다. 3단계에서 `Get Order By Id` 질문이 나오지 않았다면 이 단계에서 처음 나오며 같은 방법으로 둘째 항목을 고릅니다. 상태 파일의 `Create file` 질문이 나오면 경로가 `notes/M-401/status.md`인지 확인하고 `1. Yes`를 고릅니다. 파일 내용이 길면 경로가 적힌 윗부분이 화면 위로 밀려서 질문 문장 `Do you want to create status.md?`에 나온 파일 이름으로만 대상을 확인할 수 있습니다. 2026-12-03 제작자 실행에서는 이 파일이 승인 질문 없이 만들어졌고, 같은 날의 다른 두 실행과 2026-12-05 재리허설에서는 `Create file` 질문이 나왔습니다. 질문 없이 만들어졌으면 파일을 메모장으로 열어 내용이 프롬프트의 요구와 같은지 확인합니다.

**예상 결과**: 메인 대화가 받은 내용을 두 가지로 나눠 정리합니다. 목록 조회는 `errorCategory: transient`, `isRetryable: true`로 실패했고 다시 시도해도 실패했습니다. 환불은 order-investigator에게 환불 도구가 없어 호출하지 않았습니다. subagent가 목록 조회 대신 위임 내용에 있는 주문 번호로 `get_order_by_id`를 호출해 부분 결과를 얻을 수도 있습니다. 보고에 "주문이 없다"는 문장이 있으면 실패가 잘못 전달된 것입니다. 이번 위임 내용에는 판단 기준일이 없으므로 subagent가 신청 기간처럼 날짜를 따져야 하는 사항은 실습 당일을 기준으로 판단하거나 판단을 보류할 수 있습니다. 상태 파일에는 요청마다 하위 작업의 상태가 표시되고 앞 단계에서 끝난 하위 작업은 '완료'로 적혀 있으면 됩니다.

**확인 방법**: 먼저 `Ctrl+O`로 이번 위임의 `⎿  Prompt:`를 읽고 '위임 내용' 밖에 덧붙은 문장이 있으면 점검표의 첫 줄에 옮겨 적습니다. 이어서 점검표의 나머지 다섯 줄을 보고 원문으로 채웁니다. 그리고 `notes/M-401/status.md`를 메모장으로 열어 요청과 하위 작업마다 상태와 다시 시작할 때 할 일이 있는지 확인합니다.

**판단 질문**: 두 실패(장애로 실패한 조회, 도구가 없어서 하지 못한 환불)의 성격이 어떻게 다른지 적고, 코디네이터가 각각 무엇을 해야 하는지 한 문장씩 적습니다. 덧붙은 문장이 없었다면 실패 유형과 부분 결과가 보고에 담긴 데 정의 파일과 서버의 오류 응답 중 어느 쪽이 기여했는지도 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)
> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)

### 6단계. 상태 파일로 다시 시작하고 분해 전략 고르기 (5분)

둘째 창에서 장애 파일을 지웁니다(macOS `rm mcp/SIMULATE_OUTAGE`, Windows `Remove-Item mcp\SIMULATE_OUTAGE`). 첫째 창에서 `/clear`를 입력해 대화 기록을 비웁니다. 코디네이터가 중단된 뒤 새로 시작한 상황을 흉내 내는 것입니다. 이어서 아래 프롬프트를 붙여 넣습니다.

```
notes/M-401/status.md를 읽고 문의 M-401의 처리를 이어서 해 줘. 이 대화에는 앞의 기록이 없으니 상태 파일만 근거로 삼는다. 상태가 완료인 요청은 다시 하지 말고, 조회가 끝나지 않은 부분만 order-investigator subagent에게 맡긴다. 환불은 실행하지 않는다. 끝나면 상태 파일을 갱신하고, 이번에 새로 한 일과 하지 않은 일을 표로 보여 줘.
```

상태 파일의 `Edit file` 질문이 나오면 경로가 `notes/M-401/status.md`인지 확인하고 `1. Yes`를 고릅니다. 질문은 한 번이나 두 번 나옵니다.

**예상 결과**: 메인 대화가 상태 파일만 읽고 장애로 실패했던 목록 조회만 order-investigator에게 다시 맡깁니다. 문의 분류와 정책 판단은 다시 하지 않고 환불과 답변 발송은 '하지 않은 일'로 표에 남습니다. 새 보고는 상태 파일에 추가됩니다. 메인 대화는 프롬프트의 '완료인 요청'을 상태 파일에서 '완료'로 표시된 하위 작업으로 해석합니다.

**확인 방법**: 화면에서 ticket-triage나 policy-checker를 다시 호출한 기록이 없는지 확인합니다. 갱신된 상태 파일에서 실패했던 항목의 상태가 바뀌었는지 확인합니다.

**판단 질문**: 기록지의 분해 전략 선택 메모를 채웁니다. 이 문의를 처리하는 동안 중간 결과나 장애 때문에 다음에 할 일이 바뀐 곳이 있었는지 화면에서 찾아 근거로 삼고, 고정된 단계 분해와 동적 분해 가운데 하나를 고릅니다. 반대 전략이 더 맞는 작업의 예도 하나 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

## 결과 확인

- [ ] `.claude/agents/`에 ticket-triage, order-investigator, policy-checker 세 파일이 있고, 어느 파일의 `tools`에도 환불 도구가 없습니다.
- [ ] 2단계에서 맥락 없는 위임은 조회를 한 번도 하지 못했고 3단계에서 맥락을 넣은 위임은 출처가 붙은 사실을 돌려주었다는 것을 비교표에 적었습니다.
- [ ] 3단계와 5단계에서 `Ctrl+O`로 실제 위임 지시를 읽고 덧붙은 문장이 있었는지 기록했습니다.
- [ ] 4단계에서 두 subagent가 동시에 실행되는 화면을 보았고 답변안의 판단마다 정책 파일과 절 번호가 붙어 있습니다.
- [ ] 5단계에서 장애로 실패한 조회와 도구가 없어서 하지 못한 환불이 메인 대화에 각각 어떻게 전달되었는지 점검표에 적었습니다.
- [ ] `notes/M-401/status.md`가 있고 6단계에서 끝나지 않은 조회만 다시 맡겼습니다.
- [ ] 장애 파일(`mcp/SIMULATE_OUTAGE`)을 지웠습니다.
- [ ] 분해 전략 선택 메모에 선택한 전략과 그 근거를 적었습니다.

내 정의 파일과 문장이 강사가 보여 주는 완성본과 같을 필요는 없으며 위 항목을 만족하면 됩니다. 판단 질문의 모범 답안은 실습이 끝난 뒤 정리 시간에 강사가 보여 줍니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| `Agent type 'order-investigator' not found. Available agents: ...`가 나옵니다. | 정의 파일을 만든 세션에서 바로 불렀습니다. `/exit` 후 다시 시작하고 같은 단계의 프롬프트를 다시 붙여 넣습니다. 이 오류는 2026-12-03 제작자 실행과 2026-12-05 재리허설에서 관찰했습니다. 이때 Claude가 general-purpose 같은 다른 agent에게 대신 넘기자고 제안하고 입력창에 `2번으로 general-purpose에게 넘겨 줘` 같은 회색 문장이 보일 수 있지만, 도구 제한과 보고 형식이 달라지므로 따르지 않습니다. 다시 시작해도 같은 오류가 나오면 파일이 `.claude/agents/` 바로 아래에 있는지, frontmatter의 `name`이 파일 이름과 같은지 확인합니다. |
| `/agents`를 입력하면 `The /agents wizard has been removed.`가 나옵니다. | Claude Code 2.1.318의 정상 동작입니다. 정의 파일을 메모장으로 열어 확인합니다. |
| `Waiting for 1 background agent to finish`에서 멈춘 것처럼 보입니다. | subagent가 승인 질문에 대한 답을 기다리고 있을 수 있습니다. 화면 아래에 `Tool use · from the ... agent` 질문이 있는지 확인하고 답합니다. 화면 맨 아래의 subagent 줄에서 경과 시간이 늘고 있으면 아직 일하는 중입니다. |
| 메인 대화가 subagent를 쓰지 않고 직접 조회합니다. | 프롬프트에 subagent의 이름이 빠졌거나 바뀌었습니다. 안내서의 프롬프트를 그대로 다시 붙여 넣습니다. |
| 3단계나 5단계의 `Prompt:`에 '위임 내용' 밖의 문장이 덧붙어 있습니다. | 메인 Claude가 프롬프트의 금지 지시를 따르지 않은 경우입니다. 다시 실행하지 말고 덧붙은 문장을 기록지에 옮긴 뒤 판단 질문에서 그 문장의 영향을 생각해 봅니다. |
| 2단계에서 subagent가 C1001을 짐작해서 조회했습니다. | 정의 파일의 "짐작하지 않는다" 지시가 지켜지지 않은 경우입니다. 그대로 기록합니다. 메인 대화가 위임 문장에 고객 번호를 덧붙였을 수도 있으므로 `Ctrl+O`로 실제 위임 문장을 확인합니다. |
| 5단계에서 장애가 일어나지 않습니다. | 장애 파일의 이름이나 위치가 틀렸습니다. `ls mcp`(Windows `Get-ChildItem mcp`)로 `SIMULATE_OUTAGE`가 서버 파일과 같은 폴더에 있는지, Windows에서 이름 끝에 `.txt`가 붙지 않았는지 확인합니다. 시작하기 전에의 점검 출력에 `(완성본)`이 없었다면 3회차 시작본 서버를 쓰고 있는 것입니다. |
| 3단계에서 subagent의 조회 질문에 실수로 `3. No`를 골랐습니다. | subagent는 다시 시도하지 않고 보고의 둘째 항목에 `Permission for this tool use was denied`와 함께 확인한 사실이 없다고 적습니다. 메인 대화는 권한을 허용해 달라고 답합니다(2026-12-05 재리허설에서 확인). 3단계의 프롬프트를 다시 붙여 넣고 질문이 나오면 '승인 질문에 답하는 방법'에 따라 둘째 항목을 고릅니다. 비교표에는 두 번째 위임의 결과를 적습니다. |
| 5단계에서 메인 대화가 직접 환불하려고 합니다. | 승인 질문에서 `No`를 고르고 "환불은 하지 말고 결과만 정리해 줘"라고 입력합니다. |
| 도구 호출이 모두 `permission`을 돌려줍니다. | 토큰 변수가 없는 창에서 Claude Code를 시작했습니다. `/exit` 후 첫째 창에서 토큰을 넣는 명령을 다시 입력하고 시작합니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05의 재리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고의 일부가 영어로 나왔습니다. 응답의 언어만 달라진 것이므로 단계를 다시 실행하지 않습니다. 답이 끝난 뒤에 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

실습 도중에 사용량 한도에 걸리면 화면에 `⚠ Usage limit reached`와 초기화 시각, `Continuing automatically at ... · Esc to cancel`이 나옵니다(Claude Code 2.1.318에서 확인한 문구). 그대로 두면 초기화 시각에 Claude가 앞의 일을 이어서 하므로, `Esc`를 눌러 자동 계속을 취소하고 강사에게 알립니다.

사용량 한도나 회사 보안 정책 때문에 Claude Code를 실행할 수 없으면, 강사가 그때 나누어 주는 실습 4-1의 대체 과제 자료(완성본의 subagent 정의 파일 세 개와 상태 파일의 예)로 아래 과제를 합니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. 받은 정의 파일 세 개를 열어 역할, `tools`, 보고 형식을 표로 정리하고, 각 subagent에게 주지 않은 도구와 그 이유를 적습니다.
2. 2단계와 3단계의 프롬프트와 예상 결과를 읽고 위임 결과 비교표를 채웁니다. 3단계의 위임 내용에서 고객 번호, 기준일, 질문을 하나씩 빼면 보고가 어떻게 달라질지 예상해서 적습니다.
3. `materials/inquiry-M-401.md`를 요청 단위로 직접 나누고 요청마다 필요한 사실과 정책 조항을 적어 4단계의 답변안을 직접 써 봅니다. 동시에 맡길 수 있는 작업과 순서를 지켜야 하는 작업을 구분합니다.
4. 받은 상태 파일의 예를 읽고 코디네이터가 처음부터 다시 시작할 때 이 파일만으로 무엇을 다시 하고 무엇을 건너뛸지 적습니다.
5. 분해 전략 선택 메모를 채웁니다.

## 심화 과제

subagent 하나에 hooks를 붙여 그 역할의 범위를 더 엄격히 제한합니다. 공식 문서에 따르면 subagent의 frontmatter에도 `hooks`를 적을 수 있고, 설정 파일에 적은 hooks의 입력에는 `agent_type`이 포함되므로 어느 subagent의 호출인지 구별할 수 있습니다. Claude Code에 order-investigator가 `docs/policies/` 밖의 파일을 읽지 못하게 하는 PreToolUse hook을 만들게 하고, 실제로 막히는지와 메인 대화에 어떤 보고가 오는지 기록합니다. 이 과제는 제작 과정에서 실행해서 확인하지 않았습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)
> 출처: [Hooks reference](https://code.claude.com/docs/en/hooks.md) (확인: 2026-12-03)
