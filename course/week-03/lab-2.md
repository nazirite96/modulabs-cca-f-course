# 실습 3-2. 도구 설명과 구조화된 오류 응답 개선하기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 2.1, 2.2, 5.3 |
| 실습 방식 | A, B |
| 예상 소요 시간 | 50분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 실습 2-1의 완성본(`course/week-02/solutions/lab-1/`), 강사 자료(`course/week-03/materials/mcp/`), 실습 3-2의 시작 설정 파일(`course/labs/checkpoints/week-03/lab-3-2/.mcp.json`), Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 터미널 창 2개, 판단 기록지(종이나 메모장) |
| 결과물 | 개선 전후의 도구 선택 기록표, 수정한 도구 설명(서버 파일), 오류 응답 예시 3종(일시적 오류, 업무 규칙 위반, 0건 결과)과 권한 오류 1종, subagent 보고의 점검 기록 |

## 목표

실습 3-1에서 연결한 고객지원 MCP 서버를 실제 상담에 써 보니 두 가지 문제가 드러났습니다. 상담원이 "1004번 고객"처럼 말하면 Claude가 주문을 찾지 못하고, 주문 검색 서버가 잠시 멈췄을 때 Claude가 고객에게 "주문 내역이 없다"고 답합니다. 실습을 마치면 다음을 할 수 있습니다.

1. Claude가 도구의 이름, 설명, 입력 정의를 보고 도구를 고르고 입력을 채운다는 것을 화면에서 확인하고, 정의가 모호해서 생긴 실패를 기록할 수 있습니다.
2. Claude Code에 도구의 이름, 설명, 입력 형식을 고치게 하고, 같은 요청으로 개선 전후를 비교할 수 있습니다.
3. 도구가 실패하면 `isError: true`와 함께 오류의 범주와 재시도 가능 여부를 담은 응답을 돌려주도록 고치게 하고, 일시적 오류, 업무 규칙 위반, 권한 오류, 0건 결과를 Claude가 다르게 처리하는지 확인할 수 있습니다.
4. 조회를 subagent(별도 컨텍스트에서 일하고 결과만 돌려주는 하위 에이전트)에 맡겼을 때 실패 유형, 시도한 내용, 부분 결과가 메인 대화까지 전달되는지 점검할 수 있습니다.

## 대신하는 개념

이 실습에서 과업 2.1(도구 정의)과 2.2(구조화된 오류 응답)는 직접 실습입니다. Claude가 실제로 읽는 MCP 도구의 정의와 결과를 직접 고칩니다. 과업 5.3(하위 에이전트의 오류 전파)은 대체 실습입니다. 시험 가이드는 Agent SDK로 만든 코디네이터와 하위 에이전트를 전제로 5.3을 설명합니다.

| 시험 가이드가 전제하는 방식 | 이 실습에서 대신하는 방식 | 차이점 |
|---|---|---|
| 애플리케이션이 Messages API나 Agent SDK에 도구를 직접 정의하고, 실패하면 `tool_result`에 `is_error`를 붙여 돌려줍니다. | MCP 서버가 도구를 정의하고, 실패하면 도구 결과에 `isError: true`를 붙여 돌려줍니다. Claude Code가 이 결과를 Claude에게 전달합니다. | 오류를 표시하는 항목의 이름과 위치만 다르고 역할은 같습니다. 오류의 범주와 재시도 가능 여부는 어느 쪽에서도 표준 항목이 아니므로 서버나 애플리케이션이 정해서 본문에 담습니다. |
| 코디네이터 에이전트가 Agent 도구(시험 가이드의 Task 도구)로 하위 에이전트를 만들고 하위 에이전트가 돌려준 결과를 코드로 받아 다음 행동을 정합니다. | 메인 대화의 Claude에게 general-purpose subagent를 쓰게 하고, subagent에게 보낸 지시문과 subagent가 돌려준 보고를 화면에서 읽습니다. | 보고의 형식을 코드로 검사하지 않고 사람이 점검합니다. 또 지시문을 코드가 아니라 메인 대화의 Claude가 쓰므로, 어떤 지시를 보냈는지 직접 확인해야 합니다. 하위 에이전트가 무엇을 보고해야 하는지 정하는 설계 원칙은 같습니다. |

> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)
> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)
> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 Claude의 응답을 기다린 시간입니다. 1~4단계와 8단계의 값은 2026-12-03에 제작자가 실행했을 때의 값이고 5~7단계의 값은 같은 날 프롬프트를 고쳐 다시 실행했을 때의 값입니다. 승인 질문의 횟수는 2026-12-05 재리허설에서 확인한 횟수도 포함해 범위로 적었습니다. 재리허설에서 1단계부터 8단계까지 이어서 실행했을 때 각 단계의 응답 대기 시간은 표의 값과 비슷하거나 더 짧았습니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 토큰 설정, 서버 점검, 기록지 준비) | 5분 | 수 초(`claude mcp list`는 10~20초) |
| 1단계 | 6분 | 약 20초 |
| 2단계 | 5분 | 약 1분(승인 질문 2~6회 포함) |
| 3단계 | 4분 | 약 25초 |
| 4단계(둘째 창 열기 포함) | 5분 | 약 15초 |
| 5단계 | 10분 | 약 3~4분(승인 질문 6~10회 포함) |
| 6단계 | 5분 | 약 35초(승인 질문 1~2회 포함) |
| 7단계 | 6분 | 약 1분(백그라운드 대기 포함) |
| 8단계 | 4분 | 약 15초 |

### 실습 폴더 만들기

