# 실습 3-1. 고객지원 MCP 서버를 팀 범위와 개인 범위로 연결하기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 2.4 |
| 실습 방식 | A |
| 예상 소요 시간 | 35분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 실습 2-1의 완성본(`course/week-02/solutions/lab-1/`), 강사 자료(`course/week-03/materials/mcp/daon_support_server.py`), Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 판단 기록지(종이나 메모장) |
| 결과물 | 프로젝트 `.mcp.json`, 범위별 등록 결과 확인표, 사용자 범위 등록과 해제 기록 |

## 목표

다온상점 고객지원팀은 상담에 쓰는 주문 조회와 환불 기능을 Claude Code에 연결하려고 합니다. 개발팀이 이 기능을 MCP 서버로 만들어 주었습니다. MCP(Model Context Protocol)는 Claude가 외부 기능을 도구로 쓸 수 있게 정한 표준 규약이고 MCP 서버는 그 규약에 따라 도구를 제공하는 프로그램입니다. 팀 전원이 이 서버를 같은 설정으로 쓰되, 서버에 넘기는 접속 토큰은 저장소에 남기지 않아야 합니다. 한 팀원은 같은 서버를 개인 실험용으로도 등록해 보려고 합니다. 실습을 마치면 다음을 할 수 있습니다.

1. MCP 서버를 등록하는 세 범위(로컬, 프로젝트, 사용자)별로 설정을 어디에 저장하고 누구에게 적용하는지 설명하고 팀 공용 서버와 개인 서버의 범위를 고를 수 있습니다.
2. Claude Code에 프로젝트 범위의 설정 파일 `.mcp.json`을 만들게 하고 자격 증명을 환경 변수 확장(`${변수이름}`)으로 분리할 수 있습니다.
3. 프로젝트 서버의 승인 화면, `/mcp`의 연결 상태와 경고, 도구 호출의 승인 질문을 읽고 토큰이 없을 때와 있을 때의 차이를 확인할 수 있습니다.
4. 개인 서버를 사용자 범위에 등록하고 바뀐 위치를 확인한 뒤 원래대로 되돌릴 수 있습니다.

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 제작자가 2026-12-03에 실습을 실행하면서 Claude의 응답을 기다린 시간입니다. 나머지 시간은 프롬프트와 명령을 붙여 넣고, 화면과 승인 질문을 읽고, 판단 기록지를 쓰는 데 씁니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(제작자 실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 테스트, 기록지 준비) | 5분 | 수 초 |
| 1단계 | 3분 | 없음(서버 점검 명령은 바로 끝납니다) |
| 2단계 | 5분 | 약 20초 |
| 3단계 | 7분 | 약 15초 |
| 4단계 | 5분 | 약 30초(승인 질문 2회 포함) |
| 5단계 | 7분 | 명령마다 수 초에서 20초(`claude mcp list`는 서버마다 연결을 확인합니다) |
| 6단계 | 3분 | 수 초 |

### 실습 폴더 만들기

