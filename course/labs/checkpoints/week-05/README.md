# 5회차 시작 상태

이 문서는 5회차 실습(5-1, 5-2)을 시작할 때 필요한 상태를 만드는 방법을 설명합니다. 5회차는 앞 회차의 결과물을 쓰지 않고 실습 저장소 원본에 이 회차의 강사 자료만 더한 상태에서 시작합니다. 앞 회차를 끝내지 못했거나 작업 폴더를 잃어버린 수강생도 아래 방법으로 같은 상태를 만들 수 있으므로, 이 폴더에는 파일을 복제해 두지 않고 복사할 원본만 안내합니다.

## 시작 상태의 구성

| 순서 | 복사할 것 | 원본 위치 | 비고 |
|---|---|---|---|
| 1 | 실습 저장소 원본 | `course/labs/starter/` | 5회차에는 `data/tickets/tickets.json`의 문의 20건과 `data/documents/`의 문서 12건을 씁니다. 저장소의 코드는 고치지 않습니다. 저장소에는 CLAUDE.md가 없습니다. |
| 2 | 5회차 강사 자료 | `course/week-05/materials/` | 저장소 맨 위의 `materials/`로 복사합니다. 분류 기준과 예시, 채점 도구 두 개, 미리 만든 추출 결과 9건(`materials/premade/`)이 들어 있습니다. |

2회차부터 4회차까지의 결과물(CLAUDE.md와 `.claude/`의 규칙, 명령, skill, MCP 서버와 `.mcp.json`, subagent 정의 파일, hooks 설정)은 넣지 않습니다. 이유는 다음과 같습니다.

- 5회차의 두 실습에서는 이 결과물을 쓰지 않습니다.
- 2회차의 CLAUDE.md에는 날짜를 `YYYY-MM-DD`로 쓰라는 팀 규칙이 있습니다. 이 파일은 환불 정책과 개인정보 지침도 함께 불러옵니다. 이 파일이 있으면 실습 5-1의 '기준이 없는 지시'와 실습 5-2의 '필드 설명이 없는 스키마'라는 비교 조건이 흐려집니다. 공식 문서에 따르면 `claude -p`도 `--bare` 없이 실행하면 작업 폴더의 CLAUDE.md를 불러오므로, 실습 5-2의 추출에도 같은 영향이 있습니다.
- MCP 도구나 subagent가 있으면 Claude가 그것으로 문의를 조회해서 단계 간 비교가 흐려질 수 있습니다.

앞 회차의 작업 폴더를 이어서 쓰지 않고 새로 만드는 이유도 같습니다. 정답표 두 개는 시작 상태에 넣지 않습니다. 강사가 실습 도중에 나누어 주며 수강생은 작업 폴더 밖의 `cca-lab/keys/`에 저장합니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

## 만드는 방법

과정 자료 묶음을 홈 폴더의 `cca-f`에 풀었다고 가정합니다. 아래 명령을 실행하면 1과 2를 차례로 복사해 `lab-5-base` 폴더를 만들고 정답표를 넣을 `keys` 폴더도 만듭니다. 각 실습 안내서에는 같은 명령에 작업 폴더 이름을 지정하고 처음 상태를 보관하는 절차를 추가한 명령이 따로 있으므로, 수강생은 안내서의 명령을 그대로 쓰면 됩니다. 이 문서의 명령은 강사가 시작 상태를 확인할 때 씁니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab ~/cca-lab/keys
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-5-base
cp -R ~/cca-f/course/week-05/materials ~/cca-lab/lab-5-base/materials
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab", "$HOME\cca-lab\keys"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-5-base"
Copy-Item -Recurse "$HOME\cca-f\course\week-05\materials" "$HOME\cca-lab\lab-5-base\materials"
```

2026-12-03에 세션 스크래치패드에서 macOS 명령으로 만드는 것과 같은 폴더 구성을 재현해 아래 결과를 확인했습니다. Windows 명령은 앞 회차의 안내서와 같은 형식이지만 Windows에서 직접 실행해서 확인하지는 않았습니다.

## 확인 방법

작업 폴더에서 다음 사항을 확인합니다.

| 확인 항목 | 명령 | 기대 결과 |
|---|---|---|
| 설정 파일 | macOS `ls -a`, Windows `Get-ChildItem -Force` | `materials`, `data`, `docs`, `scripts`, `src`, `tests`, `README.md`가 보이고, `CLAUDE.md`, `.claude`, `.mcp.json`, `mcp`는 없습니다. |
| 강사 자료 | macOS `ls materials materials/premade`, Windows `Get-ChildItem materials, materials\premade` | `triage-criteria.md`, `triage-examples.md`, `score_triage.py`, `score_extraction.py`, `premade`가 있고, `premade`에 JSON 파일 9개가 있습니다. |
| 채점 도구 | `python3 materials/score_triage.py`(Windows `py -3 ...`) | 인자가 없으므로 사용법을 표시한 뒤 종료합니다. |
| 문서 | macOS `ls data/documents`, Windows `Get-ChildItem data\documents` | 문서 파일 12개가 있습니다. |
| 사용자 범위의 MCP 서버 | `claude mcp list` | `daon-sandbox`가 목록에 없습니다. 있으면 `claude mcp remove daon-sandbox --scope user`로 해제합니다. 실습 5-2의 `--tools ""`는 MCP 서버의 도구를 끄지 않습니다. |

## 실습별 시작 상태

| 실습 | 시작 상태 | 안내서의 작업 폴더 |
|---|---|---|
| 5-1 | 위의 시작 상태 | `lab-5-1`, 처음 상태 보관 `lab-5-1-start` |
| 5-2 | 위의 시작 상태. 5-1의 결과는 쓰지 않습니다. | `lab-5-2`, 처음 상태 보관 `lab-5-2-start` |

## 다음 회차로 이어지는 결과물

5회차의 추출 스키마와 검증 스크립트는 6회차의 headless 실행과 배치 처리 설계에 참고 자료로 씁니다. 5회차를 끝내지 못한 수강생에게는 6회차 시작 전에 강사가 6회차의 시작 상태 안내(`course/labs/checkpoints/week-06/`)에 따라 필요한 파일을 나누어 줍니다.