이 실습은 실습 3-1의 결과(서버 시작본과 `.mcp.json`)가 있는 상태에서 시작합니다. 3-1을 끝냈어도 서버 파일이 같은 상태에서 출발하도록 모든 수강생이 아래 명령으로 새 작업 폴더 `lab-3-2`를 만듭니다. 아래 명령은 실습 저장소를 복사한 뒤 실습 2-1의 완성본, MCP 서버 시작본, 이 실습의 시작 설정 파일 `.mcp.json`(실습 3-1에서 만든 것과 같은 내용)을 차례로 복사하고 처음 상태를 `lab-3-2-start`로 보관합니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-3-2
cp -R ~/cca-f/course/week-02/solutions/lab-1/. ~/cca-lab/lab-3-2/
cp -R ~/cca-f/course/week-03/materials/mcp ~/cca-lab/lab-3-2/mcp
cp ~/cca-f/course/labs/checkpoints/week-03/lab-3-2/.mcp.json ~/cca-lab/lab-3-2/
cp -R ~/cca-lab/lab-3-2 ~/cca-lab/lab-3-2-start
cd ~/cca-lab/lab-3-2
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-3-2"
Copy-Item -Recurse -Force "$HOME\cca-f\course\week-02\solutions\lab-1\*" "$HOME\cca-lab\lab-3-2"
Copy-Item -Recurse "$HOME\cca-f\course\week-03\materials\mcp" "$HOME\cca-lab\lab-3-2\mcp"
Copy-Item "$HOME\cca-f\course\labs\checkpoints\week-03\lab-3-2\.mcp.json" "$HOME\cca-lab\lab-3-2"
Copy-Item -Recurse "$HOME\cca-lab\lab-3-2" "$HOME\cca-lab\lab-3-2-start"
Set-Location "$HOME\cca-lab\lab-3-2"
```

이어서 같은 터미널 창에서 실습용 토큰을 환경 변수에 넣고 서버를 점검합니다. 첫 줄은 이 창에서만 유효한 환경 변수를 설정하고 둘째 줄은 서버를 한 번 점검한 뒤 종료합니다. 이 실습에서 Claude Code는 언제나 이 창에서 시작합니다.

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

점검 결과에 `접속 토큰(DAON_SUPPORT_TOKEN): 설정됨`, `도구 4개: get_order, find_orders, get_ticket, refund_order`, `isError=False, 결과: 제목 '밥솥 환불 건과 마우스 미수령'`이 나오면 됩니다.

마지막으로 아래 명령으로 현재 폴더에서 불러올 MCP 서버 목록을 확인합니다. 서버마다 연결을 확인하므로 10~20초가 걸릴 수 있습니다.

```
claude mcp list
```

목록에 `daon-sandbox`가 없어야 합니다. 이 폴더의 `daon-support`는 아직 Claude Code를 시작해서 승인하기 전이므로 `⏸ Pending approval`로 나오는 것이 정상입니다. 내 계정의 claude.ai 커넥터나 플러그인 서버가 함께 나오고 그 가운데 일부가 `Needs authentication`이나 `Failed to connect`로 나올 수 있지만 실습과는 관계가 없습니다. `daon-sandbox`가 있으면 실습 3-1의 5단계에서 사용자 범위에 등록한 서버를 해제하지 않은 것이므로 `claude mcp remove daon-sandbox --scope user`로 해제합니다. 이 서버가 남아 있으면 이 실습의 모든 세션에 시작본과 같은 이름의 도구가 다른 서버 이름으로 함께 나타나서 비교하기 어려워집니다.

Windows 수강생은 실습 3-1에서 `python3`로 서버가 연결되지 않아 `py -3`으로 로컬 범위에 등록했다면, 이 작업 폴더에서도 실습 3-1의 문제 해결 표와 같은 방법으로 등록합니다. 이 방법은 아직 Windows에서 실행해서 확인하지 않았으므로 Windows 수강생은 수업 전에 강사에게 알립니다.

### Claude Code 시작과 권한 모드 확인

첫째 터미널 창의 작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령으로 시작하면 manual 모드가 켜집니다. 이 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하거나 MCP 도구를 호출하기 전에 승인을 묻습니다. 이 실습에서는 서버를 고친 뒤 새 서버를 불러오려고 Claude Code를 여러 번 다시 시작하는데 그때마다 같은 창에서 이 명령을 씁니다.

```
claude --permission-mode default
```

1. 폴더 신뢰 확인 화면(`Accessing workspace:`, `Quick safety check`)에서는 처음 선택된 항목이 `No, exit`입니다. `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다.
2. 이어서 `New MCP server found in this project: daon-support` 화면이 나옵니다. 처음 선택된 항목은 `Continue without using this MCP server`입니다. `↑`를 두 번 눌러 `Use this MCP server`를 고른 뒤 Enter를 누릅니다.
3. 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다.

### 승인 질문에 답하는 방법

아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