이 실습은 2회차 실습 2-1의 결과(프로젝트 CLAUDE.md, 경로별 규칙, 명령, skill)가 있는 상태에서 시작합니다. 2회차를 끝내지 못했어도 같은 상태를 만들 수 있으므로 모든 수강생이 아래 명령으로 새 작업 폴더 `lab-3-1`을 만듭니다. 아래 명령은 실습 저장소를 복사한 다음 실습 2-1의 완성본(숨김 폴더 `.claude` 포함)을 그 위에 덮어씁니다. 이어서 강사 자료의 MCP 서버를 `mcp` 폴더로 복사한 뒤 처음 상태를 `lab-3-1-start`로 한 벌 더 보관합니다. 과정 자료를 홈 폴더의 `cca-f`가 아닌 곳에 풀었다면 경로의 앞부분을 바꿉니다. 시작 상태의 구성은 `course/labs/checkpoints/week-03/README.md`에 정리되어 있습니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-3-1
cp -R ~/cca-f/course/week-02/solutions/lab-1/. ~/cca-lab/lab-3-1/
cp -R ~/cca-f/course/week-03/materials/mcp ~/cca-lab/lab-3-1/mcp
cp -R ~/cca-lab/lab-3-1 ~/cca-lab/lab-3-1-start
cd ~/cca-lab/lab-3-1
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-3-1"
Copy-Item -Recurse -Force "$HOME\cca-f\course\week-02\solutions\lab-1\*" "$HOME\cca-lab\lab-3-1"
Copy-Item -Recurse "$HOME\cca-f\course\week-03\materials\mcp" "$HOME\cca-lab\lab-3-1\mcp"
Copy-Item -Recurse "$HOME\cca-lab\lab-3-1" "$HOME\cca-lab\lab-3-1-start"
Set-Location "$HOME\cca-lab\lab-3-1"
```

복사가 끝나면 `python3 -m unittest discover -s tests`로 테스트를 실행해서 마지막 줄이 `FAILED (failures=1)`인지 확인합니다. 이 저장소에는 결함을 일부러 넣었으므로 테스트가 1개 실패하는 것이 정상입니다. Windows에서 `python3`를 찾을 수 없다는 오류가 나오면 이 실습의 모든 명령에서 `python3` 대신 `py -3`을 입력합니다.

Windows 수강생은 수업 전에 강사에게 알립니다. 팀 공용 `.mcp.json`에는 서버를 `python3`로 실행하도록 적혀 있으므로 Windows에서 `python3`가 없으면 3단계에서 서버가 연결되지 않습니다. 이때는 '문제 해결' 표의 Windows 행을 따릅니다. 이 방법은 아직 Windows에서 실행해서 확인하지 않았으므로 강사가 수업 중에 함께 확인합니다.

### Claude Code 시작과 권한 모드 확인

이 실습에서는 Claude가 하려는 행동을 승인 질문으로 하나씩 보면서 진행합니다. 작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령은 파일 편집과 대부분의 셸 명령, MCP 도구 호출을 실행하기 전에 먼저 묻는 manual 모드로 시작합니다. 이 실습에서는 Claude Code를 여러 번 끝내고 다시 시작하며 그때마다 이 명령을 씁니다.

```
claude --permission-mode default
```

1. 이 폴더에서 처음 시작하면 `Accessing workspace:`와 `Quick safety check`로 시작하는 폴더 신뢰 확인 화면이 나옵니다. 처음 선택된 항목은 Claude Code를 끝내는 항목(`No, exit`)입니다. 아래 방향키(`↓`)로 이 폴더를 신뢰하는 항목(`Yes, I trust this folder`)을 고른 뒤 Enter를 누릅니다.
2. 화면 맨 아래의 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다. Claude Code 2.1.318에서는 `Shift+Tab`을 누를 때마다 manual, accept edits, plan mode, auto mode 순으로 모드가 바뀌었습니다.

### 승인 질문에 답하는 방법

이 실습에서는 세 종류의 질문이 나옵니다. 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

| 질문 | 화면에서 보이는 문구 | 답하는 방법 |
|---|---|---|
| 파일 작성 | `Create file`, `.mcp.json`, `Do you want to create .mcp.json?` | 안내서에서 만들라고 한 파일이면 `1. Yes`를 고릅니다. |
| 프로젝트 MCP 서버 사용 | `New MCP server found in this project: daon-support` | 3단계에서 자세히 안내합니다. 처음 선택된 항목이 서버를 쓰지 않는 항목이므로 주의합니다. |
| MCP 도구 호출 | `Tool use`, `daon-support — Get Order Tool: (MCP)`, 넘길 값(`key: "..."`), `About the ...` 아래의 도구 설명, `Do you want to proceed?` | 넘길 값과 도구 설명을 읽고 `1. Yes`를 고릅니다. |

- 무엇을 하는지 알 수 없거나 실습 폴더 밖을 다루는 명령이면 `No`를 고릅니다.
- 이 실습에서는 모드를 바꾸는 항목(`switch to auto mode`, `switch to accept edits`가 들어간 항목)과 다시 묻지 않게 하는 항목(`don't ask again`)을 고르지 않습니다. 셸 명령의 승인 질문 위에 auto mode를 권하는 `Tip:` 줄이 보여도 따르지 않습니다.
- 답이 끝난 뒤 입력창에 회색 문장(예: "daon-support 서버가 제공하는 도구 목록을 보여 줘")이 미리 채워져 보이면 그 문장은 Claude Code가 제안한 것이며 안내서의 지시가 아닙니다. 여러 줄 프롬프트는 코드 블록 전체를 복사해서 한 번에 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)
> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 아래 명령을 실행하면 보관해 둔 처음 상태로 작업 폴더가 돌아갑니다. 프로젝트 서버의 승인 기록도 작업 폴더 안(`.claude/settings.local.json`)에 저장되므로 함께 지워집니다. 5단계에서 사용자 범위에 등록한 서버는 작업 폴더 밖에 저장되므로 이 명령으로 지워지지 않으며 5단계의 해제 명령으로 지웁니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-3-1 && cp -R lab-3-1-start lab-3-1 && cd lab-3-1
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-3-1; Copy-Item -Recurse lab-3-1-start lab-3-1; Set-Location lab-3-1
```

### 판단 기록지

아래 두 표를 종이나 메모장에 옮겨 둡니다. 첫째 표는 1단계에서 채우고 6단계에서 실제 결과를 보고 고칩니다. 둘째 표는 3~6단계에서 채웁니다.

범위 판단표:

| 서버 | 쓰는 사람 | 고른 범위(로컬, 프로젝트, 사용자) | 근거 |
|---|---|---|---|
| `daon-support`(팀 공용 고객지원 서버) | 고객지원팀 전원 | | |
| `daon-sandbox`(내가 모든 프로젝트에서 시험해 보는 개인 서버) | 나 | | |

범위별 등록 결과 확인표:

| 확인 항목 | 프로젝트 범위(`daon-support`) | 사용자 범위(`daon-sandbox`) |
|---|---|---|
| 설정이 저장된 파일 | | |
| 저장소와 함께 팀원에게 전달되는가 | | |
| 다른 폴더에서도 불러와지는가 | | |
| 토큰이 파일에 글자 그대로 남는가 | | |
| 처음 쓸 때 승인 화면이 나오는가 | | |
| 해제하는 방법 | | |

## 단계

### 1단계. 서버를 혼자 실행해 보고 등록 범위 정하기 (3분)

받은 서버가 이 폴더에서 동작하는지 Claude Code를 시작하기 전에 터미널에서 직접 확인합니다. 아래 명령은 수동 점검용으로 서버를 한 번 실행하고 결과를 출력한 뒤 종료합니다. 서버의 코드를 읽을 필요는 없습니다.

```
python3 mcp/daon_support_server.py --selftest
```

**예상 결과**: `daon-support 서버 점검`으로 시작해서 `점검을 마쳤습니다.`로 끝나는 여덟 줄 남짓이 나옵니다. `도구 4개: get_order, find_orders, get_ticket, refund_order` 줄이 있어야 합니다. 아직 접속 토큰을 설정하지 않았으므로 `접속 토큰(DAON_SUPPORT_TOKEN): 없음 또는 형식이 다름`과 `get_ticket(T-012) 호출: isError=True, 결과: 인증에 실패했습니다.`가 나오는 것이 정상입니다. `isError`는 MCP에서 도구 실행이 실패했다는 표준 표시입니다.

**확인 방법**: `src/ 패키지를 찾지 못했습니다`가 나오면 서버 파일이 `mcp` 폴더 밖에 있습니다. '실습 폴더 만들기'의 넷째 명령을 다시 확인합니다. `Python 버전` 줄의 숫자가 3.9보다 낮으면 강사에게 알립니다.

**판단 질문**: MCP 서버를 등록하는 범위는 세 가지입니다. 기본값인 로컬 범위는 이 프로젝트에서 나에게만 적용됩니다. 프로젝트 범위는 저장소 맨 위의 `.mcp.json`에 저장되며 저장소를 받은 팀원 모두에게 적용됩니다. 사용자 범위는 내 모든 프로젝트에 적용됩니다. 로컬과 사용자 범위는 둘 다 홈 폴더의 `~/.claude.json`에 저장됩니다. 범위 판단표의 두 서버에 각각 범위를 고르고 근거를 적습니다. 같은 이름의 서버가 여러 범위에 있으면 로컬, 프로젝트, 사용자 순으로 우선하며 가장 우선순위가 높은 범위의 설정을 통째로 사용합니다. 이 내용도 기록지 옆에 적어 둡니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 2단계. 프로젝트 범위의 `.mcp.json` 만들기 (5분)

'시작하기 전에'의 방법으로 Claude Code를 시작합니다. 이 단계에서는 일부러 접속 토큰을 설정하지 않은 채로 시작합니다. 아래 프롬프트를 입력합니다.

```
이 저장소의 맨 위에 프로젝트 범위의 MCP 설정 파일 .mcp.json을 만들어 줘. 조건은 다음과 같아.
1. 서버 이름은 daon-support이고, stdio 방식으로 실행한다. 실행 명령은 python3, 인자는 mcp/daon_support_server.py 하나다.
2. 서버에 넘길 환경 변수는 두 개다. DAON_SUPPORT_TOKEN의 값에는 실제 토큰을 적지 말고 ${DAON_SUPPORT_TOKEN}이라고 적어서 팀원 각자의 환경 변수에서 읽게 한다. DAON_DATA_DIR의 값은 ${DAON_DATA_DIR:-data}로 적어서 변수가 없으면 data를 쓰게 한다.
3. 다른 서버나 설정은 넣지 않는다. 파일을 만든 뒤 내용을 그대로 보여 줘.
```

stdio 방식에서는 Claude Code가 서버를 내 컴퓨터에서 하위 프로그램으로 실행하고 표준 입력과 출력으로 통신합니다. `Do you want to create .mcp.json?` 승인 질문이 나오면 아래에 보이는 내용을 읽고 `1. Yes`를 고릅니다. Windows에서 `py -3`을 쓰는 수강생은 이 단계의 결과를 그대로 두고 3단계에서 서버가 연결되지 않으면 '문제 해결' 표의 Windows 행을 따릅니다.

**예상 결과**: 저장소 맨 위에 `.mcp.json`이 생기고 그 안에 `mcpServers` 아래 `daon-support` 하나가 있습니다. `command`는 `python3`, `args`는 `["mcp/daon_support_server.py"]`이고, `env`에 `"DAON_SUPPORT_TOKEN": "${DAON_SUPPORT_TOKEN}"`과 `"DAON_DATA_DIR": "${DAON_DATA_DIR:-data}"`가 있습니다. `"type": "stdio"` 줄은 있어도 되고 없어도 됩니다. 2026-12-03 실행에서는 이 줄이 들어갔습니다. Claude가 "다시 시작하면 승인 요청이 뜬다"처럼 다음 할 일을 함께 알려 줄 수 있습니다.

**확인 방법**: `.mcp.json`을 메모장이나 TextEdit로 열어서 `daon-lab-0001`처럼 `daon-`으로 시작하는 실제 토큰 값이 어디에도 없는지 확인합니다. 서버 이름 `daon-support`도 `daon-`으로 시작하지만 토큰 값이 아닙니다. 팀원은 모두 저장소와 함께 이 파일을 받으므로 여기에 적은 값은 팀 전체와 저장소의 기록에 남습니다. `${DAON_SUPPORT_TOKEN}`은 자리 표시입니다. Claude Code는 서버를 실행할 때 이 자리 표시를 내 컴퓨터에서 이름이 같은 환경 변수의 값으로 바꿉니다.

**판단 질문**: 같은 `env` 안에서도 `DAON_SUPPORT_TOKEN`에는 기본값이 없고 `DAON_DATA_DIR`에는 기본값(`:-data`)이 있습니다. 왜 이렇게 나눴는지 기록지에 적습니다. 토큰에 기본값을 두면 무엇이 저장소에 남는지 생각해 봅니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 3단계. 승인 화면을 거쳐 토큰 없이 연결해 보기 (7분)

`.mcp.json`은 Claude Code를 시작할 때 읽으므로 `/exit`로 끝내고 `claude --permission-mode default`로 다시 시작합니다. 시작하자마자 아래와 같은 화면이 나옵니다.

```
New MCP server found in this project: daon-support

