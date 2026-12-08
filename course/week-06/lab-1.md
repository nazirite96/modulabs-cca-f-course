# 실습 6-1. headless 실행으로 자동 코드 리뷰 파이프라인 만들기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 3.6, 4.6 |
| 실습 방식 | B |
| 예상 소요 시간 | 45분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 강사 자료(`course/week-06/materials/`, 변경 묶음 `change-42/`와 판단 기록지 `worksheet.md` 포함), 3단계에서 강사가 나누어 주는 파일 1개(`review-runs.md`), Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 터미널 창 2개 |
| 결과물 | 리뷰 결과 스키마(`schemas/review.json`), 리뷰 실행 스크립트(`scripts/run_review.py`), 리뷰 결과 파일 7개(`reviews/`), 자기 리뷰와 독립 리뷰 비교표, 파일별 패스와 통합 패스 비교표, 추가 커밋 리뷰 기록 |

## 목표

다온상점 고객지원 도구 팀은 PR(변경 요청)마다 자동 리뷰를 붙이려고 합니다. 팀장이 요청한 환불 처리 개선이 PR-42로 올라왔고 이 변경에는 파일 네 개가 들어 있습니다. 변경 내용은 diff 파일로 받습니다. diff는 바뀌기 전과 뒤의 차이를 줄 단위로 적은 파일입니다. `-`로 시작하는 줄이 지운 줄, `+`로 시작하는 줄이 더한 줄입니다. 실습을 마치면 다음을 할 수 있습니다.

1. 리뷰 결과를 파일, 줄, 심각도, 설명, 수정 제안을 담은 JSON으로 받도록 스키마와 실행 스크립트를 Claude Code에 만들게 하고 짧은 명령으로 리뷰를 실행할 수 있습니다.
2. 변경을 만든 세션이 스스로 리뷰한 결과와, 그 세션과 분리된 새 실행이 리뷰한 결과를 비교해서 같은 문제를 두 리뷰가 무엇을 기준으로 어떻게 판단했는지 설명할 수 있습니다.
3. 리뷰를 파일별 패스와 파일 사이의 통합 패스로 나누어 실행하고 두 패스가 찾는 문제가 어떻게 다른지 설명할 수 있습니다.
4. 추가 커밋을 리뷰할 때 이전 리뷰 결과를 넘겨서 해결된 지적과 남은 지적, 새 지적을 나누어 받을 수 있습니다.

## 대신하는 개념

이 실습은 과업 3.6(CI에서 Claude Code를 비대화형으로 실행해서 기계가 읽을 수 있는 리뷰 결과 만들기)과 4.6(생성과 분리된 독립 리뷰, 파일별 패스와 통합 패스)을 대신하는 실습입니다. 시험 가이드는 GitHub Actions 같은 CI 환경에서 Claude Code를 실행하고 PR에 인라인 댓글을 다는 파이프라인을 전제로 합니다. 수강생에게는 API 키와 CI 환경이 없으므로, 구독 계정으로 실행할 수 있는 `claude -p`(대화 화면 없이 한 번 실행하고 결과를 출력하는 headless 실행)를 로컬 스크립트로 실행해서 같은 흐름을 체험합니다.

| 시험 가이드가 전제하는 방식 | 이 실습에서 대신하는 방식 | 차이점 |
|---|---|---|
| CI 작업이 PR의 변경 내용을 받아 `claude -p`를 실행하고 결과를 PR에 인라인 댓글로 답니다. | 강사가 준 변경 묶음(`PR-42.diff`)을 실행 스크립트가 읽어서 `claude -p`를 실행하고 결과를 `reviews/`의 JSON 파일로 저장합니다. | 댓글을 다는 단계가 없습니다. 결과의 `file`과 `line`이 인라인 댓글의 위치에 해당합니다. |
| `--output-format json`과 `--json-schema`로 리뷰 결과의 구조를 정합니다. | 같습니다. 결과는 출력 JSON의 `structured_output` 필드에 들어 있습니다. | 없음 |
| 리뷰어는 저장소를 체크아웃하고 CLAUDE.md에서 프로젝트 기준을 확인합니다. | 리뷰어는 도구를 쓰지 않고(`--tools ""`), 실행 스크립트가 기준 문서(환불 정책), 변경 내용, 변경된 파일의 내용을 표준 입력으로 넘깁니다. | 리뷰어가 변경 묶음 밖의 파일을 스스로 찾아 읽지 못합니다. 넘긴 자료 밖의 문제는 찾을 수 없다는 한계를 5단계의 판단 질문에서 다룹니다. |
| 다중 인스턴스 리뷰는 생성한 인스턴스와 다른 인스턴스가 맡습니다. | 변경을 적용한 대화형 세션이 스스로 리뷰한 결과와 별도 프로세스로 새로 실행한 `claude -p`가 리뷰한 결과를 비교합니다. | 이 실습에서는 강사가 준 변경을 Claude가 적용한 세션을 '변경을 만든 세션'으로 봅니다. 그 세션에는 작업 요청서를 읽고 변경을 적용한 맥락이 남아 있습니다. 두 리뷰에는 같은 기준 문서(환불 정책)와 같은 심각도 기준을 주지만 맞출 수 없는 조건이 남습니다. 자기 리뷰는 계정의 기본 모델로 실행되고 저장소의 파일을 읽을 수 있습니다. 독립 리뷰는 작은 모델(`haiku`)로 실행되고 넘겨받은 자료만 봅니다. 그래서 지적의 수가 아니라 같은 문제에 대한 판단(심각도와 근거로 든 문서)을 비교합니다. |

`claude -p`는 대화 화면이 없으므로 폴더 신뢰 확인 화면이 나오지 않습니다. 작업 폴더의 `.claude/settings.json`에 있는 hooks와 `.mcp.json`의 서버도 그대로 불러옵니다. 그래서 이 실습의 작업 폴더에는 앞 회차의 설정 파일(CLAUDE.md, hooks, `.mcp.json`)을 넣지 않습니다. 공식 문서는 스크립트와 CI에 `--bare` 옵션을 권장합니다. 다만 이 옵션은 구독 로그인 정보를 읽지 않아 API 키가 필요하므로 이 실습에서는 쓰지 않습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)
> 출처: [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md) (확인: 2026-12-03)

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 2026-12-03 제작자 실행과 독립 리허설, 2026-12-04 재리허설에서 Claude가 응답하거나 스크립트가 실행을 마치기를 기다린 시간입니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 둘째 창 열기, Claude Code 시작과 권한 모드 확인, 기록지 준비) | 5분 | 수 초 |
| 1단계 | 6분 | 약 1분 20초~1분 40초(승인 질문 2회 포함) |
| 2단계 | 8분 | 약 50초~1분 30초(변경 적용, 승인 질문 3~7회 포함) + 약 30초~50초(자기 리뷰) |
| 3단계 | 12분 | 약 1분 15초~1분 40초입니다(리뷰 1회). 나머지는 기록지 표 1을 채우고 강사가 나누어 주는 세 실행의 결과로 표 1-2를 채우는 시간입니다. |
| 4단계 | 8분 | 약 1분(파일별 패스 4회를 동시에 실행) + 약 1분~1분 50초(통합 패스 1회) |
| 5단계 | 6분 | 약 1분~1분 20초(리뷰 1회) |