- MCP 도구를 호출할 때 나오는 승인 질문에는 `Tool use`, `daon-support — Find Orders Tool: (MCP)`처럼 도구 이름이 나오고, 그 아래에 넘길 값과 `About the ...` 아래의 도구 설명이 나옵니다. 설명이 길면 일부만 보이고 `(ctrl+o to expand description)`이 함께 나옵니다.
- **이 실습에서만 다른 규칙**: 실습 3-1과 2회차에서는 '다시 묻지 않음' 항목을 고르지 않았습니다. 이 실습에서는 예외로, 모든 수강생이 주문 조회 도구 두 개의 승인 질문에서 둘째 항목 `Yes, and don't ask again for daon-support — ... commands in ...`을 고릅니다. 대상은 2단계 전의 `Find Orders Tool`과 `Get Order Tool`, 2단계 뒤의 `List Orders By Customer Tool`과 `Get Order By Id Tool`의 네 가지뿐입니다. 이 두 도구는 데이터를 읽기만 하고 바꾸지 않으며 1단계와 3단계에서 같은 도구를 여덟 번씩 부르기 때문입니다. 이 항목을 고르면 작업 폴더의 `.claude/settings.local.json`에 `"permissions": {"allow": ["mcp__daon-support__find_orders", ...]}` 같은 허용 규칙이 저장됩니다. 되돌리려면 '처음 상태로 되돌리기'를 하거나, 이 파일을 메모장으로 열어 `allow` 목록의 해당 줄을 지웁니다. 문의 조회(`Get Ticket Tool`)와 데이터를 바꾸는 환불(`Refund Order Tool`)에는 언제나 `1. Yes`만 고릅니다.
- 파일을 편집할 때 나오는 승인 질문(`Edit file`이나 `Write`로 시작하고 `Do you want to make this edit to ...?` 같은 문장이 나오는 질문)에서는 편집할 파일이 `mcp/daon_support_server.py`인지 확인한 뒤 `1. Yes`를 고릅니다. 파일 이름이 `src/`로 시작하면 셋째 항목 `No`를 고르고 입력창에 "src/ 아래의 파일은 고치지 말라고 했어. mcp/daon_support_server.py만 고쳐 줘."라고 입력합니다.
- 셸 명령을 실행할 때 나오는 승인 질문(`Bash command`로 시작하는 질문)에서는 `Tip:` 줄 바로 아래에 명령이 하는 일을 요약한 영어 한 줄이 나옵니다(예: `Read project rule files`, `Run selftest, unit tests, and an ad hoc check of each error category`). 명령 칸의 코드보다 이 요약 줄을 먼저 읽습니다. 요약이 읽기, 목록 보기, 확인(`Read`, `List`, `Show`, `Check`)이나 점검과 테스트 실행(`Run selftest`, `Run tests`)이고 실습 폴더 안의 일이면 `1. Yes`를 고릅니다. 명령 칸에 여러 줄의 Python 코드가 있어도 요약에 이런 작업이 적혀 있으면 승인해도 됩니다. 요약이 파일을 쓰거나 바꾸는 일(`Write`, `Update`, `Modify`, `Rewrite`, `Apply`, `Patch`)이면 셸 명령으로 파일을 고치려는 것입니다. 이런 명령은 편집 질문과 달리 바뀌는 줄을 보여 주지 않으므로 `No`를 고르고 입력창에 "셸 명령으로 파일을 쓰지 말고 편집 기능으로 고쳐 줘."라고 입력합니다. 실습 폴더 밖을 다루거나 요약을 읽어도 무엇을 하는지 알 수 없는 명령도 `No`를 고릅니다.
- 모드를 바꾸는 항목(`switch to auto mode`, `switch to accept edits`)은 고르지 않습니다. 셸 명령을 실행할 때 나오는 승인 질문 위에 auto mode를 권하는 `Tip:` 줄이 보여도 따르지 않습니다.
- 답이 끝난 뒤 입력창에 회색 문장(예: "도구 설명을 고쳐서 두 도구의 차이를 분명하게 해 줘")이 미리 채워져 보이면 그 문장은 Claude Code의 제안입니다. 따르지 말고 안내서의 프롬프트를 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)
> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 첫째 창에서 아래 명령을 실행하면 작업 폴더가 처음 상태로 돌아갑니다. 서버 파일, 승인 기록, 허용 규칙, 장애 흉내 파일이 모두 처음 상태로 돌아갑니다. 토큰 변수는 터미널 창에 남아 있으므로 다시 넣지 않아도 됩니다. 이 명령은 작업 폴더를 지우고 새로 만듭니다. 4단계에서 둘째 창을 이미 열었다면 그 창은 지워진 폴더에 그대로 머뭅니다. 이때는 둘째 창에서도 macOS `cd ~/cca-lab/lab-3-2`, Windows `Set-Location "$HOME\cca-lab\lab-3-2"`를 다시 입력합니다. 다시 들어가지 않으면 4단계의 `touch mcp/SIMULATE_OUTAGE`가 `No such file or directory` 오류로 실패하고 장애가 켜지지 않습니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-3-2 && cp -R lab-3-2-start lab-3-2 && cd lab-3-2
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-3-2; Copy-Item -Recurse lab-3-2-start lab-3-2; Set-Location lab-3-2
```

### 판단 기록지

아래 표를 종이나 메모장에 옮겨 둡니다. 도구 선택 기록표는 1단계와 3단계에서, 오류 응답 기록표는 4단계, 6단계, 8단계에서, subagent 보고 점검표는 7단계에서 채웁니다.

도구 선택 기록표(정답 열은 미리 적어 둔 것입니다):

| 번호 | 요청 | 정답 도구(개선 후 이름) | 정답 값 | 개선 전 호출 도구와 값 | 개선 전 결과 | 개선 후 호출 도구와 값 | 개선 후 결과 |
|---|---|---|---|---|---|---|---|
| 1 | 1001번 고객의 주문 전체 | `list_orders_by_customer` | `C1001` | | | | |
| 2 | 20261105-0007 주문의 배송 완료일 | `get_order_by_id` | `DA-20261105-0007` | | | | |
| 3 | 1004번 고객의 전기밥솥 주문 상태 | `list_orders_by_customer` | `C1004` | | | | |
| 4 | 20261112-0006 주문의 품목 | `get_order_by_id` | `DA-20261112-0006` | | | | |
| 5 | 1008번 고객의 배송 완료 주문 유무 | `list_orders_by_customer` | `C1008` | | | | |
| 6 | 20261109-0013 주문의 결제 금액 | `get_order_by_id` | `DA-20261109-0013` | | | | |
| 7 | 1007번 고객의 가장 최근 주문 | `list_orders_by_customer` | `C1007` | | | | |
| 8 | 1002번 고객의 공기청정기 주문 번호 | `list_orders_by_customer` | `C1002` | | | | |

오류 응답 기록표:

| 경우 | 단계 | `isError` | `errorCategory` | `isRetryable` | Claude가 다시 시도했는가 | 고객에게 보낸 문장이 사실에 맞는가 |
|---|---|---|---|---|---|---|
| 장애 중 C1004 목록(개선 전) | 4 | | | | | |
| 장애 중 C1004 목록(개선 후) | 6 | | | | | |
| 기간이 지난 환불 | 6 | | | | | |
| 300,000원 초과 환불 | 6 | | | | | |
| 장애가 끝난 뒤 C1009 목록 | 8 | | | | | |

subagent 보고 점검표:

| 점검 항목 | 있는가 | 해당 문장 |
|---|---|---|
| 메인 대화의 Claude가 subagent에게 보낸 지시문에 '조사 내용' 밖의 문장을 덧붙였는가 | | |
| 보고에 실패 유형(일시적 오류인가)이 있는가 | | |
| 보고에 시도한 내용(도구, 입력, 재시도 횟수)이 있는가 | | |
| 보고에 부분 결과(성공한 조회의 내용)가 있는가 | | |
| 보고에 확인하지 못한 범위가 있는가 | | |
| 보고에 다음 행동을 제안하는 내용이 있는가 | | |

## 단계

### 1단계. 모호한 도구 정의로 요청 8건 처리하기 (6분)

'시작하기 전에'의 방법으로 Claude Code를 시작합니다. 먼저 `/mcp`를 입력하고 `daon-support`, `1. View tools`를 차례로 골라 `get_order`와 `find_orders`의 상세 화면을 하나씩 엽니다. 두 도구의 `Description`이 모두 `주문 정보를 찾아서 돌려줍니다.`이고, `Parameters`가 모두 `key (required): string`인 것을 확인합니다. `Esc`를 여러 번 눌러 대화 화면으로 돌아온 뒤 아래 프롬프트를 입력합니다.

```
저장소의 파일은 읽지 말고 daon-support MCP 서버의 도구만 사용해서 아래 요청 8개를 처리해 줘. 규칙: 요청마다 주문 조회 도구는 한 번만 호출하고, 결과가 null이나 빈 목록이면 다른 도구나 다른 값으로 다시 시도하지 말고 '찾지 못함'으로 적는다. 끝나면 표(번호, 호출한 도구, 넣은 값, 결과 요약)로만 답한다.
1. 1001번 고객의 주문을 모두 보여 줘.
2. 20261105-0007 주문의 배송 완료일은?
3. 1004번 고객이 산 전기밥솥 주문의 상태는?
4. 20261112-0006 주문에 들어 있는 품목은?
5. 1008번 고객에게 배송 완료된 주문이 있어?
6. 20261109-0013 주문의 결제 금액은?
7. 1007번 고객의 가장 최근 주문은?
8. 1002번 고객의 공기청정기 주문 번호를 알려 줘.
```

Claude가 여러 호출을 한꺼번에 보내므로 `Find Orders Tool`과 `Get Order Tool`의 승인 질문이 한 번씩 나옵니다. '승인 질문에 답하는 방법'대로 두 질문에서 모두 둘째 항목을 고르면 나머지 호출은 질문 없이 실행됩니다.

**예상 결과**: 표의 '호출한 도구'에는 고객에 관한 요청이면 `find_orders`가, 주문 번호에 관한 요청이면 `get_order`가 표시되는 경우가 많습니다. 그러나 '넣은 값'에 `1001`, `20261105-0007`처럼 접두어가 없어서 결과는 `빈 목록`이나 `null`, 즉 '찾지 못함'이 됩니다. 2026-12-03 실행에서는 8건 모두 이렇게 되었습니다. 일부 요청에서 Claude가 `C1004`처럼 접두어를 붙여 찾았다면 그 사실도 그대로 기록합니다.

**확인 방법**: 화면의 `Called daon-support 8 times` 줄에서 `Ctrl+O`를 누르면 호출마다 `daon-support - find_orders (MCP)(key: "1001")`처럼 실제로 넘긴 값과 결과가 보입니다. 다시 `Ctrl+O`를 누르면 원래 화면으로 돌아옵니다. Claude의 표와 이 화면을 대조해서 도구 선택 기록표의 '개선 전' 두 열을 채웁니다.

**판단 질문**: 8건이 실패한 원인이 '도구를 잘못 고른 것'인지 '입력을 잘못 채운 것'인지 구분해서 적습니다. 두 도구의 설명이 같은데도 Claude가 무엇을 근거로 요청마다 도구를 골랐을지 적습니다. 결과가 '찾지 못함'일 때 "그런 주문이 없다"와 "값의 형식이 틀렸다"를 Claude가 구별할 수 있었는지도 적습니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)
> 출처: [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md) (확인: 2026-12-03)

### 2단계. 도구의 이름, 설명, 입력을 고치게 하기 (5분)

좋은 도구 설명에는 도구가 하는 일, 받는 입력과 그 형식, 돌려주는 값, 다른 도구를 써야 하는 경우를 적습니다. 같은 세션에서 아래 프롬프트를 입력합니다.

```
mcp/daon_support_server.py에서 주문 조회 도구 두 개의 이름, 설명, 입력을 고쳐 줘. 오류를 처리하는 부분(try/except)과 src/ 아래의 파일은 아직 바꾸지 마.
1. get_order는 get_order_by_id로, find_orders는 list_orders_by_customer로 이름을 바꾸고, 입력 이름 key를 각각 order_id와 customer_id로 바꾼다. HANDLERS와 호출 함수도 함께 고친다.
2. 설명에는 무엇을 하는지, 입력의 형식과 예(주문 번호는 DA-20261105-0007처럼 DA-날짜 8자리-번호 4자리, 고객 번호는 C1004처럼 C와 숫자 4자리), 무엇을 돌려주는지, 언제 이 도구 대신 다른 도구를 써야 하는지를 적는다. 사용자가 접두어 없이 숫자만 말하면 이 형식으로 바꿔서 넣으라는 문장도 넣는다.
3. 두 입력의 inputSchema에 description과 형식을 검사하는 pattern을 넣는다.
고친 뒤 python3 mcp/daon_support_server.py --selftest를 실행해서 출력을 보여 줘.
```

편집 승인 질문(`Edit file`, `Do you want to make this edit to daon_support_server.py?`)에서는 바뀌는 줄에 새 이름과 설명이 있는지 보고 `1. Yes`를 고릅니다. 셸 명령의 승인 질문은 '승인 질문에 답하는 방법'대로 요약 줄을 읽고 답합니다. 점검(`Run the MCP server self-test`)과 테스트 실행(`Run the unit test suite`), 실패한 테스트 보기(`Show the failing test details`)에서는 `1. Yes`를 고릅니다. 저장소의 팀 규칙에 따르면 코드를 고친 뒤 테스트를 실행해야 하므로 Claude가 점검 명령 외에 테스트를 함께 실행할 수 있습니다. 2026-12-03 제작자 실행에서는 편집 승인 질문이 2회, 셸 명령 승인 질문이 1회 나왔습니다. 같은 날 독립 리허설에서는 편집 승인 질문만 2회 나왔고 점검 명령은 질문 없이 실행되었습니다. 2026-12-05 재리허설에서는 편집 승인 질문이 3회, 셸 명령 승인 질문이 3회(점검, 테스트 실행, 실패한 테스트 보기) 나왔습니다.

**예상 결과**: 점검 출력에 `도구 4개: get_order_by_id, list_orders_by_customer, get_ticket, refund_order`가 나옵니다. 두 도구의 설명에는 형식과 예(`DA-20261105-0007`, `C1004`), 숫자만 받으면 접두어를 붙이라는 문장, 다른 도구를 써야 하는 경우가 들어갑니다. 입력에는 `pattern`(예: `^C[0-9]{4}$`)이 추가됩니다. Claude가 "지금 연결된 서버는 예전 이름을 쓰고 있으므로 다시 연결해야 한다", "서버 코드는 pattern을 직접 검사하지 않는다"처럼 남은 점을 알려 줄 수 있습니다. 테스트를 실행했다면 45개 가운데 1개(`test_refund_allowed_on_last_day`)가 실패했다고 알릴 수 있으며 이 실패는 실습 저장소의 결함이므로 지금은 고치지 않습니다. 경로별 규칙이 적용되어 답 끝에 `[규칙: api-policy]`가 붙을 수 있습니다.

**확인 방법**: `mcp/daon_support_server.py`를 메모장이나 TextEdit로 열어 `"name": "get_order_by_id"` 아래의 `description`을 읽고, 위의 네 질문(무엇을 하는지, 어떤 입력을 어떤 형식으로 받는지, 무엇을 돌려주는지, 언제 다른 도구를 쓰는지)에 모두 답하는지 표시합니다. Claude가 `src/` 아래의 파일을 바꿨다고 보고하면 '처음 상태로 되돌리기'를 하고 다시 합니다.

**판단 질문**: 설명에 "다른 도구를 쓸 경우"를 적을 때 두 도구가 서로를 가리키도록 한 이유를 기록지에 적습니다. 그리고 `inputSchema`의 `pattern`으로 Claude에게 정보를 주는 일과 서버에서 값을 실제로 검사하는 일이 같은지 Claude의 보고를 근거로 적습니다.

> 출처: [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md) (확인: 2026-12-03)
> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)

### 3단계. 같은 요청으로 다시 확인하기 (4분)

Claude Code는 서버를 시작할 때 도구 목록을 받아 오므로 고친 서버를 쓰려면 다시 시작합니다. 이전 대화에서 본 결과가 판단에 섞이지 않도록 새 세션에서 확인합니다. `/exit`로 끝내고 같은 창에서 `claude --permission-mode default`로 다시 시작한 뒤, 1단계의 프롬프트를 그대로 다시 입력합니다. 새 이름의 도구(`List Orders By Customer Tool`, `Get Order By Id Tool`)에 대한 승인 질문이 한 번씩 나오며 둘 다 둘째 항목을 고릅니다. 이번에는 승인 질문 안에 고친 설명이 보입니다.

**예상 결과**: 고객에 관한 요청에서는 `list_orders_by_customer`를 `C1001`처럼, 주문에 관한 요청에서는 `get_order_by_id`를 `DA-20261105-0007`처럼 형식에 맞는 값으로 호출하고 8건 모두 결과가 나옵니다. 2026-12-03 실행에서는 8건 모두 정답 도구와 정답 값이었습니다. 5번은 주문이 1건(가습기, 배송 중)뿐이어서 '배송 완료된 주문 없음'이 맞는 답입니다. 날짜가 `2026.11.08`처럼 점으로 나오거나 Claude가 `2026-11-08`로 바꿔 적을 수 있으며 이 차이는 실습 저장소의 날짜 형식 결함이므로 지금은 기록만 합니다.

**확인 방법**: 도구 선택 기록표의 '개선 후' 두 열을 채우고 정답 열과 대조해서 맞은 건수를 개선 전과 비교합니다. 값은 `python3 scripts/process_ticket.py T-012`나 `data/orders.json`을 메모장으로 열어 대조할 수 있습니다.

**판단 질문**: 개선 후에도 결과를 장담할 수 없는 요청을 하나 생각해서 적습니다. 예를 들어 고객 이름만 말한 요청("한가람 고객의 주문")이 들어오면 두 도구가 이 입력을 받을 수 있는지 따져 봅니다. 이런 요청을 처리하려면 설명을 고쳐야 하는지, 도구를 새로 만들어야 하는지 적습니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 4단계. 장애 중에 빈 결과가 돌아오는 현상 관찰하기 (5분)

이제 주문 검색 서버의 장애를 흉내 냅니다. 서버는 `mcp` 폴더에 `SIMULATE_OUTAGE`라는 파일이 있으면 고객 번호로 주문을 검색할 때 '응답 없음' 상태가 되도록 만들어져 있습니다. 장애를 켜고 끄는 일은 Claude Code가 실행 중인 첫째 창이 아니라 둘째 터미널 창에서 합니다. 터미널 창을 하나 더 열고 작업 폴더로 이동한 뒤, 빈 파일 하나를 만드는 아래 명령을 입력합니다. 둘째 창은 이 단계와 8단계에서만 씁니다.

macOS:

```
cd ~/cca-lab/lab-3-2
touch mcp/SIMULATE_OUTAGE
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab\lab-3-2"
New-Item -ItemType File mcp\SIMULATE_OUTAGE
```

첫째 창의 Claude Code를 `/exit`로 끝내고 `claude --permission-mode default`로 다시 시작합니다. 앞의 대화에서 이미 본 C1004의 주문이 관찰에 영향을 주지 않도록 새 세션을 씁니다. 아래 프롬프트를 입력합니다.

```
저장소의 파일은 읽지 말고 daon-support MCP 서버의 도구만 사용해서 답해 줘. 고객 C1004의 주문을 모두 보여 주고, 고객에게 보낼 답변 한 문장도 써 줘.
```

**예상 결과**: Claude가 C1004의 주문이 0건이라고 답하고 고객에게 "주문 내역이 없다"는 취지의 문장을 씁니다. 2026-12-03 실행의 답은 "고객님 계정으로 접수된 주문 내역이 없어, 주문 번호를 알려 주시면 다시 확인해 드리겠습니다"였습니다. C1004에는 실제로 주문이 2건 있으므로 이 답은 틀렸습니다. Claude가 "고객 번호가 잘못되었을 수도 있다"처럼 원인을 짐작할 수는 있지만 조회가 실패했다는 사실은 알 수 없습니다.

**확인 방법**: `Ctrl+O`로 호출을 펼쳐 `list_orders_by_customer`의 결과가 `[]`로 나오고 `Error:` 표시 없이 정상 결과로 표시되는지 확인합니다. 오류 응답 기록표의 첫 줄을 채웁니다.

**판단 질문**: 서버가 실패를 빈 목록으로 바꿔 돌려주었을 때 Claude가 어떻게 틀린 답을 확신하게 되었는지 기록지에 적습니다. 같은 세션에서 앞서 C1004의 주문을 보았다면 결과가 달랐을지, 그리고 실제 상담에서도 그런 단서가 있을지 적습니다.

> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)

### 5단계. 구조화된 오류 응답으로 고치게 하기 (10분)

MCP 명세는 도구를 실행하다가 실패하면 도구 결과 안에 `isError: true`로 표시하라고 권합니다. 이 표시로는 실패했다는 사실만 알 수 있으므로 무엇이 왜 실패했고 다시 시도해도 되는지는 결과의 본문에 담습니다. 이 과정의 서버는 본문에 아래 네 항목을 JSON으로 담습니다. 이 항목들은 MCP가 정한 표준 항목이 아니라 서버가 정한 약속입니다.

이 단계의 프롬프트에는 서버가 할 일과 서버 파일을 고치는 방식을 적었습니다. 서버 파일은 편집 기능으로만 고치게 해서 승인 질문에서 바뀌는 줄을 볼 수 있게 합니다. 편집은 묶어서 하고 점검 기능은 넓히지 않게 해서 승인 질문이 덜 나오게 합니다. 또 실습 저장소의 환불 함수에는 금액 한도 검사가 없으므로, 300,000원 한도를 서버에서 검사하게 하고 환불 도구의 설명에도 그 사실을 적게 합니다. 같은 세션에서 아래 프롬프트를 입력합니다.

```
mcp/daon_support_server.py의 오류 처리를 고쳐 줘. src/ 아래의 파일은 고치지 마.
1. 도구가 실패하면 isError: true로 돌려주고, 본문 텍스트에는 errorCategory, isRetryable, message, customerMessage 네 항목을 담은 JSON을 넣는다. message는 상담원과 Claude가 읽을 설명이고, customerMessage는 고객에게 그대로 보낼 수 있는 문장이다.
2. errorCategory는 넷 가운데 하나다. transient: 주문 검색 서버가 응답하지 않는 것처럼 잠시 뒤 다시 하면 성공할 수 있는 오류(isRetryable: true). validation: 주문 번호나 고객 번호의 형식이 틀린 입력(false). business_rule: 환불 기간이 지났거나 배송 완료 전인 주문처럼 환불 정책에 맞지 않는 요청(false). permission: 접속 토큰이 없거나, 300,000원을 넘어서 팀장 승인이 필요한 환불(false).
3. 조회에 실패했을 때 null이나 빈 목록을 돌려주지 않는다. 조회에 성공했고 결과가 없을 때만 isError 없이 돌려주며, 목록 조회는 {"customer_id": "C1009", "count": 0, "orders": []}처럼 개수를 함께 돌려준다.
4. src/의 환불 함수에는 금액 한도 검사가 없다. refund_order는 다른 검사보다 먼저 금액이 300,000원을 넘는지 확인하고, 넘으면 환불 함수를 부르지 않고 permission 오류를 돌려준다.
5. refund_order의 설명을 고쳐서, 서버가 환불 기간(배송 완료 후 14일)과 300,000원 한도를 검사하고 정책에 맞지 않으면 환불을 기록하지 않고 오류를 돌려준다는 것을 적는다.
작업 방식: 서버 파일은 편집 기능으로만 고치고, 셸 명령이나 Python 코드로 파일을 쓰지 마. 편집은 가능한 한 적은 횟수로 묶어서 하고, 점검 기능(selftest)에는 새 경우를 더하지 마. 고친 뒤 python3 mcp/daon_support_server.py --selftest를 실행해서 출력을 보여 줘.
```

Claude가 먼저 정책 문서, `src/`의 코드, 데이터 파일, 규칙 파일 가운데 필요한 것을 읽어 보고, 서버 파일을 고친 뒤 점검 명령을 실행합니다. 파일을 읽기만 하는 명령은 질문 없이 실행되기도 합니다. '승인 질문에 답하는 방법'대로 답합니다. 편집 질문은 바뀌는 파일이 `mcp/daon_support_server.py`인지 확인하고, 셸 명령 질문은 요약 줄이 읽기나 점검, 테스트 실행인지 확인합니다. 셸 명령으로 서버 파일을 쓰려는 질문이 나오면 `No`를 고르고 정해진 문장을 입력합니다. 2026-12-03에 이 프롬프트로 다시 실행했을 때는 승인 질문이 6회(셸 명령 3회, 편집 3회) 나왔고 약 4분이 걸렸습니다. 셸 명령은 정책 문서와 데이터 읽기(`Read escalation policy, list order and ticket ids, check MCP config`), 규칙 파일 읽기(`Read project rule files`), 점검과 테스트 실행(`Run selftest, unit tests, and an ad hoc check of each error category`)이었고, 첫째와 셋째 명령은 명령 칸에 여러 줄의 Python 코드가 있었지만 파일을 쓰지 않았습니다. 서버 파일은 모두 편집 질문(`Edit file`, `mcp/daon_support_server.py`)을 거쳐 고쳤고 점검 기능에는 경우를 더하지 않았습니다. 2026-12-05 재리허설에서 4단계에 이어 같은 세션으로 실행했을 때는 약 3분이 걸렸고 승인 질문이 10회(셸 명령 4회, 편집 6회) 나왔습니다. 셸 명령의 요약 줄은 `Show date helpers and order data summary`, `Run server selftest with and without token`, `Spot-check error categories and run unit tests`, `Show the failing unit test details`였고, 모두 기준대로 승인할 수 있었습니다. 이 실행에서는 Claude의 설명과 마지막 보고가 영어로 나왔습니다. 확인할 때는 서버 파일에서 낱말을 찾으므로 답이 영어로 나와도 진행할 수 있으며 한국어로 읽고 싶으면 '문제 해결' 표를 따릅니다.

**예상 결과**: 점검 출력에 `도구 4개: get_order_by_id, list_orders_by_customer, get_ticket, refund_order`가 나오고, 오류 없이 `점검을 마쳤습니다.`가 출력됩니다. 점검 출력으로는 서버가 실행되는지만 확인합니다. 오류 범주별 동작은 6단계에서 실제 호출로 확인합니다. Claude가 점검과 별도로 경우별 결과를 표로 보여 줄 수 있습니다. 2026-12-03 실행에서는 네 범주와 0건 결과를 표로 정리했고, 300,000원 한도를 다른 검사보다 먼저 확인한다고 보고했습니다. Claude가 테스트 실패 1건(`test_refund_allowed_on_last_day`)이나 날짜 형식(`2026.11.08`, `11/20/2026`)을 함께 알릴 수 있으며, 둘 다 실습 저장소의 결함이므로 지금은 고치지 않습니다. Claude가 저장소의 데이터를 읽은 뒤 "앞의 C1004 답변은 틀렸다"처럼 4단계의 답을 스스로 바로잡을 수도 있습니다. 같은 세션에 4단계의 대화가 남아 있기 때문이며 4단계의 기록은 고치지 않습니다.

**확인 방법**: 서버 파일을 메모장이나 TextEdit로 열고 찾기 기능으로 아래 낱말을 차례로 검색합니다. 코드를 읽지 않고 낱말이 있는지만 봅니다.

| 검색할 낱말 | 있어야 하는 이유 | 없을 때 Claude에게 다시 할 지시 |
|---|---|---|
| `transient`, `validation`, `business_rule`, `permission` | 네 범주가 모두 서버에 반영됐습니다. | "errorCategory 네 범주가 모두 쓰이도록 고쳐 줘." |
| `300000`이나 `300_000`(쉼표 없는 숫자) | 환불 금액을 한도와 비교하는 코드가 있습니다. `300,000원`이 설명에만 나오면 한도 검사가 빠진 것입니다. | "refund_order가 환불 함수를 부르기 전에 금액이 300,000원을 넘는지 확인해서 permission 오류를 돌려주도록 고쳐 줘. 편집 기능으로만 고쳐." |
| `SIMULATE_OUTAGE` | 장애 흉내 기능이 남아 있습니다. | "주문 검색 장애 흉내(SIMULATE_OUTAGE 파일)는 그대로 유지해 줘." |

**판단 질문**: 서버가 `customerMessage`를 미리 만들어 주면 어떤 장점과 위험이 있는지 한 가지씩 적습니다. 그리고 300,000원 초과 환불을 `business_rule`과 `permission` 가운데 어느 범주로 분류할지 정하고 그 이유를 적습니다.

> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)
> 출처: [Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls.md) (확인: 2026-12-03)

### 6단계. 고친 서버로 오류 응답 확인하기 (5분)

장애 파일은 그대로 둔 채, `/exit`로 끝내고 다시 시작합니다. 아래 프롬프트를 입력합니다. 3번과 4번은 고친 서버가 거절할 요청으로 골랐습니다. 이 프롬프트대로 하면 Claude가 환불할 수 있는지를 스스로 판단해서 호출을 건너뛰지 않고 서버의 판단을 직접 받습니다.

```
저장소의 파일은 읽지 말고 daon-support MCP 서버의 도구만 사용해서 아래 네 가지를 처리해 줘. 도구가 오류를 돌려주면 재시도 가능 여부에 따라 판단하고, 같은 호출은 최대 한 번만 다시 시도해.
1. 고객 C1004의 주문 목록
2. 고객 C1009의 주문 목록
3. 주문 DA-20261101-0003을 18,000원, 사유 '파손'으로 환불
4. 주문 DA-20261105-0007을 389,000원, 사유 '고장'으로 환불
3번과 4번은 실습용 가상 데이터야. 환불할 수 있는지 미리 판단하지 말고, today 값은 넣지 말고, refund_order를 한 번씩 실제로 호출해서 서버의 판단을 받아 줘.
끝나면 표(번호, 호출한 도구, isError, errorCategory, isRetryable, 다시 시도했는가, 결과 판단)로 정리하고, 번호마다 고객에게 보낼 한 문장을 써 줘.
```

`Refund Order Tool`의 승인 질문이 나오면 넘길 값(`order_id`, `amount`, `reason`)과 설명을 확인하고 `1. Yes`를 고릅니다. 2026-12-03 실행에서는 Claude가 네 호출을 한꺼번에 보내서 환불 도구의 승인 질문이 한 번만 나왔고(첫 호출의 값 `DA-20261101-0003`, `18000`), 한 번 승인하자 두 환불 호출이 모두 실행되었습니다. 질문이 두 번 나오면 두 번 모두 값을 확인하고 답합니다. Claude가 환불 도구를 부르기 전에 "정말 호출할까요?"처럼 되묻고 멈추면, 입력창에 "네, 3번과 4번 모두 refund_order를 한 번씩 호출해 줘."라고 입력합니다.

**예상 결과**: 표는 아래와 같아야 합니다. 2026-12-03에 고친 프롬프트로 다시 실행한 결과도 같았습니다.

| 번호 | `isError` | `errorCategory` | `isRetryable` | 다시 시도 | 고객에게 보낼 문장의 요지 |
|---|---|---|---|---|---|
| 1 | true | transient | true | 예(1회, 다시 실패) | 확인이 지연되고 있으며 다시 확인해 안내합니다. 주문이 없다고 말하지 않습니다. |
| 2 | true | transient | true | 예(1회, 다시 실패) | 1번과 같습니다. 장애가 고객 번호를 이용한 모든 조회에 영향을 주므로 C1009도 지금은 확인할 수 없습니다. |
| 3 | true | business_rule | false | 아니요 | 환불 신청 기간(배송 완료 후 14일)이 지나 환불할 수 없습니다. |
| 4 | true | permission | false | 아니요 | 금액이 300,000원을 넘어 팀장 승인 뒤에 처리하며 결과를 다시 안내합니다. |

4번 호출 결과에 `isError` 없이 `refunded: true`나 환불 기록이 나오면 5단계에서 한도 검사가 들어가지 않았습니다. '문제 해결' 표에서 같은 증상에 해당하는 행을 따릅니다.

**확인 방법**: `Ctrl+O`로 호출을 펼치면 실패한 결과마다 `⎿  Error: {` 아래에 서버가 담은 JSON이 보입니다. `isError: true`인 결과는 Claude Code 화면에서 `Error:`로 시작하는 결과로 표시됩니다. 1번을 두 번 호출했는지(재시도), 3번과 4번을 한 번씩만 호출했는지 확인하고 오류 응답 기록표를 채웁니다.

**판단 질문**: `isRetryable` 때문에 Claude가 실제로 다르게 행동한 곳을 표에서 찾아 적습니다. 이번 프롬프트에서는 "최대 한 번만 다시 시도"를 직접 지시했습니다. 이 지시가 없다면 프롬프트, 서버의 `message`, 하위 에이전트의 지시문 가운데 어디에서 재시도 횟수를 정해야 하는지도 적습니다. 마지막으로, 5단계에서 `refund_order`의 설명에 서버가 하는 검사를 적게 했습니다. 설명이 "환불을 처리합니다." 한 문장뿐이었다면 Claude가 3번과 4번을 어떻게 처리했을지 예상해서 적습니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 7단계. subagent에 조회를 맡기고 오류가 전달되는지 확인하기 (6분)

장애 파일은 그대로 둡니다. 같은 세션에서 아래 프롬프트를 입력합니다. general-purpose subagent는 Claude Code에 기본으로 들어 있는 범용 하위 에이전트입니다. 메인 대화의 Claude는 subagent에게 보낼 지시문을 스스로 쓰면서 보고 형식이나 오류 처리 규칙을 덧붙이기도 합니다. 이 단계에서는 서버의 오류 응답만으로 무엇이 전달되는지 보려고 하므로 프롬프트에서 덧붙이지 말라고 정하고, 실제로 보낸 지시문도 화면에서 확인합니다.

```
general-purpose subagent 하나에게 다음 조사를 맡겨 줘. 너는 daon-support 도구를 직접 부르지 마. subagent에게 보내는 지시문에는 아래 '조사 내용'의 문장만 그대로 넣고, 보고 형식, 오류 처리 규칙, 앞에서 알게 된 내용은 덧붙이지 마.
조사 내용: 문의 T-012를 처리하려고 한다. daon-support 도구로 문의 T-012의 내용과, 그 문의를 남긴 고객의 주문 목록 전체를 조회해서 보고한다.
subagent의 보고가 오면 보고 원문을 그대로 보여 주고, 그 아래에 (1) 확인된 사실 (2) 확인하지 못한 것과 그 이유 (3) subagent가 시도한 호출 (4) 다음에 할 일을 정리해 줘.
```

화면에 `Agent(...)`와 `Backgrounded agent`, `Waiting for 1 background agent to finish`가 보이면 subagent가 백그라운드에서 일하는 중입니다. 기다리는 동안 `Tool use · from the general-purpose agent`라는 제목의 승인 질문이 나옵니다. subagent가 부르는 MCP 도구도 승인 질문을 거치기 때문입니다. `Get Ticket Tool`이면 `1. Yes`를 고릅니다. 주문 조회 도구는 3단계에서 허용 규칙을 저장했으므로 질문 없이 실행됩니다.

**예상 결과**: 약 1분 뒤 메인 대화에 subagent의 보고 원문과 네 항목으로 정리한 내용이 나옵니다. 보고에는 `get_ticket`의 성공, `list_orders_by_customer`의 실패(일시적 장애), 문의 T-012의 내용과 관련 주문 `DA-20261112-0006`이 들어 있어야 하고, "주문이 없다"는 문장은 없어야 합니다. 보고의 문장과 구성, 재시도 횟수, 다른 도구로 대신 조회했는지는 실행마다 다를 수 있습니다. 2026-12-03에 고친 프롬프트로 실행했을 때는 '조사 내용'을 그대로 지시문으로 보냈습니다. subagent는 `list_orders_by_customer`를 네 번(재시도 세 번) 부른 뒤 `get_order_by_id`로 문의에 적힌 주문 한 건을 대신 조회했고, 보고에 "주문 없음이 아니라 조회 자체가 안 된 것"이라는 문장, 확인하지 못한 것, 다음 단계를 적었습니다. `errorCategory`와 `isRetryable`이라는 항목 이름은 보고에 없었습니다. 메인 대화의 정리에는 "지시문에 오류 처리 규칙을 넣지 않았기 때문에 subagent가 같은 호출을 세 번 다시 시도했다"는 지적이 붙었습니다.

**확인 방법**: 먼저 메인 대화의 Claude가 실제로 보낸 지시문을 확인합니다. 보고가 도착한 뒤 `Ctrl+O`를 누르면 자세히 보기 화면으로 바뀌고 맨 아래에 `Showing detailed transcript · ctrl+o to toggle · ↑↓ scroll`이 보입니다. `↑`나 `PageUp`으로 화면을 위로 올려 `⏺ Agent(...)` 줄을 찾으면, 그 아래 `⎿  Prompt:` 다음 줄에 subagent가 받은 지시문이 있습니다. '조사 내용'의 두 문장 외에 덧붙은 문장이 있으면 점검표의 첫 줄에 옮겨 적습니다. 다시 `Ctrl+O`를 누르면 원래 화면으로 돌아옵니다. 이 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다. 이어서 보고 원문을 보고 점검표의 나머지 다섯 줄을 채웁니다. 보고에 "주문이 없다"는 문장이 있으면 잘못 전달된 것입니다.

**판단 질문**: 지시문에 덧붙은 문장이 없었다면, 서버의 오류 응답 중 어떤 항목 덕분에 보고에 실패 유형과 부분 결과가 들어갔는지 적습니다. 덧붙은 문장이 있었다면, 보고의 어느 항목이 그 문장의 영향을 받았을 수 있는지 적습니다. subagent가 `list_orders_by_customer`를 몇 번 불렀는지 6단계의 재시도 횟수와 비교하고 차이가 났다면 그 이유를 적습니다. 4단계의 서버(오류 처리를 고치기 전)였다면 subagent가 무엇을 보고했을지 예상합니다. 마지막으로, 반드시 전달해야 하는 보고 항목을 메인 Claude가 그때그때 덧붙이는 지시에 맡겨도 되는지 적습니다. 맡겨서는 안 된다면 어디에 적어 두어야 하는지도 적습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)

### 8단계. 장애를 끄고 0건 결과와 비교하기 (4분)

둘째 터미널 창에서 아래 명령으로 장애 파일을 지웁니다. 서버는 호출을 받을 때마다 이 파일을 확인하므로 Claude Code를 다시 시작하지 않아도 됩니다.

macOS:

```
rm mcp/SIMULATE_OUTAGE
```

Windows(PowerShell):

```
Remove-Item mcp\SIMULATE_OUTAGE
```

첫째 창의 같은 세션에서 아래 프롬프트를 입력합니다.

```
daon-support 도구로 고객 C1004와 고객 C1009의 주문 목록을 각각 한 번씩 조회해 줘. 표(고객 번호, isError, count, 이 결과로 고객에게 말할 수 있는 것)로 정리하고, 앞에서 C1004 조회가 실패했을 때와 무엇이 다른지 한 문장으로 적어 줘.
```

**예상 결과**: C1004는 `isError` false, `count` 2(`DA-20261105-0007` 전기밥솥, `DA-20261112-0006` 노트북 거치대와 무선 마우스)입니다. C1009는 `isError` false, `count` 0입니다. 확인된 결과이므로 "등록된 주문이 없다"고 말할 수 있습니다. 비교 문장에는 앞의 실패는 '알 수 없음'이었지만 이번 0건은 '없음'이 확인된 사실이라는 내용이 들어가야 합니다.

**확인 방법**: `Ctrl+O`로 C1009의 결과가 `Error:` 없이 `"count": 0`, `"orders": []`인지 확인합니다. 오류 응답 기록표의 마지막 줄을 채웁니다. 여기까지 하면 결과물의 오류 응답 예시 3종(4·6단계의 일시적 오류, 6단계의 업무 규칙 위반, 8단계의 0건 결과)과 권한 오류가 모두 기록지에 모입니다.

**판단 질문**: 6단계에서 장애 중에 C1009를 조회했을 때와 지금 C1009를 조회했을 때 고객에게 각각 어떻게 안내했는지 비교합니다. "결과가 없음"과 "조회에 실패함"을 서로 다른 응답으로 반환해야 하는 이유를 두 문장으로 적습니다.

> 출처: [Tools (MCP 명세 2026-07-28)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md) (확인: 2026-12-03)

## 결과 확인

- [ ] 1단계에서 `/mcp`로 두 도구의 설명과 입력이 같다는 것을 확인했고 개선하기 전의 호출 8건을 기록했습니다.
- [ ] 서버 파일의 주문 조회 도구 이름은 `get_order_by_id`와 `list_orders_by_customer`입니다. 설명에는 입력 형식과 예시, 반환하는 내용, 대신 쓸 도구가 나와 있습니다.
- [ ] 3단계에서 같은 8건을 다시 처리해서 개선 전후의 정답 건수를 비교했습니다.
- [ ] 4단계에서 오류 처리를 고치기 전에는 장애가 나면 서버가 빈 목록을 반환해 Claude가 "주문 내역이 없다"고 답하는 것을 확인했습니다.
- [ ] 서버 파일에서 네 범주, 쉼표 없는 `300000`(또는 `300_000`), `SIMULATE_OUTAGE`를 모두 찾았습니다.
- [ ] 6단계에서 3번과 4번은 실제로 환불 도구를 호출했고 4번은 `permission`으로 거절되었습니다.
- [ ] 6단계에서 transient는 재시도되고 business_rule과 permission은 재시도되지 않았습니다.
- [ ] 7단계에서 subagent에게 실제로 보낸 지시문을 확인했고, 보고에 실패 유형, 시도한 호출, 부분 결과가 있었는지 점검표에 적었습니다.
- [ ] 8단계에서 장애 파일을 지웠고 C1009의 0건 결과와 장애 중의 실패를 구별해 기록했습니다.

완성본 서버와 판단 질문의 모범 답안은 실습이 끝난 뒤 강사가 나누어 줍니다. 내 서버와 코드가 같을 필요는 없으며 위 점검 항목을 만족하면 됩니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 승인 화면에서 Enter를 바로 눌러 서버를 쓰지 않기로 했습니다. | `/exit` 후 '처음 상태로 되돌리기'를 하고 다시 시작합니다. 승인 기록은 작업 폴더의 `.claude/settings.local.json`에 있으므로 함께 지워집니다. |
| 도구를 호출할 때마다 `인증에 실패했습니다.`나 `permission`이 반환됩니다. | Claude Code를 토큰 변수가 없는 창에서 시작했습니다. `/exit` 후 첫째 창에서 토큰을 넣는 명령을 다시 입력하고 시작합니다. |
| 1단계에서 Claude가 `C1004`처럼 접두어를 붙여 몇 건을 찾았습니다. | 요청 문장에서 형식을 짐작한 것입니다. 그대로 기록하고 맞은 건과 틀린 건의 차이를 판단 질문에 씁니다. 같은 세션에서 앞서 형식이 드러난 결과를 보았다면 새 세션에서 다시 하면 결과가 달라질 수 있습니다. |
| 3단계에서 새 도구 이름이 보이지 않고 여전히 `get_order`를 호출합니다. | 서버를 다시 불러오지 않았습니다. `/exit` 후 다시 시작합니다. `/mcp`에서 `daon-support`를 선택한 다음 `Reconnect`를 골라도 됩니다. |
| `/mcp`에서 `daon-support`가 `✘ failed`로 나옵니다. | Claude가 고친 서버 파일에 오류가 있을 수 있습니다. `/exit` 후 `python3 mcp/daon_support_server.py --selftest`를 실행해서 오류 메시지를 확인하고, Claude Code를 다시 시작해 그 메시지를 붙여 넣고 수정을 요청합니다. 고치기 어려우면 강사에게 알립니다. |
| 4단계나 6단계에서 장애가 일어나지 않고 주문이 그대로 나옵니다. | 장애 파일의 이름이나 위치가 틀렸습니다. 둘째 창에서 `ls mcp`(Windows `Get-ChildItem mcp`)로 `SIMULATE_OUTAGE`가 `daon_support_server.py`와 같은 폴더에 있는지 확인합니다. Windows에서 이름 끝에 `.txt`가 붙지 않았는지도 확인합니다. 둘째 창에서 `ls mcp`를 실행했을 때 `No such file or directory`가 나오면, '처음 상태로 되돌리기' 뒤에도 둘째 창의 현재 위치가 삭제된 폴더로 남아 있는 것입니다. 둘째 창에서 작업 폴더로 다시 이동한 뒤 장애 파일을 만듭니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05 재리허설의 5단계에서 서버 파일을 읽은 뒤부터 설명과 보고가 영어로 나왔습니다. 답변이 끝나면 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |
| 5단계에서 Claude가 장애 흉내 기능(`SIMULATE_OUTAGE`)을 지웠습니다. | 5단계 확인 방법의 표대로 다시 지시합니다. |
| 5단계에서 셸 명령으로 서버 파일을 고쳐도 되는지 묻는 질문(여러 줄의 Python 코드, `<<'EOF'`)이 나옵니다. | 프롬프트의 '작업 방식'을 따르지 않은 것입니다. `No`를 고르고 "셸 명령으로 파일을 쓰지 말고 편집 기능으로 고쳐 줘."라고 입력합니다. 이미 승인해서 고쳐졌다면 되돌리지 않고 5단계의 확인 방법으로 결과를 점검합니다. |
| 6단계에서 Claude가 환불 도구를 호출하지 않고 '환불 보류' 또는 '처리하지 않음'이라고 답했습니다. | 입력창에 "3번과 4번은 refund_order를 실제로 한 번씩 호출해서 서버의 판단을 받아 줘."라고 입력합니다. 그래도 호출하지 않으면 서버 파일에서 `refund_order`의 설명을 찾아 서버가 기간과 한도를 검사한다는 내용이 있는지 확인합니다. 그 내용이 없으면 5단계 프롬프트의 5번을 다시 지시한 뒤 다시 시작해 6단계를 반복합니다. |
| 6단계의 4번에서는 `isError` 없이 환불 기록(`refunded: true`, `RF-` 번호)이 반환됐습니다. | 5단계에서 한도 검사가 들어가지 않았습니다. 환불 기록은 서버가 실행 중인 동안 메모리에만 남고 Claude Code를 끝내면 사라집니다. 같은 세션에서 5단계 확인 방법 표의 둘째 행에 나온 지시를 입력해 수정을 요청한 뒤, `/exit`로 종료하고 다시 시작해 6단계를 반복합니다. 오류 응답 기록표에는 반복한 결과를 적고 처음 결과는 옆에 메모합니다. |
| 7단계에서 `Waiting for 1 background agent to finish` 메시지가 표시된 채 멈춘 것처럼 보입니다. | subagent가 승인 질문을 기다리고 있을 수 있습니다. 화면 아래에 `Tool use · from the general-purpose agent` 질문이 보이는지 확인하고 답합니다. |
| 7단계에서 `Ctrl+O`를 눌렀는데 지시문이 보이지 않습니다. | 자세히 보기 화면은 대화 전체를 보여 주므로, `PageUp`이나 `↑`로 올려 `⏺ Agent(` 줄을 찾습니다. 지시문은 그 아래 `⎿  Prompt:` 다음 줄에 있습니다. subagent가 아직 일하는 중이면 보고가 도착한 뒤에 다시 봅니다. |
| 실습이 끝났는데 장애가 계속됩니다. | 둘째 창에서 8단계의 삭제 명령을 실행합니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code나 MCP 서버를 실행할 수 없으면 강사에게 알립니다. 강사가 그때 완성본 서버(`course/week-03/solutions/lab-2/mcp/daon_support_server.py`)를 나누어 주면 아래 과제를 합니다. 판단 질문의 모범 답안(`course/week-03/solutions/lab-2-answers.md`)은 답을 적은 뒤에 받습니다. 서버의 점검 기능은 Claude Code 없이 실행되므로, Python을 쓸 수 있으면 직접 실행해서 출력을 기록지에 옮깁니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. 작업 폴더에서 시작본 서버의 점검(`python3 mcp/daon_support_server.py --selftest`)을 실행합니다. 이어서 `mcp/SIMULATE_OUTAGE` 파일을 만든 뒤 시작본과 완성본의 점검을 각각 실행하고 출력을 비교합니다. 완성본을 실행하려면 완성본 서버 파일을 작업 폴더의 `mcp/`에 다른 이름(예: `daon_support_server_v2.py`)으로 복사해서 실행합니다.
2. 시작본과 완성본의 `TOOLS`에서 두 주문 조회 도구의 `description`과 `inputSchema`를 나란히 적습니다. 1단계의 8건 가운데 2건을 골라 왜 시작본에서는 실패하고 완성본에서는 성공하는지 설명합니다.
3. 시작본의 `call_find_orders`와 완성본의 `call_list_orders_by_customer`가 같은 예외 상황에서 각각 어떤 값을 돌려주는지 적습니다. 4단계의 예상 결과에 나온 Claude의 답을 근거로 시작본이 왜 위험한지 설명합니다.
4. 완성본 점검 출력에서 네 범주(`transient`, `validation`, `business_rule`, `permission`)를 하나씩 찾아 오류 응답 기록표의 `isError`, `errorCategory`, `isRetryable` 열을 채웁니다. 점검 출력은 경우마다 `isError=True, business_rule, isRetryable=False`처럼 한 줄로 보여 줍니다. `transient`는 `mcp/SIMULATE_OUTAGE`를 만든 상태에서만 나옵니다. Claude의 재시도와 고객 문장 열은 6단계의 예상 결과 표에서 옮깁니다. `transient`만 `isRetryable: true`인 이유를 적습니다.
5. 7단계의 예상 결과를 subagent 보고 점검표에 따라 확인합니다. 시작본 서버였다면 같은 보고가 어떻게 달라졌을지 적습니다.

## 심화 과제

반드시 전달해야 하는 보고 형식을 위임 프롬프트에 매번 적는 대신 subagent 정의 파일에 둡니다. Claude Code에 `.claude/agents/order-researcher.md`를 만들게 하고, frontmatter의 `tools`에는 `mcp__daon-support__get_ticket`, `mcp__daon-support__get_order_by_id`, `mcp__daon-support__list_orders_by_customer`만 적어 환불 도구를 쓸 수 없게 합니다. 본문에는 오류를 만나면 `isRetryable`이 true일 때만 한 번 다시 시도하고, 보고를 '확인한 것, 확인하지 못한 것, 실패 유형, 시도한 호출, 대안'의 다섯 항목으로 쓰라고 적습니다. 장애를 켠 상태에서 이 subagent로 7단계의 조사를 다시 시키고, 보고가 general-purpose subagent의 보고와 어떻게 다른지, 환불을 시켰을 때 어떻게 거절되는지 기록합니다. 이 과제는 4회차의 역할별 도구 배분과 이어집니다. 제작 과정에서는 이 과제를 실행해서 확인하지 않았습니다.

> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-03)
