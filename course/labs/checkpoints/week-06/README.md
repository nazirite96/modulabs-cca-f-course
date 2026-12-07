# 6회차 시작 상태

이 문서는 6회차 실습 6-2의 시작 상태를 준비하는 방법을 설명합니다(실습 6-1은 이 폴더를 쓰지 않습니다). 6회차는 4회차의 결과물 가운데 subagent 정의 파일 하나(`ticket-triage.md`)만 다시 씁니다. 4회차를 끝내지 못했거나 작업 폴더를 잃어버린 수강생도 같은 상태를 만들 수 있도록, 이 폴더에 그 파일을 직접 두었습니다. 4회차의 완성본 폴더(`course/week-04/solutions/`)는 수업 전 묶음에서 빠지므로 쓰지 않습니다.

## 이 폴더의 파일

| 경로 | 내용 |
|---|---|
| `.claude/agents/ticket-triage.md` | 4회차 실습 4-1에서 만든 문의 분류 subagent의 정의 파일입니다. 4회차 완성본(`course/week-04/solutions/lab-1/.claude/agents/ticket-triage.md`)과 내용이 같습니다. 도구는 `Read` 하나입니다. |

`.claude`는 이름이 점으로 시작하는 숨김 폴더입니다. 파일 탐색기에서 보이지 않으면 macOS Finder에서 `Command+Shift+.`을 누르거나 Windows 탐색기의 '보기'에서 숨긴 항목을 켭니다.

## 넣지 않은 것과 그 이유

| 4회차의 결과물 | 넣지 않은 이유 |
|---|---|
| `order-investigator.md`, `policy-checker.md` | 6회차의 실습에서 쓰지 않습니다. 두 정의는 3회차의 MCP 서버 도구를 쓰므로, 넣으려면 MCP 서버와 `.mcp.json`도 함께 넣어야 합니다. |
| hooks 설정(`.claude/settings.json`, `.claude/hooks/`) | `claude -p`를 실행하면 작업 폴더의 hooks도 그대로 실행됩니다. 4회차의 환불 한도 hook은 `refunds`라는 낱말이 든 명령을 막을 수 있어 실습 6-1의 리뷰와 테스트 실행에 영향을 줄 수 있습니다. |
| MCP 서버와 `.mcp.json` | 6회차의 실습에서 쓰지 않습니다. `claude -p`는 승인 화면 없이 `.mcp.json`의 서버에 연결합니다. |
| 2회차의 CLAUDE.md와 `.claude/`의 규칙, 명령, skill | 6회차의 실습에서 쓰지 않습니다. 실습 6-1의 자기 리뷰와 독립 리뷰가 같은 기준(실습 저장소의 정책 문서)에서 출발하도록 넣지 않았습니다. |

## 실습별 시작 상태

| 실습 | 시작 상태 | 안내서의 작업 폴더 |
|---|---|---|
| 6-1 | 실습 저장소 원본과 6회차 강사 자료(`course/week-06/materials/`)입니다. 이 폴더의 파일은 쓰지 않습니다. | `lab-6-1`, 처음 상태 보관 `lab-6-1-start` |
| 6-2 | 실습 저장소 원본 + 이 폴더의 `.claude/` + 6회차 강사 자료 | `lab-6-2`, 처음 상태 보관 `lab-6-2-start` |

## 만드는 방법

과정 자료 묶음을 홈 폴더의 `cca-f`에 풀었다고 가정합니다. 아래 명령을 실행하면 실습 6-2의 시작 상태를 담은 `lab-6-base` 폴더가 만들어집니다. 각 실습 안내서는 같은 명령에 작업 폴더 이름을 지정하고 시작 상태를 보관하는 절차를 덧붙여 제공하므로, 수강생은 안내서의 명령을 그대로 쓰면 됩니다. 이 문서의 명령은 강사가 시작 상태를 확인할 때 씁니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-6-base
cp -R ~/cca-f/course/labs/checkpoints/week-06/.claude ~/cca-lab/lab-6-base/.claude
cp -R ~/cca-f/course/week-06/materials ~/cca-lab/lab-6-base/materials
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-6-base"
Copy-Item -Recurse "$HOME\cca-f\course\labs\checkpoints\week-06\.claude" "$HOME\cca-lab\lab-6-base\.claude"
Copy-Item -Recurse "$HOME\cca-f\course\week-06\materials" "$HOME\cca-lab\lab-6-base\materials"
```

2026-12-03에 세션 스크래치패드 안에 같은 구성의 폴더를 만들어 아래와 같은 결과를 확인했습니다. 실습 6-2도 이 구성에서 대화형으로 실행했습니다. Windows 명령은 앞 회차의 안내서와 같은 형식이지만 Windows에서 직접 실행해서 확인하지는 않았습니다.

## 확인 방법

| 확인 항목 | 명령 | 기대 결과 |
|---|---|---|
| 설정 파일 | macOS `ls -a . .claude/agents`, Windows `Get-ChildItem -Force . , .claude\agents` | `.claude`와 `materials`가 보이고 `CLAUDE.md`와 `.mcp.json`은 없습니다. `.claude/agents`에는 `ticket-triage.md` 하나만 있고 `.claude`에 `settings.json`은 없습니다. |
| 강사 자료 | macOS `ls materials materials/change-42 materials/reports`, Windows `Get-ChildItem materials, materials\change-42, materials\reports` | `worksheet.md`, `batch-problems.md`, `workshop-sheet.md`, `change-42`의 파일 4개, `reports`의 보고서 2개가 있습니다. |
| 변경 묶음 확인 도구 | `python3 materials/change-42/check_applied.py`(Windows `py -3 ...`) | 네 줄 모두 `적용 전 그대로`이고 마지막 줄은 `결과: 0개 파일만 PR-42와 같습니다.`입니다. |

## 4회차 결과물과의 관계

4회차의 수정으로 `ticket-triage.md`가 바뀌면 이 폴더의 사본도 같은 내용으로 바꿉니다. 2026-12-03에 4회차 완성본과 내용이 같은 것을 확인했습니다.
