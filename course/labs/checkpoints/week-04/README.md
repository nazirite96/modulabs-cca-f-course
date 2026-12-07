# 4회차 시작 상태

이 문서는 4회차 실습(4-1, 4-2)을 시작하는 상태를 만드는 방법을 설명합니다. 4회차는 3회차의 결과물에서 시작합니다. 3회차를 끝내지 못했거나 작업 폴더를 잃어버린 수강생도 아래 방법으로 같은 상태를 만들 수 있습니다. 이 폴더에는 3회차 완성본 서버 파일 하나(`mcp/daon_support_server.py`)만 두고 나머지는 복사할 원본을 안내합니다. 3회차의 완성본 폴더(`course/week-03/solutions/`)는 수업 전 묶음에서 빠지므로 쓰지 않습니다.

## 시작 상태의 구성

| 순서 | 복사할 것 | 원본 위치 | 비고 |
|---|---|---|---|
| 1 | 실습 저장소 원본 | `course/labs/starter/` | 일부러 넣은 결함이 그대로 있어야 합니다. 4회차는 코드로 강제되지 않는 환불 한도와 모듈마다 다른 날짜 형식을 씁니다. |
| 2 | 실습 2-1의 완성본 | `course/week-02/solutions/lab-1/` | `CLAUDE.md`와 숨김 폴더 `.claude`(경로별 규칙, 명령, skill)를 저장소 맨 위에 덧씌웁니다. |
| 3 | 3회차의 MCP 서버 폴더 | `course/week-03/materials/mcp/` | 저장소 맨 위의 `mcp/`로 복사합니다. |
| 4 | 3회차 완성본 서버 | `course/labs/checkpoints/week-04/mcp/daon_support_server.py`(이 폴더) | 3번의 시작본 서버 파일을 덮어씁니다. 3회차 완성본(`course/week-03/solutions/lab-2/mcp/daon_support_server.py`)과 내용이 같습니다. 도구 이름은 `get_order_by_id`와 `list_orders_by_customer`이며, 실패하면 구조화된 오류를 돌려주고 300,000원을 넘는 환불은 서버에서 거절합니다. |
| 5 | 3회차의 `.mcp.json` | `course/labs/checkpoints/week-03/lab-3-2/.mcp.json` | 저장소 맨 위에 둡니다. 3회차 실습 3-1에서 만드는 파일과 내용이 같습니다. |
| 6 | 4회차 강사 자료 | `course/week-04/materials/` | 저장소 맨 위의 `materials/`로 복사합니다. |

실습 2-2에서 수정한 코드는 적용하지 않습니다. 3회차를 마친 수강생도 3회차에 사용한 작업 폴더를 그대로 쓰지 않습니다. 3회차 작업 폴더에는 장애 흉내 파일(`mcp/SIMULATE_OUTAGE`)이나 도구 허용 규칙이 남아 있을 수 있기 때문입니다.

## 만드는 방법

