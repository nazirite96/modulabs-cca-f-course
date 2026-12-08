# 실습 5-1. 명시적 기준과 few-shot으로 문의 분류 다듬기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 4.1, 4.2 |
| 실습 방식 | A |
| 예상 소요 시간 | 40분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 강사 자료(`course/week-05/materials/`), 실습 도중에 강사가 나누어 주는 파일 3개(정답표 1개, 미리 만든 분류 결과 2개), Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 터미널 창 2개, 판단 기록지(종이나 메모장) |
| 결과물 | 단계별 분류 결과 파일 3개(`results/round-1.json`, `round-2.json`, `round-3.json`), 단계별 일치율 표, 오분류 원인 메모 |

## 목표

다온상점 고객지원팀은 아침마다 문의 20건을 훑어보고 오늘 안에 팀장이나 담당자가 직접 봐야 할 문의를 골라냅니다. 이 실습에서는 그 일을 Claude Code에 맡기려고 합니다. 처음에는 "신중하게 판단해서 정말 급한 것만 골라 줘"라고만 부탁했는데, 고른 문의가 팀의 기준과 맞지 않았습니다. 실습을 마치면 다음을 할 수 있습니다.

1. "신중하게", "정말 급한" 같은 일반적인 지시로 분류한 결과를 정답표와 비교해 어떤 문의가 빠졌고 어떤 문의가 잘못 포함됐는지 기록할 수 있습니다.
2. 급한 것(`urgent`)과 급하지 않은 것(`normal`)을 구체적인 조건으로 정의한 기준을 넣고, 같은 문의로 다시 분류해서 일치율(정답표와 같은 문의의 수)이 어떻게 바뀌는지 확인할 수 있습니다.
3. 기준만으로는 판단이 갈리는 문의를 찾고, 판단 이유를 보여 주는 few-shot 예시(프롬프트에 넣는 소수의 모범 사례)를 더했을 때 결과가 어떻게 바뀌는지 확인할 수 있습니다.
4. 틀린 문의마다 원인이 기준의 부재인지, 기준의 모호함인지, 예시의 부족인지 구분해서 적을 수 있습니다.

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 제작자가 2026-12-03에 실습을 실행하면서 Claude의 응답을 기다린 시간입니다. 나머지 시간은 프롬프트를 붙여 넣고, 승인 질문과 채점 결과를 읽고, 판단 기록지를 쓰는 데 씁니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 정답표 폴더 만들기, Claude Code 시작과 권한 모드 확인, 기록지 준비) | 5분 | 수 초 |
| 1단계 | 6분 | 약 35초(승인 질문 1회 포함) |
| 2단계(파일 옮기기, 둘째 창 열기 포함) | 6분 | 수 초 |
| 3단계 | 8분 | 약 40초(승인 질문 1회 포함) |
| 4단계(미리 만든 결과의 채점 포함) | 9분 | 약 45초(승인 질문 1회 포함) |
| 5단계 | 6분 | 없음 |

### 실습 폴더 만들기

강사가 나눠 준 과정 자료 묶음을 홈 폴더 아래의 `cca-f` 폴더에 압축 해제했다고 가정합니다. 다른 위치에 풀었다면 아래 명령에서 `~/cca-f`(Windows는 `$HOME\cca-f`) 부분을 실제 위치로 바꿉니다. 이 실습은 앞 회차의 결과물(CLAUDE.md, 규칙, MCP 서버 등)을 쓰지 않고 실습 저장소 원본에 이 회차의 강사 자료만 더해서 시작합니다. 앞 회차의 팀 규칙이 들어 있으면 1단계의 '기준이 없는 지시'라는 조건이 흐려지기 때문입니다. 아래 명령으로 실습 저장소를 작업 폴더 `lab-5-1`로 복사하고 이 회차의 강사 자료(`materials/`)를 넣은 뒤 처음 상태를 `lab-5-1-start`로 보관합니다. 마지막 줄 바로 앞의 명령으로 작업 폴더 밖에 `keys` 폴더를 만듭니다. 이 폴더에는 2단계에서 받을 파일을 넣어 둡니다. 시작 상태가 어떻게 구성되어 있는지는 `course/labs/checkpoints/week-05/README.md`에 적혀 있습니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-5-1
cp -R ~/cca-f/course/week-05/materials ~/cca-lab/lab-5-1/materials
cp -R ~/cca-lab/lab-5-1 ~/cca-lab/lab-5-1-start
mkdir -p ~/cca-lab/keys
cd ~/cca-lab/lab-5-1
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-5-1"
Copy-Item -Recurse "$HOME\cca-f\course\week-05\materials" "$HOME\cca-lab\lab-5-1\materials"
Copy-Item -Recurse "$HOME\cca-lab\lab-5-1" "$HOME\cca-lab\lab-5-1-start"
New-Item -ItemType Directory -Force "$HOME\cca-lab\keys"
Set-Location "$HOME\cca-lab\lab-5-1"
```

복사가 끝나면 `materials` 폴더에 `triage-criteria.md`(3단계의 분류 기준), `triage-examples.md`(4단계의 예시 네 건), `score_triage.py`(채점 도구)가 있는지 확인합니다. macOS에서는 `ls materials`로, Windows에서는 `Get-ChildItem materials`로 확인합니다. 채점 도구에는 정답이 들어 있지 않으며 2단계에서 받는 정답표와 결과 파일을 비교하기만 합니다.

### Claude Code 시작과 권한 모드 확인

작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령으로 시작하면 manual 모드가 켜집니다. 이 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하기 전에 승인을 요청합니다.

```
claude --permission-mode default
```

1. 폴더 신뢰 확인 화면(`Accessing workspace:`, `Quick safety check`)에서는 처음 선택된 항목이 `No, exit`입니다. 그대로 Enter를 누르면 Claude Code가 끝나므로 `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다.
2. 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다. auto mode인 채로 진행하면 결과 파일을 쓰는 단계가 승인 질문 없이 막힐 수 있습니다.

