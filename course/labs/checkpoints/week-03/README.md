# 3회차 시작 상태

이 문서는 3회차 실습(3-1, 3-2)을 시작하는 데 필요한 상태를 만드는 방법을 설명합니다. 3회차는 2회차의 결과물에서 시작합니다. 2회차를 끝내지 못했거나 2회차의 작업 폴더를 잃어버린 수강생도 아래 방법으로 같은 상태를 만들 수 있으므로, 이 폴더에는 실습 3-2에 덧씌울 설정 파일 하나(`lab-3-2/.mcp.json`)만 두고, 나머지는 복사할 원본을 안내합니다.

## 시작 상태의 구성

| 순서 | 복사할 것 | 원본 위치 | 비고 |
|---|---|---|---|
| 1 | 실습 저장소 원본 | `course/labs/starter/` | 일부러 넣은 결함(날짜 형식, 환불 한도, 실패하는 테스트, 비슷한 조회 함수)이 그대로 있어야 합니다. |
| 2 | 실습 2-1의 완성본 | `course/week-02/solutions/lab-1/` | `CLAUDE.md`와 숨김 폴더 `.claude`(경로별 규칙 2개, 명령 1개, skill 1개)를 저장소 최상위에 덧씌웁니다. |
| 3 | 3회차의 MCP 서버 시작본 | `course/week-03/materials/mcp/` | 실습 3-1의 '시작하기 전에'에서 복사합니다. 이 단계에 필요한 명령은 각 실습 안내서에 있습니다. |

실습 2-2의 코드 수정(14일째 환불 판정, 날짜 형식 통일)은 적용하지 않습니다. 4회차 이후의 실습에서는 샘플 저장소의 결함을 그대로 사용하기 때문입니다. 2회차 실습 2-2를 끝낸 수강생도 자신의 2-2 작업 폴더를 이어서 쓰지 말고 아래 명령으로 새로 만듭니다.

## 만드는 방법

과정 자료 묶음을 홈 폴더의 `cca-f`에 풀었다고 가정합니다. 다른 곳에 풀었다면 경로의 앞부분을 바꿉니다. 아래 명령은 1과 2를 차례로 복사해서 `lab-3-base` 폴더를 만듭니다. 각 실습 안내서는 아래 명령에 서버를 복사하고 시작 상태를 보관하는 절차를 더해 별도의 명령으로 제공합니다. 수강생은 안내서의 명령을 그대로 쓰면 됩니다. 이 문서의 명령은 강사가 시작 상태를 확인할 때 씁니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-3-base
cp -R ~/cca-f/course/week-02/solutions/lab-1/. ~/cca-lab/lab-3-base/
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-3-base"
Copy-Item -Recurse -Force "$HOME\cca-f\course\week-02\solutions\lab-1\*" "$HOME\cca-lab\lab-3-base"
```

둘째 줄의 `/.`(macOS)와 `\*`(Windows)는 폴더 자체가 아니라 폴더 안의 내용을 복사하라는 뜻이며 숨김 폴더 `.claude`도 함께 복사됩니다. Windows 명령은 2회차 안내서와 같은 형식이지만 Windows에서 직접 실행해서 확인하지는 않았습니다.

## 확인 방법

| 확인 항목 | 명령 | 기대 결과 |
|---|---|---|
| 2회차 설정 파일 | macOS `ls -a`, Windows `Get-ChildItem -Force` | `CLAUDE.md`와 `.claude`가 보입니다. `.mcp.json`과 `mcp` 폴더는 아직 없습니다. |
| 규칙, 명령, skill | macOS `ls .claude/rules .claude/commands .claude/skills` | `api-policy.md`, `testing.md`, `classify-ticket.md`, `repo-overview`가 보입니다. |
| 테스트 | `python3 -m unittest discover -s tests`(Windows는 `py -3 -m unittest discover -s tests`) | 45개를 실행하면 마지막 줄에 `FAILED (failures=1)`이 표시됩니다. 2-2의 수정을 적용하지 않았으므로 실패가 1개 나오는 것이 정상입니다. |

## 실습별 시작 상태

| 실습 | 시작 상태 | 안내서의 작업 폴더 |
|---|---|---|
| 3-1 | 위의 시작 상태에 `course/week-03/materials/mcp/`를 `mcp/`로 복사한 상태 | `lab-3-1`, 처음 상태 보관 `lab-3-1-start` |
| 3-2 | 3-1의 시작 상태에서 저장소 최상위에 `course/labs/checkpoints/week-03/lab-3-2/.mcp.json`을 추가한 상태입니다. 이 파일은 실습 3-1의 2단계에서 만드는 `.mcp.json`과 내용이 같습니다. 3-1을 끝낸 수강생도 같은 명령으로 새 폴더를 만듭니다. | `lab-3-2`, 처음 상태 보관 `lab-3-2-start` |

3회차의 완성본으로 4회차의 시작 상태를 만듭니다. 방법은 4회차의 실습 안내서에 나와 있습니다.