과정 자료 묶음을 홈 폴더의 `cca-f`에 풀었다고 가정합니다. 아래 명령으로 1~6을 차례로 복사해 `lab-4-base` 폴더를 만듭니다. 각 실습 안내서에는 같은 명령에 작업 폴더 이름을 지정하고 초기 상태를 보관하는 절차를 더한 명령이 따로 있으므로, 수강생은 안내서의 명령을 그대로 쓰면 됩니다. 이 문서의 명령은 강사가 시작 상태를 확인할 때 씁니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-4-base
cp -R ~/cca-f/course/week-02/solutions/lab-1/. ~/cca-lab/lab-4-base/
cp -R ~/cca-f/course/week-03/materials/mcp ~/cca-lab/lab-4-base/mcp
cp ~/cca-f/course/labs/checkpoints/week-04/mcp/daon_support_server.py ~/cca-lab/lab-4-base/mcp/
cp ~/cca-f/course/labs/checkpoints/week-03/lab-3-2/.mcp.json ~/cca-lab/lab-4-base/
cp -R ~/cca-f/course/week-04/materials ~/cca-lab/lab-4-base/materials
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-4-base"
Copy-Item -Recurse -Force "$HOME\cca-f\course\week-02\solutions\lab-1\*" "$HOME\cca-lab\lab-4-base"
Copy-Item -Recurse "$HOME\cca-f\course\week-03\materials\mcp" "$HOME\cca-lab\lab-4-base\mcp"
Copy-Item -Force "$HOME\cca-f\course\labs\checkpoints\week-04\mcp\daon_support_server.py" "$HOME\cca-lab\lab-4-base\mcp"
Copy-Item "$HOME\cca-f\course\labs\checkpoints\week-03\lab-3-2\.mcp.json" "$HOME\cca-lab\lab-4-base"
Copy-Item -Recurse "$HOME\cca-f\course\week-04\materials" "$HOME\cca-lab\lab-4-base\materials"
```

macOS 명령은 2026-12-03에 같은 순서로 실행해 아래와 같은 결과를 확인했습니다. Windows 명령은 앞 회차의 안내서와 같은 형식이지만 Windows에서 직접 실행해서 확인하지는 않았습니다.

## 확인 방법

작업 폴더에서 다음을 확인합니다. 토큰 변수를 설정하는 명령은 macOS에서 `export DAON_SUPPORT_TOKEN=daon-lab-0001`, Windows에서 `$env:DAON_SUPPORT_TOKEN = "daon-lab-0001"`입니다.

| 확인 항목 | 명령 | 기대 결과 |
|---|---|---|
| 설정 파일 | macOS `ls -a`, Windows `Get-ChildItem -Force` | `CLAUDE.md`, `.claude`, `.mcp.json`, `mcp`, `materials`가 보입니다. `.claude` 안에 `agents`, `hooks`, `settings.json`은 아직 없습니다. |
| 서버 | `python3 mcp/daon_support_server.py --selftest`(Windows `py -3 ...`) | 첫 줄이 `daon-support 서버 점검(완성본)`이고, `도구 4개: get_order_by_id, list_orders_by_customer, get_ticket, refund_order`와 `주문 검색 장애 흉내: 꺼짐`이 나옵니다. 389,000원 환불을 점검한 줄에 `isError=True, permission`이 나옵니다. |
| 사용자 범위의 MCP 서버 | `claude mcp list` | `daon-sandbox`가 목록에 없습니다. 있으면 `claude mcp remove daon-sandbox --scope user`로 해제합니다. |
| 환불 한도 결함 | `python3 scripts/refund_order.py DA-20261105-0007 389000` | `환불을 처리했습니다.`가 나옵니다. 스크립트에 한도 검사가 없다는 뜻이며 실습 4-2에서는 이 결함을 이용합니다. |
| 테스트 | `python3 -m unittest discover -s tests` | 45개를 실행하면 마지막 줄에 `FAILED (failures=1)`이 나옵니다. |

확인이 끝나면 `__pycache__` 폴더가 생겼을 수 있습니다. 실습에는 영향이 없습니다.

## 실습별 시작 상태

| 실습 | 시작 상태 | 안내서의 작업 폴더 |
|---|---|---|
| 4-1 | 위의 시작 상태 | `lab-4-1`, 처음 상태 보관 `lab-4-1-start` |
| 4-2 | 위의 시작 상태에서 시작합니다. 4-1의 subagent는 쓰지 않습니다. | `lab-4-2`, 처음 상태 보관 `lab-4-2-start` |

## 다음 회차로 이어지는 결과물

6회차에서는 4회차의 subagent 정의 파일과 hook 설정을 다시 사용합니다. 4회차의 완성본은 각 실습이 끝난 뒤 강사가 나누어 줍니다. 6회차의 시작 상태를 만드는 방법은 6회차의 시작 상태 안내에서 설명합니다.