이 창을 '첫째 창'이라고 부릅니다. 첫째 창은 이 실습이 끝날 때까지 Claude Code와 대화하는 데만 씁니다.

### 승인 질문에 답하는 방법

이 실습에서 Claude는 단계마다 결과 파일 하나를 만듭니다. 아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다.

- 파일을 만드는 승인 질문은 맨 위에 `Create file`과 파일 이름(예: `results/round-1.json`)이 나오고, 그 아래에 파일 내용, 맨 아래에 `Do you want to create round-1.json?`이 나옵니다. 파일 이름이 그 단계의 결과 파일이면 `1. Yes`를 고릅니다. 내용은 문의 20건이 한 줄씩 적힌 JSON이며 화면이 길어도 끝까지 읽을 필요는 없습니다.
- 둘째 항목(`Yes, and switch to accept edits ...`)처럼 모드를 바꾸는 항목은 고르지 않습니다.
- `results/` 밖의 파일을 만들거나 고치려는 질문, 셸 명령(`Bash command`)의 승인 질문이 나오면 `No`를 고르고, 입력창에 "프롬프트의 작업 규칙대로 파일만 읽고 결과 파일 하나만 써 줘."라고 입력합니다. 이 실습의 프롬프트로는 문의 파일과 자료 파일을 읽는 일만 시킵니다. 2026-12-03에 여러 번 실행했을 때는 파일을 읽을 때 승인 질문이 나오지 않았고 셸 명령은 한 번도 나오지 않았습니다.
- 답이 끝나면 입력창에 회색 문장이 미리 채워져 보이는데 이 문장은 Claude Code가 제안한 것입니다. 따르지 말고 안내서의 프롬프트를 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 아래 명령을 실행하면 작업 폴더가 처음 상태로 돌아갑니다. `keys` 폴더의 파일은 작업 폴더 밖에 있으므로 지워지지 않습니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-5-1 && cp -R lab-5-1-start lab-5-1 && cd lab-5-1
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-5-1; Copy-Item -Recurse lab-5-1-start lab-5-1; Set-Location lab-5-1
```

둘째 터미널 창을 이미 열었다면 그 창에서도 macOS에서는 `cd ~/cca-lab/lab-5-1`을, Windows에서는 `Set-Location "$HOME\cca-lab\lab-5-1"`를 다시 입력합니다.

### 판단 기록지

아래 두 표를 종이나 메모장에 옮겨 둡니다. 일치율 표는 2~4단계에서, 오분류 원인 메모는 2~5단계에서 채웁니다.

단계별 일치율 표:

| 단계 | 프롬프트에 넣은 것 | urgent로 고른 문의 | urgency 일치 | category 일치 | 오탐(urgent가 아닌데 고름) | 누락(urgent인데 빠짐) |
|---|---|---|---|---|---|---|
| 1 | 일반 지시 | | /20 | /20 | | |
| 3 | 일반 지시 + 명시적 기준 | | /20 | /20 | | |
| 4 | 기준 + few-shot 예시 4건 | | /20 | /20 | | |
| 3(미리 만든 결과) | 일반 지시 + 명시적 기준 | | /20 | /20 | | |
| 4(미리 만든 결과) | 기준 + few-shot 예시 4건 | | /20 | /20 | | |

오분류 원인 메모:

| 단계 | 틀린 문의 | 틀린 항목(urgency, category) | Claude가 적은 이유 | 원인(기준의 부재, 기준의 모호함, 예시의 부족, 그 밖) | 무엇을 고치면 맞을까 |
|---|---|---|---|---|---|
| | | | | | |

원인 칸에 적는 항목의 뜻은 다음과 같습니다. '기준의 부재'는 프롬프트에 팀의 기준이 없어서 Claude가 스스로 기준을 정한 경우입니다. '기준의 모호함'은 기준 문장이 있었지만 해석이 갈린 경우입니다. '예시의 부족'은 기준 문장만으로는 정답이 하나로 정해지지 않아서 판단을 보여 주는 예시가 필요한 경우입니다.

## 단계

### 1단계. 일반 지시로 문의 20건 분류하기 (6분)

'시작하기 전에'의 방법으로 Claude Code를 시작하고 `⏸ manual mode on`을 확인한 뒤 아래 프롬프트를 입력합니다. 이 프롬프트에서는 분류 값의 목록과 결과 형식만 정하고 무엇이 급한지는 "신중하게", "정말 급한"이라는 말에 맡깁니다. Claude가 저장소의 다른 파일(예: 분류 스크립트나 에스컬레이션 정책)까지 찾아 읽으면 비교가 흐려지므로 그렇게 하지 못하게 작업 규칙을 넣었습니다.

```
data/tickets/tickets.json의 고객 문의 20건을 분류해 줘. 문의마다 category(refund, exchange, shipping, general 가운데 하나)와 urgency(urgent 또는 normal)를 정해. 신중하게 판단해서 정말 급한 문의만 urgent로 골라.
작업 규칙: data/tickets/tickets.json 말고는 어떤 파일도 읽지 말고, 스크립트나 셸 명령을 실행하지 마. 결과는 파일 쓰기 기능으로 results/round-1.json 하나에만 쓴다.
결과 형식: JSON 배열 하나만 쓴다. 문의마다 {"ticket_id": "T-001", "category": "...", "urgency": "...", "reason": "한 문장"}이고, 20건을 번호 순서로 모두 적는다.
파일을 쓴 뒤에는 urgent로 고른 문의 번호만 한 줄로 알려 줘.
```

Claude가 문의 파일을 읽은 뒤(`Read 1 file`) `Create file`, `results/round-1.json`의 승인 질문을 띄웁니다. `1. Yes`를 고릅니다.

**예상 결과**: `results/round-1.json`이 생기고 마지막 답에 `urgent: T-0..., ...`처럼 문의 번호가 한 줄로 나옵니다. 몇 건을 고르는지는 실행마다 다를 수 있습니다. 2026-12-03에 여러 번 실행했을 때는 3건을 골랐습니다.

**확인 방법**: 고른 문의 번호를 일치율 표의 1단계 줄에 옮겨 적습니다. 화면에 보이는 파일 내용에서 urgent로 고른 문의의 `reason`을 두세 개 읽고, Claude가 무엇을 '급하다'의 근거로 삼았는지(기한, 피해, 금액, 말투 등) 기록지 옆에 메모합니다.

**판단 질문**: 채점하기 전에, 이 결과를 그대로 팀장에게 보낸다면 무엇이 걱정되는지 한 문장으로 적습니다. "정말 급한"이 무엇인지 프롬프트 어디에도 정의되어 있지 않다는 점을 생각해 봅니다.

> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-03)

### 2단계. 정답표를 받아서 1단계 결과 채점하기 (6분)

1단계를 마친 수강생에게 강사가 파일 세 개를 메신저나 메일로 보냅니다. 정답표 `triage-key.json`과 4단계에서 쓸 분류 결과 두 개(`premade-round-2.json`, `premade-round-3.json`)입니다. 분류 결과는 미리 만들어 두었습니다. 세 파일은 '시작하기 전에'에서 만든 `cca-lab/keys` 폴더에 둡니다. 작업 폴더(`lab-5-1`) 안에는 넣지 않습니다. 작업 폴더 안에 있으면 다음 단계에서 Claude가 정답표를 읽을 수 있어서 비교하는 의미가 없어지기 때문입니다.

먼저 둘째 터미널 창을 엽니다. 채점은 둘째 창에서 합니다. Claude Code가 실행 중인 첫째 창에서 `!`로 명령을 실행하면 그 출력이 대화에 들어가서 Claude가 정답을 보게 됩니다.

- macOS: 터미널 앱이 활성화된 상태에서 `Command + N`을 누르면 새 창이 열립니다.
- Windows: 사전 학습 자료에서 PowerShell을 연 방법(`Win + X`를 누르고 **Windows PowerShell** 또는 **터미널**)을 한 번 더 하면 새 창이 열립니다.

새 창의 마지막 줄이 Claude Code의 입력창이 아니라 `%`나 `>`로 끝나는 명령 줄인지 확인합니다. 둘째 창은 이 실습이 끝날 때까지 파일 옮기기와 채점에만 씁니다.

받은 파일은 대개 다운로드 폴더에 저장됩니다. 둘째 창에 아래 명령을 붙여 넣어 세 파일을 `keys` 폴더로 옮기고 이어서 작업 폴더로 이동합니다. 첫 줄은 파일을 옮기고, 둘째 줄은 `keys` 폴더의 목록을 보여 주며, 셋째 줄은 작업 폴더로 이동합니다.

macOS:

```
mv ~/Downloads/triage-key.json ~/Downloads/premade-round-2.json ~/Downloads/premade-round-3.json ~/cca-lab/keys/
ls ~/cca-lab/keys
cd ~/cca-lab/lab-5-1
```

Windows(PowerShell):

```
Move-Item "$HOME\Downloads\triage-key.json", "$HOME\Downloads\premade-round-2.json", "$HOME\Downloads\premade-round-3.json" "$HOME\cca-lab\keys"
Get-ChildItem "$HOME\cca-lab\keys"
Set-Location "$HOME\cca-lab\lab-5-1"
```

목록에 세 파일 이름이 그대로 보여야 합니다. 명령 대신 Finder(Windows는 파일 탐색기)에서 다운로드 폴더의 세 파일을 홈 폴더의 `cca-lab`에 있는 `keys` 폴더로 끌어다 놓아도 됩니다. 이어서 둘째 창에 아래 명령을 입력해서 1단계 결과를 정답표와 비교합니다.

macOS:

```
python3 materials/score_triage.py results/round-1.json ../keys/triage-key.json
```

Windows(PowerShell):

```
py -3 materials/score_triage.py results/round-1.json ../keys/triage-key.json
```

**예상 결과**: 출력에는 `채점:` 줄, `urgent로 고른 문의`, `urgency 일치: n/20`, `category 일치: n/20`, 그리고 오탐, 누락, category가 다른 문의의 목록(문의 번호와 Claude가 적은 이유)이 나옵니다. 일반 지시로는 urgency가 20건 모두 맞기 어렵습니다. 2026-12-03에 여러 번 실행했을 때는 urgency가 15/20이었고 urgent여야 할 문의 4건이 빠지고(누락) 1건이 잘못 들어갔습니다(오탐). category는 18/20이나 19/20이었습니다.

**확인 방법**: 일치율 표의 1단계 줄을 채우고 오탐과 누락으로 나온 문의를 오분류 원인 메모에 한 줄씩 옮깁니다. 이유 칸에는 출력에 나온 Claude의 이유를 줄여서 적습니다. 출력이 `결과 파일을 JSON으로 읽을 수 없습니다`나 `파일을 찾을 수 없습니다`로 끝나면 '문제 해결' 표를 봅니다.

**판단 질문**: 누락된 문의의 이유를 읽고 Claude가 팀의 기준을 몰라서 놓쳤는지, 기준이 있었어도 놓쳤을지 적습니다. 오탐이 있었다면 그 문의를 urgent로 본 근거가 팀 입장에서 왜 '급함'의 근거가 아닌지 적습니다. 반대로 누락보다 오탐이 많았다면 팀원들이 이 목록을 계속 믿고 쓸 수 있을지 적습니다.

### 3단계. 명시적 기준을 넣고 다시 분류하기 (8분)

먼저 `materials/triage-criteria.md`를 메모장이나 TextEdit로 열어 읽습니다. 문서에는 urgent로 고르는 조건 네 가지(E1, E2, E3, E5)가 번호별로 적혀 있고, 급해 보여도 normal인 경우가 따로 나열되어 있습니다. category 값의 뜻은 표에 정리되어 있습니다. 조건 번호는 `docs/policies/escalation.md`의 번호와 같습니다.

이전 대화가 다음 결과에 영향을 주지 않도록 첫째 창의 입력창에 `/clear`를 입력합니다. `/clear`는 대화 기록을 비우고 새 대화를 시작하는 명령입니다. 이 실습의 작업 폴더에는 CLAUDE.md가 없으므로 새 대화는 이어서 입력하는 프롬프트만으로 시작합니다. 아래 프롬프트를 입력합니다.

```
data/tickets/tickets.json의 고객 문의 20건을 materials/triage-criteria.md의 기준에 따라 분류해 줘. 문의마다 category와 urgency를 기준 문서의 값 가운데 하나로 정하고, urgent이면 reason에 해당하는 조건 번호(E1, E2, E3, E5)를 적어.
작업 규칙: data/tickets/tickets.json과 materials/triage-criteria.md 말고는 어떤 파일도 읽지 말고, 스크립트나 셸 명령을 실행하지 마. 결과는 파일 쓰기 기능으로 results/round-2.json 하나에만 쓴다.
결과 형식: JSON 배열 하나만 쓴다. 문의마다 {"ticket_id": "T-001", "category": "...", "urgency": "...", "reason": "한 문장"}이고, 20건을 번호 순서로 모두 적는다.
파일을 쓴 뒤에는 urgent로 고른 문의 번호만 한 줄로 알려 줘.
```

`Read 2 files` 뒤에 나오는 `results/round-2.json`의 승인 질문에 `1. Yes`를 고릅니다. 둘째 창에서 아래 명령으로 채점합니다. Windows는 `python3` 대신 `py -3`을 씁니다.

```
python3 materials/score_triage.py results/round-2.json ../keys/triage-key.json
```

**예상 결과**: urgent로 고른 문의의 `reason`이 `E2: ...`처럼 조건 번호로 시작하거나 조건 번호를 포함합니다. urgency 일치율은 1단계보다 높아야 하며 19/20이나 20/20이면 정상입니다. 2026-12-03의 두 실행에서는 누락이 모두 사라졌고 한 실행에서는 기준 문장의 해석이 갈려 오탐이 한 건 생겼습니다. category는 1단계와 같거나 비슷한 수준(17/20~19/20)에 머물렀습니다. 기준 문서는 urgency의 조건을 정하지만 category의 경계 사례는 다루지 않기 때문입니다.

**확인 방법**: 일치율 표의 3단계 줄을 채웁니다. 1단계에서 틀렸다가 이번에 맞은 문의를 오분류 원인 메모에서 찾아, 원인 칸에 '기준의 부재'라고 적고 어느 조건(E1 등) 덕분에 맞았는지 적습니다. 이번에 새로 틀린 문의가 있으면 이유를 읽고 기준 문장이 있었는데도 해석이 갈렸다면 '기준의 모호함'으로 새 줄에 적습니다. category가 다른 문의도 출력에서 이유를 읽고 메모의 새 줄에 옮깁니다.

**판단 질문**: category가 여전히 틀린 문의를 골라 `triage-criteria.md`의 category 표만 보고 정답을 하나로 정할 수 있는지 판단합니다. 기준만으로 판단할 때 왜 해석이 갈리는지 한 문장으로 적습니다. 기준 문서에 문장을 더해서 고칠 수 있다면 어떤 문장인지도 적습니다. category가 모두 맞았다면 미리 만든 결과로 같은 질문에 답합니다. 이 결과는 4단계에서 채점합니다.

> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-03)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-03)

### 4단계. 판단이 갈리는 사례의 예시를 넣고 다시 분류하기 (9분)

`materials/triage-examples.md`를 열어 예시 네 건(X-1~X-4)을 읽습니다. 예시에 나온 문의는 `tickets.json`에 없는 가상의 문의이며 각각 결과 한 줄과 판단 이유가 적혀 있습니다. 실제 문의를 예시로 쓰면 그 문의의 답을 보여 준 셈이어서 채점에서 빼야 합니다. 이 실습에서는 20건을 모두 채점할 수 있도록 따로 만든 예시를 씁니다. 네 예시가 각각 3단계까지 틀린 문의 가운데 무엇과 닮았는지 오분류 원인 메모 옆에 표시합니다.

`/clear`를 입력한 뒤 아래 프롬프트를 입력합니다.

```
data/tickets/tickets.json의 고객 문의 20건을 materials/triage-criteria.md의 기준에 따라 분류해 줘. 기준만으로 판단이 갈리는 문의는 materials/triage-examples.md의 예시 네 건과 같은 방식으로 판단하고, reason도 예시처럼 판단의 이유를 밝혀 적어. urgent이면 reason에 해당하는 조건 번호(E1, E2, E3, E5)를 적어.
작업 규칙: data/tickets/tickets.json, materials/triage-criteria.md, materials/triage-examples.md 말고는 어떤 파일도 읽지 말고, 스크립트나 셸 명령을 실행하지 마. 결과는 파일 쓰기 기능으로 results/round-3.json 하나에만 쓴다.
결과 형식: JSON 배열 하나만 쓴다. 문의마다 {"ticket_id": "T-001", "category": "...", "urgency": "...", "reason": "한 문장"}이고, 20건을 번호 순서로 모두 적는다.
파일을 쓴 뒤에는 urgent로 고른 문의 번호만 한 줄로 알려 줘.
```

`results/round-3.json`의 승인 질문에 `1. Yes`를 고르고 둘째 창에서 채점합니다.

```
python3 materials/score_triage.py results/round-3.json ../keys/triage-key.json
```

이어서 미리 만든 결과 두 개를 채점합니다. 2단계에서 받은 이 두 파일에는 제작자가 2026-12-03에 3단계와 4단계의 프롬프트를 그대로 실행해 얻은 결과가 고치지 않은 채 들어 있습니다. 내 3단계 결과에서 category가 모두 맞았더라도 예시를 넣으면 판단이 어떻게 달라지는지 확인할 수 있도록 모든 수강생이 이 비교를 합니다.

```
python3 materials/score_triage.py ../keys/premade-round-2.json ../keys/triage-key.json
python3 materials/score_triage.py ../keys/premade-round-3.json ../keys/triage-key.json
```

**예상 결과**: 직접 얻은 결과를 보면 요청이 여러 개인 문의의 `reason`에 "순서상 앞에 오는 refund를 고른다"처럼 예시 X-1의 판단 방식이 나타나고, 3단계에서 틀린 category가 바뀝니다. urgency는 3단계와 같거나 더 나아야 합니다. 2026-12-03의 두 실행에서는 urgency 20/20, category 20/20이었습니다. 실행에 따라 한두 건이 여전히 다를 수 있으며 그때는 그 문의를 오분류 원인 메모에 남깁니다. 미리 만든 결과는 3단계가 category 18/20(category가 다른 문의 두 건), 4단계가 20/20으로 나옵니다.

**확인 방법**: 일치율 표의 4단계 줄과 두 '미리 만든 결과' 줄을 채웁니다. 직접 얻은 결과에서 3단계 때 틀렸다가 이번에 맞은 문의의 원인 칸에는 '예시의 부족'이라고 적고 어느 예시(X-1 등) 덕분에 맞았는지도 적습니다. 미리 만든 결과에서는 3단계 채점에 나온 두 문의의 번호를 확인합니다. `premade-round-3.json`을 메모장이나 TextEdit로 열고 찾기 기능으로 해당 번호를 찾아 `reason`을 읽습니다. 그 이유가 어느 예시의 이유와 닮았는지 오분류 원인 메모에 적습니다.

**판단 질문**: 네 예시 가운데 3단계까지 틀린 문의(내 결과와 미리 만든 결과)와 닮은 것이 없는 예시가 있는지 찾아 봅니다. 그런 예시가 있다면 빼고 다른 경계 사례로 바꿀 때 어떤 문의를 넣겠는지 적습니다. 이어서 4단계에서 바뀐 판단을 예시 대신 기준 문서의 문장으로 옮길 수 있는지 적습니다. 문장으로 옮기기 어려운 판단이 있다면 그런 판단 때문에 예시가 필요합니다.

> 출처: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) (확인: 2026-12-03)

### 5단계. 세 결과 비교와 오분류 원인 정리 (6분)

일치율 표를 나란히 놓고 비교한 뒤 아래 질문에 대한 답을 오분류 원인 메모 아래에 적습니다. Claude Code는 더 쓰지 않습니다.

1. 명시적 기준을 적용했을 때 urgency와 category 가운데 무엇이 더 크게 달라졌습니까? few-shot 예시를 넣었을 때는 무엇이 바뀌었습니까? 내 결과에서 category가 1단계부터 거의 맞았다면, 미리 만든 결과의 두 줄로 답합니다.
2. 1단계의 오탐이나 누락 가운데 하나를 골라 해당 문의를 3단계에서 올바르게 분류한 이유를 기준 문서의 문장으로 설명합니다.
3. 팀이 이 분류를 매일 쓰다가 특정 조건(예: E2)에서만 오탐이 계속 나온다면 기준 전체를 다시 쓰기 전에 무엇을 할 수 있습니까?

**예상 결과**: 기록지의 두 표가 모두 채워지고 위 세 질문의 답이 각각 한두 문장으로 적힙니다.

**확인 방법**: 오분류 원인 메모의 모든 줄에 원인과 '무엇을 고치면 맞을까'가 채워졌는지 확인합니다. 강사가 정리 시간에 모범 답안을 화면으로 보여 주면 내 답과 비교합니다.

**판단 질문**: 내 1단계 결과에서 급한 문의를 놓친 경우와 급하지 않은 문의를 잘못 넣은 경우 중 어느 쪽이 더 많았는지 먼저 적습니다. 같은 일반 지시를 써도 다른 날에는 반대 유형의 오류가 더 많을 수 있습니다. 두 경우 중 어느 쪽에서 팀원들이 목록을 믿지 않게 되는지 적습니다. 명시적 기준을 적용하면 두 유형의 오류가 모두 줄어드는 이유도 적습니다.

## 결과 확인

- [ ] `results/round-1.json`, `round-2.json`, `round-3.json`이 있고 각각 문의 20건이 들어 있습니다.
- [ ] 정답표와 미리 만든 결과를 작업 폴더 밖의 `cca-lab/keys`에 두고 채점은 둘째 창에서만 했습니다.
- [ ] 세 단계의 결과와 미리 만든 결과 두 개에 대해 urgency와 category가 각각 얼마나 일치하는지 일치율 표에 적었습니다.
- [ ] 3단계의 urgency 일치율은 1단계보다 높았고 새로 맞힌 문의마다 근거가 된 조건 번호를 적었습니다.
- [ ] 4단계에서 바뀐 문의마다(내 결과에서 바뀐 문의가 없으면 미리 만든 결과에서) 근거가 된 예시 번호를 적었습니다.
- [ ] 오분류 원인 메모의 모든 줄에 원인이 '기준의 부재', '기준의 모호함', '예시의 부족', '그 밖' 가운데 하나로 적혀 있습니다.
- [ ] 5단계의 세 질문에 답했습니다.

정답표 해설과 판단 질문의 모범 답안은 실습이 끝난 뒤 정리 시간에 강사가 보여 줍니다. 내 결과의 일치율이 리허설 값과 같을 필요는 없으며 위 점검 항목을 만족하면 됩니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 폴더 신뢰 확인 화면에서 Enter를 눌렀더니 Claude Code가 종료되었습니다. | 처음 선택된 항목이 `No, exit`이기 때문입니다. `claude --permission-mode default`로 다시 시작하고 `↓`로 `Yes, I trust this folder`를 고릅니다. |
| 승인 질문 없이 진행되거나 `Blocked by auto mode`가 나옵니다. | 상태 표시줄에 `auto mode on`이 표시됩니다. `manual mode on`이 나올 때까지 `Shift+Tab`을 누르고 같은 프롬프트를 다시 입력합니다. |
| Claude가 `scripts/process_ticket.py`를 실행하거나 `docs/policies/`를 읽으려고 합니다. | 프롬프트의 작업 규칙을 따르지 않은 것입니다. 승인 질문에서 `No`를 고르고 "프롬프트의 작업 규칙대로 파일만 읽고 결과 파일 하나만 써 줘."라고 입력합니다. 이미 읽었다면 `/clear` 후 같은 프롬프트를 다시 입력합니다. |
| 채점 출력이 `결과 파일을 JSON으로 읽을 수 없습니다`로 끝납니다. | Claude가 JSON 앞뒤에 설명 문장을 넣었을 수 있습니다. 첫째 창에서 "results/round-1.json에는 JSON 배열만 남기고 다른 문장은 지워 줘."라고 입력하고 편집 승인 질문에서 `1. Yes`를 고른 뒤 다시 채점합니다. |
| 채점 출력에 `[결과 파일에 없는 문의]`가 나옵니다. | Claude가 20건을 다 적지 않았습니다. 첫째 창에서 "빠진 문의를 같은 기준으로 분류해서 같은 파일에 더해 줘."라고 입력합니다. |
| 파일을 옮기는 명령이 `No such file or directory`나 `Cannot find path`로 끝납니다. | 파일이 다른 폴더에 저장되었거나 이름이 다릅니다. 같은 파일을 두 번 받으면 `triage-key (1).json`처럼 이름이 바뀝니다. Finder(Windows는 파일 탐색기)에서 파일을 찾아 `cca-lab/keys`로 끌어다 놓고 안내서에 나온 이름으로 바꿉니다. 이름 끝에 `.txt`가 붙지 않았는지도 확인합니다. |
| 둘째 창에서 `파일을 찾을 수 없습니다: ../keys/triage-key.json`이 나옵니다. | 정답표가 `cca-lab/keys`에 없거나 둘째 창이 작업 폴더에 있지 않습니다. 둘째 창에서 macOS `pwd`, Windows `Get-Location`을 입력해서 끝이 `lab-5-1`인지 확인하고, 아니면 2단계의 이동 명령을 다시 입력합니다. |
| 2단계 이후 Claude가 정답표의 내용을 아는 것처럼 답합니다. | 정답표를 작업 폴더 안에 두었거나 첫째 창에서 `!`로 채점했습니다. 정답표를 `cca-lab/keys`로 옮기고 `/clear` 후 그 단계를 다시 합니다. |
| 1단계에서 urgency가 이미 20/20입니다. | 일반 지시로도 우연히 모두 맞은 경우입니다. 그대로 기록하고 강사에게 알린 뒤 제작자가 2026-12-03에 실행한 1단계 결과를 받습니다. 이 결과를 2단계의 채점 명령으로 채점한 뒤 2단계의 판단 질문에 답합니다. |
| 4단계의 결과가 3단계와 같습니다. | `/clear`를 하지 않아 3단계의 대화가 남았거나 Claude가 예시 파일을 읽지 않았을 수 있습니다. 화면에 `Read 3 files`가 보였는지 확인하고 `/clear` 후 다시 입력합니다. 3단계에서 이미 모두 맞았다면 바뀌지 않는 것이 정상이며 예시를 넣으면 무엇이 달라지는지는 미리 만든 결과로 봅니다. |
| 내 결과가 리허설 기록과 많이 다릅니다. | 수업에서는 사용자 설정(`~/.claude/`)도 함께 불러오므로 개인 CLAUDE.md나 사용자 범위의 MCP 서버가 결과에 영향을 줄 수 있습니다. 강사에게 알리고 그대로 기록합니다. |
| Windows에서 `python3`를 찾을 수 없다는 오류가 납니다. | `python3` 대신 `py -3`을 씁니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05에 다시 진행한 리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고의 일부가 영어로 나왔습니다. 응답의 언어만 달라진 것이므로 단계를 다시 실행하지 않습니다. 답변이 끝나면 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 요청은 파일을 변경하지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code를 실행할 수 없으면 강사에게 알립니다. 그러면 제작자가 2026-12-03에 실행한 1·3·4단계의 결과 파일 세 개(`round-1.json`, `round-2.json`, `round-3.json`)와 정답표를 강사가 나누어 줍니다. 결과 파일은 작업 폴더의 `results/`에, 정답표는 `cca-lab/keys`에 넣고 아래 과제를 합니다. 채점 도구는 Claude Code 없이 실행됩니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. 세 결과 파일을 2~4단계의 채점 명령으로 채점하고 일치율 표를 채웁니다.
2. `round-1.json`에서 누락된 문의의 `reason`을 읽고 각 문의가 `triage-criteria.md`의 어느 조건에 해당하는지 적습니다.
3. `round-2.json`에서 category가 틀린 문의를 찾고 `triage-examples.md`의 어느 예시를 보면 그 판단이 달라지는지 적습니다.
4. `round-3.json`의 `reason` 가운데 예시의 이유와 닮은 문장을 두 개 찾아 옮겨 적습니다.
5. 5단계의 세 질문에 답합니다.

## 심화 과제

예시가 어떤 오류와 관련되는지 확인합니다. `triage-examples.md`를 다른 이름으로 복사한 뒤 예시 X-1만 지운 파일을 만들고, 4단계의 프롬프트에서 예시 파일 이름만 바꿔 `results/round-4.json`으로 다시 분류합니다. 채점 결과에서 다시 틀린 문의가 X-1이 다루는 유형에 몰리는지 확인합니다. 이어서 X-1의 판단 이유에서 규칙에 해당하는 부분을 `triage-criteria.md`의 category 표 아래에 한 문장으로 옮긴 사본을 만들고, 예시 없이 기준만으로 같은 결과가 나오는지 비교합니다. 규칙으로 옮길 수 있는 판단과 예시로만 전달되는 판단이 어떻게 다른지 한 단락으로 정리합니다. 이 과제는 제작 과정에서 실행해서 확인하지 않았습니다.