MCP servers may execute code or access system resources. All tool calls require approval. Learn more in the MCP documentation.

  Use this MCP server
  Use this and all future MCP servers in this project
❯ Continue without using this MCP server
```

이 승인 화면은 저장소에 들어 있는 `.mcp.json`의 서버를 이 컴퓨터에서 실행해도 되는지 묻습니다. 처음에는 서버를 쓰지 않고 계속하는 항목이 선택되어 있습니다. 위 방향키(`↑`)를 두 번 눌러 이 서버만 쓰는 항목(`Use this MCP server`)으로 옮긴 뒤 Enter를 누릅니다. 둘째 항목을 고르면 앞으로 이 저장소에 추가되는 서버까지 모두 승인하게 되므로 고르지 않습니다.

이어서 `/mcp`를 입력합니다. `/mcp` 화면에서는 연결된 MCP 서버의 상태와 도구 수를 보고 서버를 다시 연결하거나 끌 수 있습니다.

```
/mcp
```

**예상 결과**: 화면 위쪽에 `MCP config diagnostics ⚠`와 `[Warning] [daon-support] mcpServers.daon-support: Missing environment variables: DAON_SUPPORT_TOKEN`이 나옵니다. 그 아래 `Project MCPs` 항목에 `✔ daon-support  4 tools`가 보입니다. 계정에 연결된 claude.ai 커넥터는 `claude.ai` 항목에, 브라우저 확장 같은 기본 제공 서버는 `Built-in MCPs` 항목에 함께 보일 수 있습니다. 이 커넥터와 서버는 실습과 관계가 없습니다.

**확인 방법**:
- `daon-support`에서 Enter를 누르면 `Status: ✔ connected`, `Command: python3 mcp/daon_support_server.py`, `Config location:`(작업 폴더의 `.mcp.json`)이 보입니다. `1. View tools`를 고르고 `get_order`에서 Enter를 누르면 `Full name: mcp__daon-support__get_order`와 설명 `주문 정보를 찾아서 돌려줍니다.`, 입력 `key (required): string`이 보입니다. 이 설명은 실습 3-2에서 고칩니다. `Esc`를 여러 번 눌러 대화 화면으로 돌아옵니다.
- 토큰 변수가 없는데도 서버는 `connected`입니다. `${...}`에 값이 없으면 경고만 나오고 글자 그대로 서버에 넘어가기 때문입니다. 2단계에서 Claude가 "변수가 없으면 오류가 난다"고 설명했더라도 Claude Code 2.1.318의 실제 동작은 이렇습니다. 연결되었다고 해서 도구가 제대로 동작한다는 뜻은 아닙니다.
- 승인 화면에서 고른 내용은 작업 폴더의 `.claude/settings.local.json`에 `"enabledMcpjsonServers": ["daon-support"]`로 저장됩니다. 메모장으로 열어 확인합니다. 이 파일은 개인 설정이므로 팀 저장소에 올리지 않습니다. 실습 저장소는 git 저장소가 아니고 `.gitignore`(버전 관리에서 제외할 파일의 목록)에도 이 파일이 없으므로 실제 팀 저장소에서는 `.gitignore`에 `.claude/settings.local.json`이 들어 있는지 확인합니다.

이어서 아래 프롬프트를 입력합니다.

```
저장소의 파일은 읽지 말고, daon-support MCP 서버의 도구만 사용해서 주문 DA-20261105-0007의 상태와 품목을 알려 줘. 도구가 오류를 돌려주면 받은 오류 문장을 그대로 보여 주고 다른 방법은 시도하지 마.
```

`Tool use`와 `daon-support — Get Order Tool: (MCP)`, `key: "DA-20261105-0007"`, 도구 설명, `Do you want to proceed?`가 있는 승인 질문이 나옵니다. `1. Yes`를 고릅니다.

**예상 결과**: 대화 화면에서 도구 호출 내역은 `Called daon-support` 한 줄로 접혀 있습니다. Claude는 도구가 `인증에 실패했습니다.`라는 오류를 반환해 주문을 확인하지 못했다고 답합니다. 주문의 상태나 품목을 말하면 안 됩니다.

**확인 방법**: 접힌 줄의 자세한 내용은 `Ctrl+O`로 펼쳐 볼 수 있습니다. 오류가 서버 때문이 아니라 내 컴퓨터에 토큰 변수가 없어서 났다는 점을 `/mcp`의 경고와 연결해서 기록지에 적습니다.

**판단 질문**: 팀원이 이 저장소를 처음 받았을 때 겪을 일을 순서대로 적습니다. 승인 화면, `/mcp`의 경고, 도구 호출의 오류 가운데 어느 것이 토큰을 설정하라는 신호인지 표시합니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 4단계. 환경 변수로 토큰을 넣고 다시 연결하기 (5분)

`/exit`로 Claude Code를 끝냅니다. 같은 터미널 창에서 아래 명령으로 실습용 토큰을 환경 변수에 넣은 뒤 Claude Code를 다시 시작합니다. 첫 줄은 이 터미널 창에서만 유효한 환경 변수를 만들고 둘째 줄은 그 변수를 물려받은 Claude Code를 시작합니다. `daon-lab-0001`은 실습용 가짜 값입니다.

macOS:

```
export DAON_SUPPORT_TOKEN=daon-lab-0001
claude --permission-mode default
```

Windows(PowerShell):

```
$env:DAON_SUPPORT_TOKEN = "daon-lab-0001"
claude --permission-mode default
```

이번에는 승인 화면이 다시 나오지 않습니다. 3단계에서 고른 내용이 저장되어 있기 때문입니다. `/mcp`를 입력해서 화면을 확인한 뒤 `Esc`로 닫고 아래 프롬프트를 입력합니다.

```
저장소의 파일은 읽지 말고, daon-support MCP 서버의 도구만 사용해서 문의 T-012의 제목과 고객 번호, 그리고 그 문의에 적힌 주문의 상태와 품목을 표 하나로 정리해 줘. 도구가 오류를 돌려주면 받은 오류 문장을 그대로 보여 줘.
```

도구 호출의 승인 질문이 두 번 나옵니다. 첫째는 `Get Ticket Tool`(`ticket_id: "T-012"`), 둘째는 `Get Order Tool`(`key: "DA-20261112-0006"`)입니다. 각각 넘길 값을 확인하고 `1. Yes`를 고릅니다.

**예상 결과**: `/mcp` 화면에서 `MCP config diagnostics`의 경고가 사라지고 `✔ daon-support  4 tools`만 보입니다. 표에는 제목 `밥솥 환불 건과 마우스 미수령`, 고객 번호 `C1004`, 주문 번호 `DA-20261112-0006`, 상태 배송 완료, 품목 노트북 거치대 1개와 무선 마우스 1개가 들어 있습니다. Claude가 문의 본문의 전기밥솥은 이 주문에 없다고 덧붙일 수 있습니다.

**확인 방법**: 터미널을 하나 더 열어 작업 폴더에서 `python3 scripts/process_ticket.py T-012`를 실행하고 표의 값과 대조합니다. 이 스크립트는 MCP 서버가 쓰는 것과 같은 `src/api/` 함수로 문의와 주문을 보여 줍니다. 새 터미널 창에는 토큰 변수가 없지만 이 스크립트는 토큰을 쓰지 않으므로 그대로 실행됩니다. 스크립트의 출력에는 고객 번호가 없고 `고객: 이서아 (010-****-1004)`처럼 이름과 가린 연락처만 나오므로 제목, 주문 번호, 상태, 품목을 대조합니다.

**판단 질문**: 토큰을 `.mcp.json`에 직접 적지 않고 각자의 환경 변수에 두면 팀에 어떤 점이 좋은지 한 문장으로 적고 그렇게 할 때 팀원마다 해야 하는 일도 한 문장으로 적습니다. 터미널 창을 새로 열 때마다 변수를 다시 넣어야 한다는 점도 함께 적습니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 5단계. 개인 서버를 사용자 범위에 등록하고 되돌리기 (7분)

이 단계에서는 홈 폴더의 설정 파일 `~/.claude.json`을 바꿉니다. 이 파일의 `mcpServers` 항목에 `daon-sandbox` 서버 하나를 추가한 뒤 마지막 명령으로 지워 원래대로 되돌립니다. 회사 컴퓨터에서 홈 폴더의 설정을 바꾸면 안 되는 경우에는 이 단계의 명령을 실행하지 말고 아래의 예상 결과를 읽고 확인표를 채웁니다.

`/exit`로 Claude Code를 끝냅니다. 4단계에서 토큰 변수를 설정한 터미널 창을 그대로 사용해 작업 폴더에서 아래 명령을 입력합니다. 이 명령은 같은 서버 파일을 `daon-sandbox`라는 이름으로 사용자 범위에 등록합니다. `--env`는 서버에 넘길 환경 변수를, `--` 뒤에 오는 내용은 서버를 실행하는 명령을 뜻합니다. 사용자 범위의 서버는 다른 폴더에서도 실행되므로 서버 파일의 위치를 지금 폴더(`$PWD`)부터 시작하는 전체 경로로 적습니다.

macOS:

```
claude mcp add --scope user --env 'DAON_SUPPORT_TOKEN=${DAON_SUPPORT_TOKEN}' --transport stdio daon-sandbox -- python3 "$PWD/mcp/daon_support_server.py"
```

Windows(PowerShell):

```
claude mcp add --scope user --env 'DAON_SUPPORT_TOKEN=${DAON_SUPPORT_TOKEN}' --transport stdio daon-sandbox -- py -3 "$PWD\mcp\daon_support_server.py"
```

`${DAON_SUPPORT_TOKEN}`을 작은따옴표로 감싸면 셸이 변수 이름을 미리 값으로 바꾸지 않고 글자 그대로 Claude Code에 넘깁니다. 이어서 아래 명령을 하나씩 입력합니다. 첫째를 입력하면 한 서버의 등록 정보가, 둘째를 입력하면 지금 폴더에서 불러올 서버 목록과 연결 상태가 나옵니다. 셋째와 넷째 명령으로는 작업 폴더의 상위 폴더(`~/cca-lab`)로 옮겨서 목록을 다시 보고 작업 폴더로 돌아옵니다.

```
claude mcp get daon-sandbox
claude mcp list
cd ..
claude mcp list
cd lab-3-1
```

**예상 결과**: 등록 명령은 `Added stdio MCP server daon-sandbox with command: python3 .../mcp/daon_support_server.py to user config`와 `File modified: ...`(홈 폴더의 `.claude.json`)를 출력합니다. `claude mcp get daon-sandbox`를 실행하면 `Scope: User config (available in all your projects)`, `Status: ✔ Connected`, `Environment:` 아래 `DAON_SUPPORT_TOKEN=${DAON_SUPPORT_TOKEN}`이 나옵니다. 작업 폴더의 `claude mcp list`에는 `daon-sandbox`와 `daon-support`가 함께 나오고, 상위 폴더의 목록에는 `daon-sandbox`만 나옵니다. `claude mcp list`는 서버마다 연결을 확인하므로 결과가 나오기까지 10~20초가 걸릴 수 있고, 계정에 연결된 claude.ai 커넥터(`claude.ai ...`로 시작하는 줄)와 설치한 플러그인의 서버도 함께 나올 수 있습니다. 이런 줄은 이 실습과 관계가 없습니다.

**확인 방법**: 확인이 끝나면 아래 명령으로 등록을 해제합니다. 이 명령은 `~/.claude.json`에서 `daon-sandbox` 항목을 지웁니다. `--scope user`는 사용자 범위에서 지우라는 뜻입니다.

```
claude mcp remove daon-sandbox --scope user
claude mcp list
```

`Removed MCP server daon-sandbox from user config`가 나오고 이어지는 목록에 `daon-sandbox`가 없으면 원래대로 돌아왔습니다. 기록지의 '사용자 범위 등록과 해제 기록'에 등록과 해제 내역을 적습니다(실행한 명령, 출력의 `File modified:` 경로, 해제 확인).

**판단 질문**: `claude mcp add`에서 `--scope user`를 빼면 어느 범위에 등록되고 그 설정이 어느 파일에 저장되는지, 1단계의 설명을 근거로 적습니다. 개인 서버는 사용자 범위와 로컬 범위 가운데 어디에 두는 편이 나은지 판단해서 범위 판단표의 근거를 고칩니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

### 6단계. 범위별 등록 결과 확인표 완성하기 (3분)

작업 폴더에서 아래 명령을 입력합니다. 이 명령을 실행하면 프로젝트 범위 서버의 등록 정보가 나옵니다.

```
claude mcp get daon-support
```

**예상 결과**: `Scope: Project config (shared via .mcp.json)`, `Command: python3`, `Args: mcp/daon_support_server.py`, `Environment:` 아래 `DAON_SUPPORT_TOKEN=${DAON_SUPPORT_TOKEN}`과 `DAON_DATA_DIR=${DAON_DATA_DIR}`가 나옵니다. 이 화면에는 기본값 부분(`:-data`)이 빠져 있지만 `.mcp.json`에는 `${DAON_DATA_DIR:-data}`가 그대로 남아 있습니다. 마지막 줄에 해제 명령 `claude mcp remove daon-support -s project`가 안내됩니다. 이 명령은 실행하지 않습니다. `Status` 줄은 승인 상태에 따라 `✔ Connected`나 ``⏸ Pending approval (run `claude` to approve)``로 나옵니다. 2026-12-03 독립 리허설에서 실제 홈 폴더로 실행했을 때는 `✔ Connected`가, 임시 폴더를 홈 폴더로 지정한 조건에서는 `Pending approval`이 나왔습니다. 이 줄은 확인표에 쓰지 않습니다.

**확인 방법**: 화면에 토큰 값(`daon-lab-0001`)이 아니라 `${DAON_SUPPORT_TOKEN}`이라는 이름만 보이는지 확인합니다. 등록 정보를 화면 공유로 보여 주어도 토큰이 드러나지 않습니다.

**판단 질문**: 범위별 등록 결과 확인표의 여섯 줄을 채웁니다. 그리고 1단계의 범위 판단표를 실제 결과에 맞게 고칩니다. 마지막으로 Windows를 쓰는 팀원이 `python3` 대신 `py -3`으로 서버를 실행해야 한다면, 팀 공용 `.mcp.json`을 바꾸지 않고 그 팀원만 다르게 실행하는 방법을 범위의 우선순위(로컬이 프로젝트보다 우선)를 근거로 한 문장으로 적습니다.

> 출처: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md) (확인: 2026-12-03)

## 결과 확인

- [ ] `python3 mcp/daon_support_server.py --selftest`가 도구 4개를 보여 주었습니다.
- [ ] 저장소 맨 위의 `.mcp.json`에 `daon-support` 서버 하나가 있고, 토큰은 `${DAON_SUPPORT_TOKEN}`으로만 적혀 있으며, `DAON_DATA_DIR`에는 기본값이 있습니다.
- [ ] 프로젝트 서버 승인 화면에서 `Use this MCP server`를 골랐고 그 기록이 `.claude/settings.local.json`에 있습니다.
- [ ] 토큰 없이 시작했을 때 `/mcp`에 경고가 표시되고 도구를 호출하면 `인증에 실패했습니다.`가 표시되는 것을 확인했습니다.
- [ ] 토큰을 넣고 다시 시작한 뒤 경고가 사라졌고 T-012의 문의와 주문이 표로 나왔습니다.
- [ ] `daon-sandbox`를 사용자 범위에 등록해서 다른 폴더에서도 목록에 나오는 것을 확인한 뒤, 해제해서 목록에서 사라진 것을 확인했습니다(실행하지 않은 경우 기록지에 그 사실을 적었습니다).
- [ ] 실습을 끝내기 전에 `claude mcp list`를 다시 실행해서 `daon-sandbox`가 목록에 없는 것을 확인했습니다. 남아 있으면 실습 3-2의 모든 세션에 같은 이름의 도구가 함께 나타납니다.
- [ ] 범위 판단표와 범위별 등록 결과 확인표를 모두 채웠습니다.

완성본 `.mcp.json`과 두 표의 모범 답안은 실습이 끝난 뒤 강사가 나누어 줍니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 폴더 신뢰 확인 화면에서 Enter를 눌렀더니 Claude Code가 종료됐습니다. | 처음 선택된 항목이 종료(`No, exit`)이기 때문입니다. `claude --permission-mode default`로 다시 시작하고 `↓`로 신뢰 항목을 고릅니다. |
| 승인 화면에서 Enter를 바로 눌러 `Continue without using this MCP server`를 골랐습니다. | 서버를 사용하지 않는다는 선택이 저장된 상태입니다. `/exit` 후 '처음 상태로 되돌리기'를 하고 2단계부터 다시 진행합니다. 처음 상태에는 `.mcp.json`이 없으므로 2단계의 프롬프트를 다시 입력합니다. |
| `/mcp`에 `daon-support`가 없거나 `✘ failed`로 나옵니다. | 승인 화면에서 `Continue without using this MCP server`를 골랐다면 `daon-support`가 목록에 아예 나오지 않고 `.claude/settings.local.json`에 `"disabledMcpjsonServers": ["daon-support"]`가 기록됩니다. 이 경우에는 위 행의 해결 방법을 따릅니다. 그렇지 않으면 Claude Code를 종료하고 작업 폴더에서 `python3 mcp/daon_support_server.py --selftest`를 실행합니다. 점검에 실패하면 서버 파일의 위치나 Python에 문제가 있습니다. 점검이 성공하면 `.mcp.json`의 `args`가 `mcp/daon_support_server.py`인지, Claude Code를 작업 폴더에서 시작했는지 확인합니다. |
| Windows에서 `daon-support`가 연결되지 않습니다. | `python3` 명령이 없거나 다른 프로그램을 가리킬 수 있습니다. 팀 공용 `.mcp.json`은 그대로 두고, 작업 폴더에서 `claude mcp add --env 'DAON_SUPPORT_TOKEN=${DAON_SUPPORT_TOKEN}' --env 'DAON_DATA_DIR=data' --transport stdio daon-support -- py -3 mcp/daon_support_server.py`로 같은 이름의 서버를 로컬 범위에 등록합니다. 로컬 범위가 프로젝트 범위보다 우선하므로 이 컴퓨터에서만 `py -3`으로 실행됩니다. 등록 정보는 홈 폴더의 `~/.claude.json`에 이 프로젝트의 항목으로 저장되므로 실습이 끝나면 `claude mcp remove daon-support --scope local`로 지웁니다. 이 방법을 Windows에서 실행해 확인하지는 않았습니다. |
| 토큰을 넣었는데도 `인증에 실패했습니다.`가 나옵니다. | 변수를 넣은 터미널 창과 Claude Code를 시작한 창이 다르거나, 변수를 넣기 전에 시작한 것입니다. 같은 창에서 4단계의 두 줄을 차례로 다시 입력합니다. 값이 `daon-`으로 시작하는지도 확인합니다. |
| `/mcp`에 claude.ai 커넥터가 많이 보입니다. | 계정에 연결된 claude.ai 커넥터입니다. 이 실습에서는 `Project MCPs` 항목의 `daon-support`에만 주목합니다. |
| 도구 호출 승인 질문의 설명 줄이 잘려 보입니다. | 설명이 길면 일부만 보이고 `(ctrl+o to expand description)`이 함께 나옵니다. `Ctrl+O`로 펼쳐 읽습니다. |
| `claude mcp add`가 `already exists`로 실패합니다. | 같은 범위에 같은 이름이 이미 있습니다. `claude mcp remove daon-sandbox --scope user`로 지운 뒤 다시 등록합니다. |
| 조직의 관리자 설정 때문에 서버가 막힙니다. | `claude mcp list`나 `claude mcp get`에 `Blocked by enterprise managed policy`가 보이거나 관리자가 허용하지 않은 서버가 목록에 아예 나오지 않을 수 있습니다. 강사에게 알리고 '한도에 걸렸을 때'의 대체 과제를 합니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05에 진행한 재리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고의 일부가 영어로 나왔습니다. 응답의 언어만 달라진 것이므로 단계를 다시 실행하지 않습니다. 답이 끝나면 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code나 MCP 서버를 실행할 수 없으면 강사에게 알립니다. 강사가 그 시점에 완성본 `.mcp.json`(`course/week-03/solutions/lab-1/.mcp.json`)을 나누어 주면, 그 파일과 이 안내서의 예상 결과를 읽고 아래 질문에 답합니다. 모범 답안(`course/week-03/solutions/lab-1-answers.md`)은 답을 적은 뒤에 받습니다. 1단계의 `--selftest`는 Claude Code 없이 실행되므로 Python을 쓸 수 있으면 먼저 실행해 봅니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. 완성본 `.mcp.json`의 `env`에 있는 두 변수 가운데 하나는 기본값이 있고 하나는 없습니다. 이유를 각각 적습니다.
2. 팀원이 `DAON_SUPPORT_TOKEN`을 설정하지 않고 Claude Code를 시작하면 `/mcp`와 도구 호출에서 각각 무엇을 보게 됩니까?
3. 팀원이 `DAON_SUPPORT_TOKEN`을 빈 문자열로 설정했다면 `${DAON_SUPPORT_TOKEN:-daon-guest}`처럼 기본값을 둔 경우에 어떤 값이 쓰입니까?
4. 프로젝트 서버 승인 화면에서 처음 선택된 항목은 무엇이며 이 기본값은 왜 안전합니까?
5. `claude mcp add --scope user ...`로 등록한 서버는 어느 파일에 저장됩니까? 저장소를 받은 팀원에게도 전달됩니까?
6. `--scope`를 빼고 `claude mcp add`를 실행하면 어느 범위에 등록됩니까? 그 범위의 설정은 어느 파일에 저장됩니까?
7. 같은 이름 `daon-support`가 로컬 범위와 프로젝트 범위에 모두 있으면 어느 쪽이 쓰이며 두 설정의 `env`는 합쳐집니까?
8. 범위별 등록 결과 확인표를 완성합니다.

## 심화 과제

공식 MCP Python SDK로 같은 서버를 다시 만들어 봅시다. 개발 직군에게 맞춘 과제이며 Python 3.10 이상과 패키지 관리 도구 uv가 필요합니다. 설치 방법은 `course/prework.md` 9절의 심화 과제 소절에 있습니다. 공식 문서의 'Build an MCP server'(2026-07-28판)를 따라 새 폴더에 SDK를 설치하고 `get_ticket` 도구 하나만 같은 이름과 입력으로 구현합니다. 이 서버를 `claude mcp add --scope local daon-sdk -- uv run ...`처럼 로컬 범위에 등록하고, `/mcp`의 서버 상세 화면에서 `Protocol` 줄을 이 실습의 표준 라이브러리 서버와 비교합니다. 이어서 SDK가 도구 실패를 알릴 때 쓰는 `ToolError`(현행 문서 기준)로 오류를 일으킵니다. 이때 Claude Code의 화면과 Claude의 답이 `isError: true`를 받았을 때와 같은지 확인하고 두 구현의 차이를 한 단락으로 정리합니다. 이 과제는 제작 과정에서 실행해 확인하지 않았습니다.

> 출처: [Build an MCP server (2026-07-28)](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server.md) (확인: 2026-12-02)