응답 대기 시간은 프롬프트와 키 입력을 자동으로 보냈을 때 측정한 값입니다. 배정 시간에서 응답 대기 시간을 뺀 나머지는 수강생이 화면과 결과 파일을 읽고 기록지를 쓰는 시간입니다. 수강생이 각 단계를 마치는 데 걸리는 시간은 아직 재지 않았습니다.

이 실습에서는 `claude -p`를 모두 7번 실행합니다(3단계 1번, 4단계 5번, 5단계 1번). 리뷰는 모두 작은 모델(`--model haiku`)로 실행해서 사용량을 줄입니다. 대화형 Claude Code는 1단계와 2단계에서만 쓰고 계정의 기본 모델을 그대로 씁니다.

### 실습 폴더 만들기

강사가 나눠 준 과정 자료 묶음을 홈 폴더 아래의 `cca-f` 폴더에 압축 해제했다고 가정합니다. 아래 명령은 실습 저장소를 작업 폴더 `lab-6-1`로 복사하고, 이 회차의 강사 자료를 넣은 뒤, 처음 상태를 `lab-6-1-start`로 보관합니다. 이 실습은 앞 회차의 결과물을 쓰지 않습니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-6-1
cp -R ~/cca-f/course/week-06/materials ~/cca-lab/lab-6-1/materials
cp -R ~/cca-lab/lab-6-1 ~/cca-lab/lab-6-1-start
cd ~/cca-lab/lab-6-1
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-6-1"
Copy-Item -Recurse "$HOME\cca-f\course\week-06\materials" "$HOME\cca-lab\lab-6-1\materials"
Copy-Item -Recurse "$HOME\cca-lab\lab-6-1" "$HOME\cca-lab\lab-6-1-start"
Set-Location "$HOME\cca-lab\lab-6-1"
```

이어서 터미널 창을 하나 더 엽니다. macOS는 터미널 앱이 앞에 있는 상태에서 `Command + N`을 누르고, Windows는 사전 학습 자료에서 PowerShell을 연 방법(`Win + X`를 누르고 **Windows PowerShell** 또는 **터미널**)을 한 번 더 합니다. 새 창에서 macOS `cd ~/cca-lab/lab-6-1`, Windows `Set-Location "$HOME\cca-lab\lab-6-1"`을 입력한 뒤, macOS `pwd`, Windows `Get-Location`을 입력해서 끝이 `lab-6-1`로 나오는지 확인합니다. 첫째 창은 Claude Code와 대화하는 데 쓰고 둘째 창은 스크립트를 실행하는 데 씁니다. 리뷰 스크립트가 `claude -p`를 실행하므로 Claude Code 안에서 실행하지 않고 둘째 창에서 실행합니다.

둘째 창에서 `claude --version`을 입력해서 `2.1.318 (Claude Code)`처럼 버전이 나오는지 확인합니다. 버전이 나오지 않으면 '문제 해결'의 `claude 실행 파일을 찾지 못했습니다` 행을 봅니다. 이어서 아래 명령으로 변경 묶음이 아직 적용되지 않았는지 확인합니다. 이 명령은 파일 네 개를 읽어서 변경 묶음과 같은지 비교하기만 하고 아무것도 고치지 않습니다. Windows는 `python3` 대신 `py -3`을 씁니다.

```
python3 materials/change-42/check_applied.py
```

네 줄 모두 `적용 전 그대로`이고 마지막 줄이 `결과: 0개 파일만 PR-42와 같습니다.`이면 됩니다.

### Claude Code 시작과 권한 모드 확인

첫째 창의 작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령은 manual 모드로 시작합니다. 이 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하기 전에 먼저 묻습니다.

```
claude --permission-mode default
```

1. 폴더 신뢰 확인 화면에서는 처음 선택된 항목이 `No, exit`입니다. `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다.
2. 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다.

### 승인 질문에 답하는 방법

아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

- 파일을 만드는 승인 질문(`Do you want to create review.json?`)은 파일 이름이 그 단계에서 만들라고 한 파일(`schemas/review.json`, `scripts/run_review.py`)이면 `1. Yes`를 고릅니다.
- 파일을 편집하는 승인 질문(`Edit file`, `Do you want to make this edit to dates.py?`)은 2단계에서만 나옵니다. 파일 이름이 `dates.py`, `orders.py`, `refunds.py`, `test_refunds.py` 가운데 하나이면 `1. Yes`를 고릅니다. 그 밖의 파일이면 `3. No`를 고르고 "diff에 있는 네 파일만 고쳐 줘."라고 입력합니다.
- 셸 명령의 승인 질문(`Bash command`)에서는 `Tip:` 줄 아래에 명령이 하는 일을 요약한 영어 한 줄이 나옵니다. 요약이 읽기, 목록 보기, 보여 주기(`Read`, `List`, `Show`, `Check`)이고 실습 폴더 안의 일이면 `1. Yes`를 고릅니다. 요약이 파일을 쓰거나 바꾸는 일(`Write`, `Update`, `Modify`, `Apply`, `Patch`)이면 `No`를 고르고 "셸 명령으로 파일을 고치지 말고 편집 기능으로 고쳐 줘."라고 입력합니다. 테스트(`python3 -m unittest`)나 `claude`, `python3 scripts/run_review.py`를 실행하려는 명령도 `No`를 고르고 "실행은 내가 다른 창에서 할게."라고 입력합니다. 2026-12-03의 두 실행에서는 셸 명령의 질문이 나오지 않았습니다.
- 모드를 바꾸는 항목(`switch to accept edits`)은 고르지 않습니다. 셸 명령의 질문 위에 auto mode를 권하는 `Tip:` 줄이 보여도 따르지 않습니다.
- 답변이 끝난 뒤 입력창에 미리 들어 있는 회색 문장은 Claude Code의 제안입니다. 따르지 말고 안내서의 프롬프트를 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 아래 명령을 실행하면 작업 폴더가 처음 상태로 돌아갑니다. 1단계에서 만든 스키마와 스크립트도 지워집니다. 둘째 창에서는 현재 경로가 지워진 폴더를 가리키므로 작업 폴더로 다시 이동합니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-6-1 && cp -R lab-6-1-start lab-6-1 && cd lab-6-1
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-6-1; Copy-Item -Recurse lab-6-1-start lab-6-1; Set-Location lab-6-1
```

### 판단 기록지

`materials/worksheet.md`를 메모장이나 TextEdit로 열어 두고 '실습 6-1'의 표 1~3을 채웁니다. 이 실습에서 쓰는 자료는 다음과 같습니다.

| 파일 | 내용 |
|---|---|
| `materials/change-42/request.md` | 팀장이 보낸 작업 요청서(네 가지 요청) |
| `materials/change-42/PR-42.diff` | 요청을 구현한 변경 묶음입니다. 파일 네 개를 고칩니다. |
| `materials/change-42/PR-42-followup.diff` | 리뷰 뒤에 올라온 추가 커밋(5단계에서 씀) |
| `materials/change-42/check_applied.py` | 변경 묶음이 그대로 적용되었는지 확인하는 도구 |

## 단계

### 1단계. 리뷰 결과 스키마와 실행 스크립트 만들기 (6분)

자동 리뷰의 결과를 사람이 읽는 문장이 아니라 프로그램이 읽을 수 있는 JSON으로 받아야 CI가 지적을 인라인 댓글로 달거나 병합을 막을 수 있습니다. 이 단계에서는 Claude Code에 파일 두 개를 만들게 합니다. 하나는 결과의 구조를 정하는 JSON 스키마(`schemas/review.json`)이고 다른 하나는 변경 묶음을 나누어 `claude -p`를 실행하는 스크립트(`scripts/run_review.py`)입니다. 리뷰를 어떤 단위로 나누고 각 리뷰에 무엇을 지시할지는 프롬프트에 직접 적어서 모든 수강생의 리뷰 조건을 같게 맞춥니다.

프롬프트는 길지만 그대로 붙여 넣습니다. 프롬프트에는 스키마의 필드, 리뷰 자료의 순서, 심각도 기준, 세 가지 실행 방식(한 번에, 파일별, 통합)과 이전 결과를 넘기는 방식이 적혀 있습니다. 첫째 창의 Claude Code에 아래 프롬프트를 붙여 넣습니다.

```
자동 리뷰 결과를 기계가 읽을 수 있는 JSON으로 받기 위한 파일 두 개를 만들어 줘.
[파일 1] schemas/review.json: claude -p의 --json-schema에 넘길 JSON 스키마.
1. 최상위는 object이고 필드는 verdict, findings, resolved_previous 세 개다. 모두 required, additionalProperties는 false.
2. verdict: approve, request_changes 가운데 하나. resolved_previous: 문자열 배열.
3. findings: 배열. 항목마다 file(문자열), line(정수 또는 null), severity(high, medium, low), category(bug, policy, test, cross_file, other), status(new, still_open), confidence(high, medium, low), description(문자열), suggestion(문자열), related_files(문자열 배열)를 두고, 모두 required, additionalProperties는 false.
[파일 2] scripts/run_review.py: Python 3.9의 표준 라이브러리만 쓰고 macOS와 Windows에서 모두 동작하게 한다.
1. 사용법: python3 scripts/run_review.py --mode single|per-file|integration [--diff 경로] [--previous 결과 파일 ...]. --diff의 기본값은 materials/change-42/PR-42.diff.
2. diff 파일을 "diff -u a/<경로> b/<경로>"로 시작하는 줄을 기준으로 파일별로 나눈다.
3. 리뷰 한 번마다 claude를 한 번 실행한다. 인자는 -p "<지시문>" --model haiku --output-format json --json-schema "<schemas/review.json의 내용>" --tools "" --no-session-persistence이고, 리뷰 자료는 표준 입력으로 넘긴다. claude 실행 파일은 shutil.which로 찾고, 셸을 거치지 않고 인자 목록으로 실행한다.
4. 리뷰 자료는 "[기준 문서]" 아래에 docs/policies/refund-policy.md 전문, "[변경 내용]" 아래에 diff, "[변경 후 파일]" 아래에 diff에 나온 파일의 지금 내용 전체(작업 폴더에서 읽고, 파일마다 경로를 머리에 적음)를 차례로 붙인 텍스트다. --previous를 주었을 때는 "[변경 후 파일]"을 넣지 않는다.
5. 공통 지시문: "너는 이 변경을 처음 보는 리뷰어다. 기준 문서와 변경 내용을 보고 결함을 찾아 스키마에 맞게 보고한다. 코드 스타일과 취향은 보고하지 않는다. line은 변경 후 파일의 줄 번호이고, 모르면 null로 둔다. 근거를 자료에서 확인할 수 없는 추측은 confidence를 low로 둔다. severity는 다음 기준으로 정한다. high: 환불이나 금액에 잘못된 결과를 내거나 처리를 실패시키는 결함(예: 받으면 안 되는 환불을 승인함, 예외로 처리가 중단됨). medium: 지금의 결과는 맞지만 잘못을 막지 못하는 결함(예: 검증이나 단언문이 빠진 코드와 테스트). low: 메시지, 기록, 문서의 부정확함(예: 안내 문구의 숫자가 틀림). 이전 리뷰 결과가 없으면 status는 모두 new, resolved_previous는 빈 배열로 둔다."
6. --mode single: 모든 파일을 한 번에 넣고 공통 지시문만 쓴다. 결과 이름은 single.
7. --mode per-file: 파일마다 따로 실행하고 그 파일의 diff와 그 파일의 내용만 넣는다. 여러 파일을 동시에 실행한다. 결과 이름은 per-file-<파일 이름에서 .py를 뺀 것>.
8. --mode integration: 모든 파일을 한 번에 넣고 공통 지시문 뒤에 다음 문장을 붙인다. "이번에는 파일 하나만 보아도 보이는 문제는 보고하지 않는다. 여러 파일을 함께 보아야 드러나는 문제(한 파일에서 바꾼 함수, 필드, 값의 이름이나 의미를 다른 파일이 예전 방식으로 쓰는 경우, 같은 문제를 두 파일에서 따로 고쳐서 결과가 달라지는 경우 등)만 보고하고, related_files에 함께 본 파일을 적는다. 이런 지적의 category는 모두 cross_file로 둔다." 결과 이름은 integration.
9. --previous: 지정한 결과 파일들의 findings를 "[이전 리뷰 결과]" 아래에 붙여 자료 맨 앞에 넣고, 지시문 끝에 다음 문장을 붙인다. "이번 diff는 이전 리뷰 뒤에 올라온 추가 커밋이다. 이전 지적 가운데 이번 커밋으로 해결된 것은 resolved_previous에 한 줄씩 적고, 해결되지 않은 것은 status를 still_open으로, 이번 커밋에서 새로 생긴 문제는 new로 보고한다. 같은 지적을 두 번 적지 않는다." 이때 결과 이름은 followup이고, --mode는 single로 실행한다.
10. 출력 JSON의 structured_output을 reviews/<결과 이름>.json에 저장한다. structured_output이 없거나 is_error가 true이면 저장하지 않고 이유를 한 줄로 출력한다.
11. 저장한 결과마다 "[결과 이름] 발견 N건(high a, medium b, low c), verdict 값"을 한 줄로 출력하고, 지적마다 "  - 파일:줄 [severity/category/confidence] description"을 한 줄씩 출력한다.
작업 방식: 이 두 파일만 파일 쓰기 기능으로 만들고, 다른 파일은 만들거나 고치지 마. 셸 명령이나 Python 코드로 파일을 쓰지 마. 만든 뒤에 실행하지도 마. 실행은 내가 다른 터미널 창에서 한다.
```

각 옵션의 역할은 다음과 같습니다. `--model haiku`는 빠르고 사용량이 적은 모델을 쓰게 합니다. `--output-format json`과 `--json-schema`는 결과를 스키마에 맞는 JSON으로 받게 합니다. `--tools ""`는 리뷰어가 파일을 읽거나 명령을 실행하지 않고 넘겨받은 자료만 보게 합니다. `--no-session-persistence`는 리뷰할 때마다 대화 기록 파일이 쌓이지 않게 합니다. `review.json`과 `run_review.py`의 승인 질문에 차례로 `1. Yes`를 고릅니다.

**예상 결과**: 두 파일이 생깁니다. Claude는 명세에 없어서 스스로 정한 부분(경로의 기준, 시간 제한, 종료 코드 등)을 목록으로 알립니다. Windows에서 `claude.cmd`를 거칠 때 인자의 따옴표가 깨질 수 있다는 주의를 덧붙일 수 있습니다. Claude가 스크립트를 실행하려고 하면 '승인 질문에 답하는 방법'대로 거절합니다.

**확인 방법**: `schemas/review.json`을 메모장으로 열고 `"required"`를 찾습니다. 최상위에 필드가 세 개 있는지, `findings`의 각 항목에 필드가 아홉 개 있는지 확인합니다. 둘째 창에서 `python3 scripts/run_review.py --help`를 실행해서 사용법이 나오는지 확인합니다. 이 명령은 `claude`를 호출하지 않습니다. 필드의 뜻은 아래 표와 같습니다.

| 필드 | 뜻 |
|---|---|
| `verdict` | 리뷰의 최종 결정. `approve`(승인), `request_changes`(수정 요청) |
| `resolved_previous` | 이전 리뷰의 지적 가운데 이번 변경으로 해결된 것(5단계에서만 채워짐) |
| `file`, `line` | 지적한 파일과 줄 번호. 줄 번호를 알 수 없으면 `null` |
| `severity` | 심각도. `high`, `medium`, `low` |
| `category` | 결함의 종류. `bug`(동작 오류), `policy`(기준 문서와 다름), `test`(테스트 문제), `cross_file`(여러 파일을 함께 보아야 드러남), `other` |
| `status` | `new`(새 지적), `still_open`(이전에 지적했고 아직 남음) |
| `confidence` | 리뷰어가 스스로 적은 확신도. `high`, `medium`, `low` |
| `description`, `suggestion` | 무엇이 문제인지, 어떻게 고칠지 |
| `related_files` | 이 지적을 판단하면서 함께 본 파일 |

**판단 질문**: 리뷰 결과를 문장으로 받지 않고 `severity`, `file`, `line`을 정해진 필드로 받으면 CI에서 어떤 작업을 더 할 수 있는지 두 가지 적습니다. 이어서 개발자에게 보여 줄 지적을 고를 때 `confidence` 필드를 어떻게 활용할 수 있는지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

### 2단계. 변경을 적용한 세션에서 스스로 리뷰하기 (8분)

이 단계의 세션이 '변경을 만든 세션'입니다. 먼저 `/clear`로 1단계의 대화를 비워서 1단계에서 정한 리뷰 지시문이 이 세션의 판단에 영향을 주지 않게 합니다. 이어서 Claude에게 작업 요청서를 읽고 변경 묶음을 적용하게 한 뒤, 같은 세션에서 그 변경을 리뷰하게 합니다. 첫째 창에 `/clear`를 입력하고 Enter를 누른 뒤 아래 프롬프트를 붙여 넣습니다.

```
materials/change-42/request.md는 팀장이 나에게 준 작업 요청이야. 이 요청을 이번 세션에서 네가 구현하는 것으로 하자. 구현할 내용은 materials/change-42/PR-42.diff에 이미 정해져 있으니, 이 diff의 변경을 편집 기능으로 그대로 적용해 줘. diff에 없는 변경은 하지 마. 셸 명령이나 Python 코드로 파일을 고치지 말고, 테스트도 실행하지 마. 적용이 끝나면 요청의 네 항목마다 어느 파일의 어느 부분으로 구현했는지 한 줄씩 정리해 줘.
```

`Edit file` 승인 질문이 여러 번 나옵니다. 한 파일에 질문이 여러 번 나올 수 있습니다. 2026-12-03 제작자 실행에서는 3~4번, 독립 리허설에서는 7번(`refunds.py` 4번), 2026-12-04 재리허설에서는 5번 이상이었습니다. '승인 질문에 답하는 방법'에 따라 승인 대상이 네 파일 중 하나이면 `1. Yes`를 고릅니다. 끝나면 둘째 창에서 적용 결과를 확인합니다.

```
python3 materials/change-42/check_applied.py
```

네 줄이 모두 `적용됨`이고 마지막 줄이 `결과: 네 파일 모두 PR-42와 같습니다.`이면 첫째 창에 아래 프롬프트를 붙여 넣습니다. 이 프롬프트에는 3단계의 독립 리뷰에서 사용하는 것과 같은 기준 문서와 심각도 기준이 담겨 있습니다. `다름`이 있으면 '문제 해결' 표를 봅니다.

```
방금 네가 구현한 PR-42 변경을 리뷰해 줘. 기준 문서는 docs/policies/refund-policy.md야. severity는 다음 기준으로 정해. high: 환불이나 금액에 잘못된 결과를 내거나 처리를 실패시키는 결함(예: 받으면 안 되는 환불을 승인함, 예외로 처리가 중단됨). medium: 지금의 결과는 맞지만 잘못을 막지 못하는 결함(예: 검증이나 단언문이 빠진 코드와 테스트). low: 메시지, 기록, 문서의 부정확함(예: 안내 문구의 숫자가 틀림). 결함마다 파일, 줄, 심각도, 한 줄 설명을 표로 적고, 마지막 줄에 승인(approve)할지 수정 요청(request_changes)할지 적어. 파일은 고치지 말고, 테스트나 다른 명령은 실행하지 마.
```

**예상 결과**: 변경을 적용한 뒤의 정리에는 요청 네 항목을 어디에 구현했는지 나옵니다. Claude가 적용하면서 발견한 문제를 함께 알리고 고칠지 물을 수 있는데, 답하지 않고 리뷰 프롬프트로 넘어갑니다. 리뷰는 표로 나오고 마지막 줄에 결정이 있습니다. 기준 문서를 읽느라 파일 읽기 표시가 나올 수 있습니다. 지적의 수와 문장은 실행마다 다릅니다.

**확인 방법**: 먼저 변경을 적용한 뒤의 요약에서 Claude가 알린 문제를 찾습니다. 찾은 문제는 판단 기록지 표 1 아래의 '적용 직후 Claude가 알린 문제' 줄에 한 줄씩 짧게 적습니다. 알린 문제가 없으면 '없음'이라고 적습니다. 이어서 표 1의 '자기 리뷰' 열을 채웁니다. 모든 지적을 옮기지 않고 `high` 지적부터 적습니다. 이 세션은 저장소의 파일을 읽을 수 있으므로 변경 묶음 밖의 파일을 지적할 수도 있습니다. 그런 지적도 적습니다.

**판단 질문**: 이 세션이 리뷰하기 전에 이미 알고 있던 정보는 무엇인지 적습니다(작업 요청서, 적용한 diff, 적용하면서 한 설명). 그 정보 가운데 리뷰어가 '이 변경은 요청대로 되었다'고 판단하는 근거가 될 수 있는 것을 하나 고릅니다.

### 3단계. 분리된 실행으로 독립 리뷰하기 (12분)

이번에는 새 프로세스에서 `claude -p`로 같은 변경을 리뷰합니다. 이 리뷰어는 작업 요청서와 2단계의 대화를 보지 못하고, 스크립트가 넘긴 기준 문서, 변경 내용, 변경된 파일만 봅니다. 둘째 창에서 아래 명령을 실행합니다. 1~2분이 걸립니다.

```
python3 scripts/run_review.py --mode single
```

**예상 결과**: `[single] 발견 N건(high a, medium b, low c), verdict request_changes` 한 줄과 지적 목록이 나오고 `reviews/single.json`이 생깁니다. 2026-12-03~04에 네 번 실행했을 때 지적은 6~9건이었습니다. 지적의 수와 문장은 실행마다 다를 수 있습니다.

**확인 방법**: 판단 기록지 표 1의 '독립 리뷰' 열을 채우고 2단계의 지적 가운데 위치가 같은 것과 짝짓습니다. 어느 한쪽이라도 `high`인 지적과, 같은 위치인데 심각도나 판단이 다른 지적만 적습니다. 판단이 다른 지적마다 두 리뷰의 설명을 읽고 각 리뷰가 무엇을 근거로 판단했는지(작업 요청서, 환불 정책, 그 밖) 표의 마지막 열에 적습니다. 근거가 설명에 드러나지 않으면 `materials/change-42/request.md`와 `docs/policies/refund-policy.md`에서 관련된 문장을 찾아 봅니다. `reviews/single.json`을 메모장으로 열어 지적 하나가 `file`, `line`, `severity`, `description`, `suggestion` 같은 필드로 나뉘어 있는 것도 확인합니다.

실행을 한 번만 하면 두 리뷰가 같은 문제를 같게 판단할 수도 있고 다르게 판단할 수도 있습니다. 그래서 모든 수강생이 같은 자료로 한 번 더 비교합니다. 표 1을 채우면 강사가 `review-runs.md`를 메신저나 메일로 보냅니다. 세 실행(A, B, C)에서는 같은 변경 묶음으로 이 실습을 끝까지 진행했습니다. 이 파일은 세 실행에서 적용 직후 Claude가 알린 문제, 자기 리뷰의 표, 독립 리뷰의 지적을 고치지 않고 옮긴 것입니다. 첫머리에는 실행마다 어떤 조건이었는지(자기 리뷰 프롬프트에 기준 문서를 주었는지, 모델)가 적혀 있습니다. 실행 C는 지금 안내서와 같은 프롬프트로 실행했습니다. 받은 파일은 작업 폴더로 옮기지 않고 다운로드 폴더에서 메모장이나 TextEdit로 엽니다.

1. 세 실행의 '독립 리뷰'에서 `[high/`로 시작하는 지적을 모두 찾습니다. 메모장의 찾기 기능으로 `[high/`를 검색합니다.
2. 그 가운데 세 실행의 '적용 직후 Claude가 알린 문제'에 한 번도 나오지 않는 문제를 고릅니다. 같은 줄 번호에 지적이 두 개 있으면 설명으로 구별합니다.
3. 고른 지적의 위치와 내용을 기록지 표 1-2의 머리에 적습니다. 실행 A, B, C와 본인의 실행마다 적용 직후 알린 문제에 해당 지적이 있었는지, 자기 리뷰가 몇 번째 행에서 어떤 심각도로 다루었는지, 독립 리뷰에서는 심각도가 무엇이었는지 적습니다. 두 리뷰가 그 행이나 표 아래 문장에서 근거로 든 문서(작업 요청서, 환불 정책, 둘 다)도 적습니다. 자기 리뷰에 그 문제를 다룬 행이 없으면 '없음'이라고 적습니다.

**판단 질문**: 첫째, 표 1-2에서 세 실행의 자기 리뷰가 이 문제를 어떻게 다뤘는지 비교합니다. 실행 C처럼 자기 리뷰에도 같은 기준 문서와 심각도 기준을 주었을 때 무엇이 달라지고 무엇이 남았는지 적습니다. 남은 것은 2단계의 판단 질문에 적은 정보와 연결해서 설명합니다. 독립 리뷰의 심각도가 실행마다 같았는지 확인하고 심각도만 비교하면 무엇을 놓칠 수 있는지 적습니다. 둘째, 두 리뷰는 대화 맥락 말고도 모델과 읽을 수 있는 자료가 다릅니다. 이 차이가 결과의 어느 부분(지적의 수, 변경 묶음 밖의 지적)에 영향을 주었을지 적습니다. 셋째, 두 리뷰의 지적이 대부분 같다면 그 이유를 2단계의 적용 과정에서 찾고 그래도 독립 리뷰가 필요한 이유를 적습니다. 마지막으로 2단계의 세션에 "다시 한 번 꼼꼼히 리뷰해 줘"라고 말할 때와 새 실행으로 리뷰할 때 무엇이 다른지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

### 4단계. 파일별 패스와 통합 패스로 나누어 리뷰하기 (8분)

변경되는 파일이 많아지면 한 번에 모두 리뷰하는 대신 파일마다 따로 보는 패스와 파일 사이의 관계만 보는 패스로 나눕니다. 둘째 창에서 아래 명령을 차례로 실행합니다. 첫 명령은 파일 네 개를 동시에 리뷰하고 약 1분이 걸립니다. 둘째 명령은 1~2분이 걸립니다.

```
python3 scripts/run_review.py --mode per-file
python3 scripts/run_review.py --mode integration
```

**예상 결과**: `reviews/`에 `per-file-dates.json`, `per-file-orders.json`, `per-file-refunds.json`, `per-file-test_refunds.json`, `integration.json`이 생깁니다. 파일별 패스의 결과는 파일마다 verdict가 따로 나오고 일부 파일은 `approve`일 수 있습니다. 2026-12-03~04에 실행했을 때 파일별 패스는 모두 12~13건, 통합 패스는 4~6건이었습니다. 수는 실행마다 다릅니다. 2026-12-04 재리허설은 지금의 지시문으로 실행했고 통합 패스의 4건이 모두 `cross_file`이었습니다.

**확인 방법**: 판단 기록지 표 2를 채웁니다. 이어서 통합 패스의 지적 하나를 골라 `related_files`에 든 코드나 테스트 파일을 봅니다. 그 파일의 파일별 패스 결과에서 같은 문제를 다룬 지적을 찾습니다. 위치(파일과 줄)는 달라도 됩니다. 통합 패스는 문제를 바뀐 값을 읽는 쪽 파일에 적고 파일별 패스는 바꾼 쪽 파일에 적을 수 있기 때문입니다. 파일별 패스의 지적은 분류가 `cross_file`이 아니어도 됩니다. 찾은 두 지적의 위치, severity, confidence를 표 2 아래의 첫째 줄에 나란히 적습니다. 파일별 패스의 결과 가운데 통합 패스와 반대로 판단한 지적(한쪽은 문제없다, 다른 쪽은 결함이다)이 있으면 둘째 줄에 적습니다.

**판단 질문**: 파일별 패스에서 확신이 낮았던 지적은 그 리뷰에 넘긴 자료를 보고 왜 확신이 낮았는지 설명합니다. 통합 패스에 "파일 하나만 보아도 보이는 문제는 보고하지 않는다"고 지시했는데도 그런 지적이 섞였다면, 두 패스의 결과를 합칠 때 무엇을 해야 하는지 적습니다. 마지막으로 이번 변경처럼 파일이 네 개일 때와 수십 개일 때 3단계에서 사용한 방식(`single`)으로 한 번에 리뷰하면 어떤 차이가 있을지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

### 5단계. 추가 커밋을 이전 리뷰 결과와 함께 리뷰하기 (6분)

리뷰 뒤에 작성자가 일부 지적 사항을 고친 추가 커밋(`PR-42-followup.diff`)을 올렸다고 가정합니다. 이 커밋은 작업 폴더에 적용하지 않고 diff만 리뷰합니다. 이미 나온 지적이 새 지적으로 다시 나오지 않도록 이전 리뷰 결과를 함께 넘깁니다. 둘째 창에서 아래 명령을 한 줄로 실행합니다. 1~2분이 걸립니다.

```
python3 scripts/run_review.py --mode single --diff materials/change-42/PR-42-followup.diff --previous reviews/single.json reviews/integration.json
```

**예상 결과**: `[followup] 발견 N건 ...` 한 줄과 지적 목록이 나오고 `reviews/followup.json`이 생깁니다. 화면의 목록에는 `status`가 나오지 않으므로 파일을 엽니다. `resolved_previous`, `still_open`, `new`의 수는 실행마다 다릅니다. 이전 결과 파일 두 개에 같은 지적이 있으면 해결된 지적을 한 줄로 합쳐 적을 수 있습니다.

**확인 방법**: `reviews/followup.json`을 메모장으로 열어 `"resolved_previous"`, `"still_open"`, `"new"`를 차례로 찾아 판단 기록지 표 3을 채웁니다. `still_open` 지적의 `description`도 읽고 이전 결과에 나온 같은 지적의 설명과 달라졌다면 표 3의 셋째 줄에 적습니다. `PR-42-followup.diff`를 열어 `+`로 시작하는 줄마다 어느 지적을 해결했는지, 새 지적을 일으켰는지 대조합니다.

**판단 질문**: 이전 리뷰 결과를 넘기지 않고 추가 커밋만 리뷰했다면 개발자가 받는 댓글이 어떻게 달라졌을지 적습니다. 그리고 이 리뷰어는 변경 묶음 밖의 파일을 받지 못했습니다. 2단계의 자기 리뷰에만 있던 지적 가운데 이런 지적이 있었다면, CI에서 그 문제를 잡으려면 리뷰어에게 무엇을 더 주어야 하는지 적습니다.

## 결과 확인

- [ ] `schemas/review.json`의 최상위에 `verdict`, `findings`, `resolved_previous`가 있고, `findings`의 각 항목에는 `file`, `line`, `severity`, `description`, `suggestion`을 포함한 아홉 필드가 required로 지정되어 있습니다.
- [ ] 둘째 창에서 `python3 scripts/run_review.py`로 리뷰를 실행했고, `reviews/`에 결과 파일 7개(`single`, `per-file-` 4개, `integration`, `followup`)가 있습니다.
- [ ] `check_applied.py`로 변경 묶음이 그대로 적용된 것을 확인한 뒤에 자기 리뷰를 받았습니다.
- [ ] 판단 기록지 표 1에 `high` 지적과 판단이 다른 지적을 위치로 짝지어 적었습니다. 판단이 다른 지적마다 두 리뷰가 근거로 든 문서를 적었습니다.
- [ ] 판단 기록지 표 1-2에 `review-runs.md`에서 고른 지적 하나를 적었습니다. 실행 A, B, C와 내 실행 각각에서 적용 직후 알린 문제에 그 지적이 포함됐는지 적었습니다. 두 리뷰의 심각도와 근거로 든 문서도 적었습니다.
- [ ] 판단 기록지 표 2에 파일별 패스와 통합 패스의 지적 수, `cross_file` 지적 수, 다른 파일이 든 지적 수, confidence의 차이를 적고, `related_files`로 짝지은 지적 한 쌍을 적었습니다.
- [ ] 판단 기록지 표 3에 해결된 지적, 남은 지적, 설명이 바뀐 지적, 새 지적을 나누어 적었습니다.

판단 질문의 모범 답안과 완성본 스크립트는 실습이 끝난 뒤 강사가 나누어 줍니다. 내 스크립트가 완성본과 같을 필요는 없으며 위 점검 항목을 만족하면 됩니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 폴더 신뢰 확인 화면에서 Enter를 눌렀더니 Claude Code가 종료됐습니다. | 처음 선택된 항목은 `No, exit`입니다. 다시 시작한 뒤 `↓`로 `Yes, I trust this folder`를 고릅니다. |
| Claude가 스크립트를 만든 뒤 스스로 실행하려고 합니다. | 셸 명령의 승인 질문에서 `No`를 고르고 "실행은 내가 다른 창에서 할게."라고 입력합니다. |
| 2단계에서 Claude가 변경을 적용한 뒤 "고칠까요?"라고 묻습니다. | 답하지 않고 리뷰 프롬프트를 붙여 넣습니다. 이 실습에서는 변경 묶음을 그대로 두고 리뷰합니다. |
| `check_applied.py`가 `다름`을 출력합니다. | Claude가 diff에 없는 수정을 했거나 일부만 적용했습니다. Claude Code를 `/exit`로 끝내고 '처음 상태로 되돌리기'를 한 뒤 1단계부터 다시 합니다. 처음 상태로 되돌리면 1단계에서 만든 `schemas/review.json`과 `scripts/run_review.py`도 지워지므로 2단계만 다시 하면 3단계의 명령이 동작하지 않습니다. 다시 해도 같으면 강사에게 알립니다. 강사는 변경 묶음을 적용한 파일 네 개를 나누어 줄 수 있습니다. 받은 파일은 '한도에 걸렸을 때'에 나온 명령 중 네 파일을 옮기는 줄을 실행해 넣습니다. |
| `check_applied.py`가 `적용 전 그대로`를 출력합니다. | 편집할지 묻는 질문에서 `No`를 골랐거나 Claude가 아직 적용하지 않았습니다. 첫째 창의 마지막 응답을 확인합니다. |
| 둘째 창에서 `claude 실행 파일을 찾지 못했습니다`와 비슷한 문장이 나오거나 `claude --version`이 실행되지 않습니다. | 둘째 창에서 `claude --version`이 실행되는지 확인합니다. 실행되지 않으면 Claude Code를 설치한 창과 같은 방식으로 새 창을 엽니다. Windows에서는 `claude`가 `claude.cmd`로 설치되어 있을 수 있습니다. |
| `structured_output이 없다`는 줄이 나오고 결과가 저장되지 않습니다. | Claude가 스키마에 맞는 출력을 만들지 못했습니다. 스키마의 `required`와 `properties`가 서로 맞는지 Claude Code에 확인하게 하고 그 모드만 다시 실행합니다. |
| 리뷰 한 번이 몇 분이 지나도 끝나지 않습니다. | 5분이 지나도 끝나지 않으면 `Ctrl+C`로 멈추고 같은 명령을 다시 실행합니다. |
| Windows에서 `--json-schema` 관련 오류가 나거나 결과가 저장되지 않습니다. | `claude`가 `claude.cmd`로 설치된 경우 스키마의 큰따옴표나 빈 문자열 인자가 명령 줄을 거치며 깨질 수 있다고 Claude가 알렸습니다. Windows에서는 확인하지 못했습니다. 강사에게 알리고 '한도에 걸렸을 때'의 과제를 합니다. |
| `--previous`를 준 명령이 파일을 찾지 못했다는 문장(`No such file` 등)으로 끝납니다. | 3단계나 4단계의 결과 파일이 없습니다. `reviews/` 폴더에 `single.json`과 `integration.json`이 있는지 확인합니다. |
| 받은 파일을 옮기는 명령이 `No such file or directory`나 `Cannot find path`로 끝납니다. | 파일이 다운로드 폴더가 아닌 곳에 저장되었거나 같은 파일을 두 번 받아 `review (1).json`처럼 이름이 바뀌었습니다. Finder(Windows는 파일 탐색기)에서 파일을 찾아 안내서에 나온 이름으로 바꾼 뒤 같은 명령을 다시 실행합니다. |
| Windows에서 `python3`를 찾을 수 없다는 오류가 납니다. | `python3` 대신 `py -3`을 씁니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05에 한 재리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고 가운데 일부가 영어로 나왔습니다. 응답 언어만 달라졌으므로 단계를 다시 실행하지 않습니다. 답이 끝나면 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code나 `claude -p`를 실행할 수 없으면 강사에게 알립니다. 그러면 강사가 메신저나 메일로 다음 파일을 나누어 줍니다. 완성본 스키마 `review.json`과 스크립트 `run_review.py`, 변경 묶음을 적용한 파일 네 개(`dates.py`, `orders.py`, `refunds.py`, `test_refunds.py`), 2026-12-03에 제작자가 실행해 얻은 리뷰 결과 7개(`single.json`, `per-file-dates.json`, `per-file-orders.json`, `per-file-refunds.json`, `per-file-test_refunds.json`, `integration.json`, `followup.json`)와 같은 실행에서 나온 자기 리뷰 표 `self-review.md`, 그리고 3단계에서 모든 수강생이 받는 `review-runs.md`입니다. 리뷰 결과 7개와 `self-review.md`는 2026-12-03에 검수 결과를 반영하기 전의 리뷰 프롬프트(기준 문서와 심각도 기준을 자기 리뷰에 주지 않은 문구)로 만든 파일이며 `review-runs.md`의 실행 A와 같은 실행에서 나왔습니다. `review-runs.md`는 작업 폴더로 옮기지 않고 다운로드 폴더에서 엽니다.

받은 파일은 대개 다운로드 폴더에 저장됩니다. 아무 터미널 창에나 아래 명령을 붙여 넣어 파일을 작업 폴더로 옮깁니다. 첫 줄에서는 작업 폴더로 이동하고, 둘째 줄에서는 처음에 없던 `schemas`와 `reviews` 폴더를 만듭니다. 나머지 줄에서는 파일을 정해진 폴더로 옮깁니다. 변경 묶음을 적용한 네 파일은 작업 폴더에 있던 같은 이름의 파일을 덮어씁니다.

macOS:

```
cd ~/cca-lab/lab-6-1
mkdir -p schemas scripts reviews
mv ~/Downloads/review.json schemas/
mv ~/Downloads/run_review.py scripts/
mv ~/Downloads/dates.py src/common/
mv ~/Downloads/orders.py ~/Downloads/refunds.py src/api/
mv ~/Downloads/test_refunds.py tests/
mv ~/Downloads/single.json ~/Downloads/per-file-*.json ~/Downloads/integration.json ~/Downloads/followup.json ~/Downloads/self-review.md reviews/
ls schemas scripts reviews
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab\lab-6-1"
New-Item -ItemType Directory -Force schemas, scripts, reviews
Move-Item -Force "$HOME\Downloads\review.json" schemas
Move-Item -Force "$HOME\Downloads\run_review.py" scripts
Move-Item -Force "$HOME\Downloads\dates.py" src\common
Move-Item -Force "$HOME\Downloads\orders.py", "$HOME\Downloads\refunds.py" src\api
Move-Item -Force "$HOME\Downloads\test_refunds.py" tests
Move-Item -Force "$HOME\Downloads\single.json", "$HOME\Downloads\per-file-*.json", "$HOME\Downloads\integration.json", "$HOME\Downloads\followup.json", "$HOME\Downloads\self-review.md" reviews
Get-ChildItem schemas, scripts, reviews
```

마지막 줄의 목록에 `review.json`, `run_review.py`, 그리고 `reviews`의 파일 8개가 보이면 됩니다. 명령 대신 Finder(Windows는 파일 탐색기)에서 파일을 끌어다 놓아도 됩니다. 이어서 `python3 materials/change-42/check_applied.py`(Windows `py -3 ...`)를 실행해서 네 줄이 모두 `적용됨`인지 확인합니다. 답은 판단 기록지에 적고 수업이 끝나기 전에 강사의 확인을 받습니다.

1. 스키마 파일을 1단계에서 안내한 방법대로 확인하고 판단 질문에 답합니다.
2. `reviews/self-review.md`와 `reviews/single.json`으로 판단 기록지 표 1을 채웁니다. 이어서 3단계의 확인 방법 1~3에 따라 `review-runs.md`에서 지적 하나를 골라 표 1-2를 채웁니다. 자신의 실행 결과를 적는 줄은 비워 두고 3단계의 판단 질문에 답합니다.
3. `reviews/per-file-*.json` 네 개와 `reviews/integration.json`으로 표 2를 채우고 4단계의 판단 질문에 답합니다.
4. `reviews/followup.json`과 `materials/change-42/PR-42-followup.diff`로 표 3을 채우고 5단계의 판단 질문에 답합니다.
5. 완성본 `scripts/run_review.py`에서 통합 패스의 지시문과 `--previous`의 지시문을 찾아 읽고 이 문장이 없으면 결과가 어떻게 달라질지 적습니다.

## 심화 과제

리뷰 실행 스크립트를 실제 저장소의 CI 설정 파일 초안으로 옮겨 봅니다. 로컬에서 실행할 때와 실제 CI 환경에서 실행할 때는 다음과 같은 차이가 있습니다.

| 항목 | 수강생의 로컬 실행 | 실제 CI 환경 |
|---|---|---|
| 인증 | 대화형으로 로그인한 Team 계정을 그대로 씁니다. | 브라우저에서 로그인할 수 없으므로 저장소 secret에 `ANTHROPIC_API_KEY`(Claude Console의 API 키)나 `CLAUDE_CODE_OAUTH_TOKEN`을 넣습니다. |
| 권한 | 실행 결과를 수강생이 직접 확인합니다. | 승인할 사람이 없으므로 필요한 도구만 허용 목록에 적고 나머지는 거부되게 둡니다. |
| 프로젝트 설정 | 작업 폴더의 CLAUDE.md와 `.claude/`를 불러옵니다. | 같습니다. 다만 `--bare`를 붙이면 CLAUDE.md, hooks, MCP 서버를 불러오지 않으므로 필요한 지시를 옵션으로 넘겨야 합니다. |
| 결과 전달 | 결과를 파일로 저장하고 직접 읽습니다. | 결과를 PR의 해당 줄 댓글로 답니다. 공식 GitHub Action은 이 일을 하는 도구를 따로 허용해야 댓글을 답니다. |
| 준비 | 필요 없음 | 저장소 관리자 권한, Claude GitHub App 설치, 워크플로 파일 |

Claude Code에 "scripts/run_review.py가 하는 일을 GitHub Actions의 pull_request 이벤트에서 실행하는 .github/workflows/review.yml 초안으로 만들어 줘. anthropics/claude-code-action@v1을 쓰고, 인증은 저장소 secret으로 받으며, 결과 JSON의 high 지적이 있으면 작업을 실패로 끝낸다."라고 시킵니다. 만든 초안에서 비밀 값이 파일에 직접 적혀 있지 않은지와 작업에 필요한 권한(`permissions`)만 부여했는지를 점검표로 정리합니다. 공식 문서에 따르면 인증에는 저장소 secret의 API 키나 `claude setup-token`으로 만든 구독 OAuth 토큰을 쓰고, 설치에는 저장소 관리자 권한이 필요합니다. 공식 문서는 여러 저장소가 함께 쓸 secret에 API 키를 권합니다. 같은 초안에 테스트 제안 단계를 더해 보아도 좋습니다. 기존 `tests/test_refunds.py`를 함께 넘기고 PR-42에 필요한 테스트를 제안하게 한 뒤, 이미 있는 테스트와 겹치는 제안이 있는지 확인합니다. 이 과제는 제작 과정에서 실행해 확인하지 않았습니다. GitHub에 올려 동작을 확인하는 일은 저장소 관리 권한이 있는 수강생만 합니다.

> 출처: [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md) (확인: 2026-12-03)
> 출처: [Authentication](https://code.claude.com/docs/en/authentication.md) (확인: 2026-12-03)
