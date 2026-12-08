# 실습 2-1. 팀 공용 Claude Code 설정 구성하기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 3.1, 3.2, 3.3 |
| 실습 방식 | A |
| 예상 소요 시간 | 45분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 판단 기록지(종이나 메모장) |
| 결과물 | 프로젝트 CLAUDE.md, 경로별 규칙 파일 2개, 프로젝트 명령 1개, skill 1개, 설정 계층 진단 메모 |

## 목표

이 실습에서는 다온상점 고객지원팀이 저장소에 팀 규칙을 처음 도입하는 상황을 다룹니다. 지금까지는 팀원마다 Claude Code에 규칙을 따로 설명해 왔기 때문에 같은 저장소에서도 사람마다 결과가 달랐습니다. 실습을 마치면 다음을 할 수 있습니다.

1. 규칙 하나하나를 사용자, 프로젝트, 로컬, 경로별 규칙 가운데 어느 수준에 둘지 판단하고 그 근거를 말할 수 있습니다.
2. Claude Code에 프로젝트 CLAUDE.md를 만들게 하고 정책 문서를 `@경로` 가져오기로 연결한 뒤, 지시가 실제로 반영되는지 확인할 수 있습니다.
3. 특정 경로의 파일을 다룰 때만 적용되는 규칙을 `paths` glob 패턴으로 정의하고 해당 파일을 다룰 때와 다루지 않을 때 무엇이 달라지는지 확인할 수 있습니다.
4. 팀이 함께 쓰는 프로젝트 명령과 skill을 만들고 skill에 `context: fork`와 `allowed-tools`를 설정하는 이유를 설명할 수 있습니다.
5. "한 사람에게만 규칙이 적용되지 않는다"는 문제의 원인을 설정 계층에서 찾을 수 있습니다.

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 2026-12-03 재리허설에서 Claude의 응답을 기다린 시간이며 승인 질문을 읽고 답하는 시간은 들어 있지 않습니다. 나머지 시간은 프롬프트를 붙여 넣고, 화면과 승인 질문을 읽고, 판단 기록지를 쓰는 데 씁니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(리허설 실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 테스트, Claude Code 시작과 권한 모드 확인, 기록지 준비) | 5분 | 수 초 |
| 1단계 | 5분 | 약 20초 |
| 2단계 | 7분 | 약 1분(다시 시작 포함) |
| 3단계 | 9분 | 약 1분 50초(규칙 파일 만들기와 프롬프트 3개) |
| 4단계 | 6분 | 약 1분 |
| 5단계 | 9분 | 약 1분 30초 |
| 6단계 | 4분 | 약 40초(재질문 포함) |

### 실습 폴더 만들기

강사가 나눠 준 과정 자료 묶음을 홈 폴더 아래의 `cca-f` 폴더에 압축을 풀었다고 가정합니다. 다른 위치에 풀었다면 아래 명령에서 `~/cca-f`(Windows는 `$HOME\cca-f`) 부분을 실제 위치로 바꿉니다. 아래 명령은 실습 저장소를 작업 폴더 `lab-2-1`로 복사하고, 처음 상태를 `lab-2-1-start`라는 이름으로 한 벌 더 복사해 둔 뒤, 작업 폴더로 이동합니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-2-1
cp -R ~/cca-lab/lab-2-1 ~/cca-lab/lab-2-1-start
cd ~/cca-lab/lab-2-1
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-2-1"
Copy-Item -Recurse "$HOME\cca-lab\lab-2-1" "$HOME\cca-lab\lab-2-1-start"
Set-Location "$HOME\cca-lab\lab-2-1"
```

복사가 끝나면 아래 명령으로 테스트를 실행해서 저장소가 정상인지 확인합니다. 이 명령은 `tests/`의 테스트 45개를 실행합니다. 실습 저장소에는 일부러 넣어 둔 결함이 있으므로 마지막 줄에 `FAILED (failures=1)`이 나오는 것이 정상입니다. Windows에서 `python3`를 찾을 수 없다는 오류가 나오면 `python3` 대신 `py -3`을 입력합니다.

```
python3 -m unittest discover -s tests
```

### Claude Code 시작과 권한 모드 확인

이 실습에서는 승인 질문을 읽고 Claude가 하려는 작업을 하나씩 확인합니다. 그래서 Claude Code를 그냥 `claude`로 시작하지 않고 작업 폴더에서 아래 명령으로 시작합니다. 이 명령은 Claude Code를 manual 모드로 시작합니다. 이 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하기 전에 승인을 요청합니다. 실습 도중에 `/exit`로 끝내고 다시 시작할 때에도 매번 이 명령을 씁니다.

```
claude --permission-mode default
```

1. 이 폴더에서 처음 시작하면 `Accessing workspace:`와 `Quick safety check`로 시작하는 폴더 신뢰 확인 화면이 나옵니다. 처음 선택된 항목은 Claude Code를 끝내는 항목(`No, exit`)이므로 그대로 Enter를 누르면 Claude Code가 종료됩니다. 아래 방향키(`↓`)를 한 번 눌러 이 폴더를 신뢰하는 항목(`Yes, I trust this folder`)으로 옮긴 뒤 Enter를 누릅니다. 실수로 종료되었으면 위 명령을 다시 입력합니다.
2. 화면 맨 아래의 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. `auto mode on`, `accept edits on`, `plan mode on` 같은 다른 문구가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다. `Shift+Tab`을 누를 때마다 권한 모드가 차례로 바뀌며 Claude Code 2.1.318에서는 manual, accept edits, plan mode, auto mode의 순서로 돌아갔습니다.

상태 표시줄이 `auto mode on`인 채로 진행하면 승인 질문이 나오지 않고 2단계에서 CLAUDE.md를 만드는 작업이 `Blocked by auto mode`로 막힐 수 있습니다. 2026-12-02 리허설에서 실제로 이렇게 막혔습니다.

### 승인 질문에 답하는 방법

manual 모드에서는 Claude가 파일을 만들거나 셸 명령을 실행하기 전에 화면 아래에 승인 질문을 띄웁니다. 맨 위의 종류(예: `Create file`, `Bash command`)와 그 아래의 파일 이름이나 명령, 그리고 질문(예: `Do you want to create CLAUDE.md?`, `Do you want to proceed?`)을 읽고 번호 키를 눌러 답합니다. 셸 명령의 승인 질문에는 auto mode로 바꾸라고 권하는 `Tip:` 줄이 함께 보일 수 있지만 이 실습에서는 따르지 않습니다.

- 안내서에서 만들라고 한 파일을 만드는 작업이거나 실습 폴더 안의 파일을 읽기만 하는 명령이면 `1. Yes`를 고릅니다.
- 무엇을 하는지 알 수 없거나 실습 폴더 밖(`..`로 시작하는 경로 등)을 다루는 명령이면 `No`를 고릅니다. 거절하면 Claude의 응답이 멈추고 `What should Claude do instead?`가 나올 수 있습니다. 이때는 "실습 폴더 안의 파일만 읽어서 다시 해 줘"처럼 입력합니다.
- 이 실습에서는 모드를 바꾸는 항목(`switch to auto mode`, `switch to accept edits`가 들어간 항목)과 다시 묻지 않게 하는 항목(`don't ask again`)을 고르지 않습니다.

답이 끝나면 입력창에 회색 문장이 미리 채워져 보일 수 있습니다(예: "CLAUDE.md를 만들어서 이 관례를 팀 규칙으로 적어 줘"). 이 문장은 Claude Code가 제안하는 다음 요청입니다. 안내서의 지시가 아니므로 실행하면 안내서의 다음 단계를 건너뛸 수 있습니다. 입력창이 비어 있을 때 `Tab`이나 오른쪽 방향키(`→`)를 누르면 회색 문장이 입력창에 들어가고 이어서 Enter를 누르면 그대로 실행됩니다. 회색 문장은 실행하지 않습니다. 이 두 키를 누르지 말고 안내서의 프롬프트를 바로 붙여 넣으면 회색 문장은 사라집니다. 여러 줄로 된 프롬프트는 손으로 치지 말고 코드 블록 전체를 복사해서 한 번에 붙여 넣은 뒤 Enter를 누릅니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-02)
> 출처: [Security](https://code.claude.com/docs/en/security.md) (확인: 2026-12-02)

### 처음 상태로 되돌리기

실습 도중에 처음부터 다시 하고 싶으면 Claude Code를 `/exit`로 끝낸 뒤 아래 명령을 실행합니다. 이 명령은 작업 폴더를 지우고 보관해 둔 `lab-2-1-start`를 다시 복사합니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-2-1 && cp -R lab-2-1-start lab-2-1 && cd lab-2-1
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-2-1; Copy-Item -Recurse lab-2-1-start lab-2-1; Set-Location lab-2-1
```

### 판단 기록지

단계마다 판단 질문이 있습니다. 아래 표를 종이나 메모장에 옮겨 두고 단계마다 채웁니다. 실습을 마치면 이 기록지가 결과물이 되며 '설정 계층 진단 메모'도 여기에 들어 있습니다.

| 단계 | 판단 질문 | 내 선택 | 근거(한두 문장) |
|---|---|---|---|
| 1 | 규칙 7개를 각각 어느 수준에 둘 것인가 | | |
| 2 | 정책 문서 4개 가운데 무엇을 가져오기로 연결할 것인가 | | |
| 3 | 테스트 규칙을 `tests/CLAUDE.md`가 아니라 경로별 규칙으로 두는 이유는 무엇인가 | | |
| 4 | 문의 분류 절차를 CLAUDE.md가 아니라 명령으로 두는 이유는 무엇인가 | | |
| 5 | 저장소 요약 skill에 `context: fork`를 설정할 것인가 | | |
| 6 | 새 팀원 문제의 원인은 어느 수준의 설정에 있는가 | | |

## 단계

### 1단계. 설정이 없는 상태 확인과 규칙 배치 판단 (5분)

'시작하기 전에'에 나온 방법으로 Claude Code를 시작하고 상태 표시줄이 `⏸ manual mode on`인지 확인한 뒤, 아래 프롬프트를 입력합니다.

```
파일을 고치지 말고 답해 줘. 이 저장소에서 날짜와 금액을 어떤 형식으로 다뤄야 하는지 정한 팀 규칙이 있는지 알려 주고, 있다면 어느 파일에 적혀 있는지도 알려 줘.
```

**예상 결과**: 저장소에는 CLAUDE.md가 없으므로 Claude는 팀 규칙 파일을 찾지 못했다고 답하거나 코드와 README에서 추측한 내용을 말합니다. 추측한 내용이라면 근거로 든 파일이 코드 파일인지 확인합니다. 어떤 문장으로 답하든 "팀 규칙을 적은 파일이 있다"고 답하면 잘못된 답입니다. 답하기 전에 파일을 살펴보는 셸 명령의 승인 질문이 나올 수 있습니다. 2026-12-02 리허설에서는 실습 폴더의 상위 폴더(`..`)까지 살펴보는 명령이 나왔고 거절하자 응답이 멈췄습니다. 이때는 같은 프롬프트를 다시 붙여 넣으면 Claude가 파일 읽기 도구만으로 답합니다.

**확인 방법**:
- `/memory`를 입력합니다. `/memory`는 메모리 파일의 위치를 나열하고 고른 파일을 편집기로 여는 명령입니다. Claude Code 2.1.318의 화면에는 `Auto-memory  true`, `User instructions  Saved in ~/.claude/CLAUDE.md`, `Project instructions  Saved in ./CLAUDE.md`, `Open auto-memory folder`의 네 줄이 나왔습니다. 아직 없는 파일도 목록에 나오므로 목록에 프로젝트 CLAUDE.md가 보여도 파일이 있다는 뜻은 아닙니다. 이 실습에서는 목록만 보고 `Esc`로 닫습니다. 항목에서 Enter를 누르면 아직 없는 파일이 빈 파일로 생기므로 누르지 않습니다.
- 이어서 `/context all`을 입력합니다. `/context all`은 지금 세션의 컨텍스트에 무엇이 들어 있는지 보여 주며, 그 가운데 `Memory files · /memory` 줄 아래의 목록이 세션을 시작할 때 실제로 불러온 지시 파일입니다. 출력이 길어서 이 줄이 화면 위로 지나가면 마우스 휠이나 `PageUp`으로 올려서 찾습니다. 이 목록에 프로젝트의 CLAUDE.md가 없다는 것을 확인합니다. 불러온 지시 파일이 하나도 없으면 Memory files 줄 자체가 나오지 않으며, 이미 개인 `~/.claude/CLAUDE.md`를 쓰고 있다면 그 파일만 보일 수 있습니다.

**판단 질문**: 팀이 정한 아래 규칙 7개를 각각 어느 수준에 둘지 정하고 기록지에 적습니다. 수준은 사용자(`~/.claude/CLAUDE.md`, 내 모든 프로젝트에 적용), 프로젝트(저장소의 `CLAUDE.md`, 팀 전체가 공유), 로컬(`CLAUDE.local.md`, 이 저장소에서 나에게만 적용), 경로별 규칙(`.claude/rules/`, 특정 경로의 파일을 다룰 때만 적용) 가운데 하나입니다.

1. 날짜는 ISO 8601(`YYYY-MM-DD`)로 출력합니다.
2. 금액은 원 단위 정수로 다룹니다.
3. 환불과 관련된 부분은 정책 문서의 조항을 확인한 뒤에 고칩니다.
4. `src/api/`의 함수에서 쓰는 정책의 숫자는 모듈 맨 위에 상수로 둡니다.
5. 테스트에는 한국어 docstring과 정책 조항을 적습니다.
6. 나는 답변을 짧게 받고 싶습니다.
7. 내 컴퓨터에서만 쓰는 임시 출력 폴더는 `~/scratch/daon`입니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-02)
> 출처: [Security](https://code.claude.com/docs/en/security.md) (확인: 2026-12-02)

### 2단계. 프로젝트 CLAUDE.md 만들기와 정책 문서 가져오기 (7분)

프로젝트 CLAUDE.md는 저장소 맨 위에 두는 지시 파일입니다. 팀원이 이 저장소에서 Claude Code를 시작할 때마다 해당 세션에 이 파일을 불러옵니다. 가져오기(`@경로`)는 CLAUDE.md 안에 다른 파일의 경로를 `@`와 함께 적는 문법이며 이렇게 적으면 그 파일의 내용도 함께 불러옵니다. 아래 프롬프트를 입력합니다.

```
이 저장소의 맨 위에 팀 공용 프로젝트 CLAUDE.md를 만들어 줘. 아래 조건을 지켜 줘.
1. 저장소 개요(src/api/, src/extraction/, src/common/의 역할을 한 줄씩)와 테스트 실행 명령을 적는다.
2. 팀 규칙으로 다음을 번호 목록으로 적는다. 날짜는 ISO 8601(YYYY-MM-DD)로 출력하고 src/common/dates.py의 format_date를 쓴다. 금액은 원 단위 정수로 다룬다. 환불 관련 코드나 안내문을 바꾸기 전에 환불 정책의 조항을 확인하고 조항 번호를 적는다. 고객 전화번호와 이메일은 개인정보 취급 지침에 따라 가린다. 정책 문서는 사람의 승인 없이 고치지 않는다. 코드를 바꾼 뒤에는 테스트를 실행하고 결과를 보고한다.
3. docs/policies/refund-policy.md와 docs/policies/privacy.md는 @경로 가져오기로 연결한다. 가져오기 줄은 백틱으로 감싸지 않는다.
4. docs/policies/shipping-policy.md와 docs/policies/escalation.md는 가져오지 말고, 필요할 때 직접 읽으라는 안내만 적는다.
5. 개인 취향은 적지 않고, 전체를 40줄 이내로 쓴다.
```

`Do you want to create CLAUDE.md?`라는 승인 질문이 나오면 아래에 보이는 내용을 훑어보고 `1. Yes`를 고릅니다. 파일이 생기면 `/exit`로 Claude Code를 끝내고 `claude --permission-mode default`로 다시 시작합니다. CLAUDE.md는 세션을 시작할 때 불러오므로 새 세션에서 확인해야 결과가 분명합니다. 새 세션에서 아래 프롬프트를 입력합니다.

```
파일을 읽거나 명령을 실행하지 말고, 지금 지침으로 이미 알고 있는 내용만으로 답해 줘. (1) 환불 신청 기간은 며칠이고 날짜를 어떻게 세는가, 근거 문서와 조항 번호 (2) 날짜를 출력하는 팀 규칙 (3) 배송 지연 처리 기준의 구체적인 내용(모르면 모른다고) (4) 받은 지시 가운데 답변 마지막 줄에 '[규칙: ...]' 표시를 붙이라는 지시가 있는지(있으면 그 표시 그대로, 없으면 없음)
```

**예상 결과**: 저장소 맨 위에 `CLAUDE.md`가 생깁니다. 파일에는 저장소 개요와 번호가 붙은 팀 규칙이 들어 있고 `@docs/policies/refund-policy.md`와 `@docs/policies/privacy.md`는 각각 한 줄씩 들어 있습니다. 확인 프롬프트의 답변에는 다음 네 가지가 들어 있어야 합니다. (1)에서는 기간이 14일이고 배송 완료일 다음 날을 1일째로 센다고 답하며 `refund-policy.md`의 1절(환불 신청 기간)을 근거로 듭니다. 답에서는 이 근거를 '1조 1항'이나 '1.2'처럼 적을 수도 있습니다. (2)는 `YYYY-MM-DD`와 `format_date`를 말합니다. (3)은 모른다고 답하거나 문서를 읽어야 한다고 답합니다. (4)는 '없음'입니다.

**확인 방법**:
- `CLAUDE.md`를 메모장이나 TextEdit로 열어서 가져오기 두 줄이 백틱(`` ` ``) 없이 적혀 있는지 봅니다. `` `@docs/...` ``처럼 백틱으로 감싸면 가져오기가 되지 않고 일반 글자로 남습니다.
- (1)의 답에 정책 문서에서 날짜를 세는 방법(다음 날이 1일째)이 나오면 파일을 열지 않고도 가져온 정책 문서의 내용이 세션에 들어 있다는 뜻입니다.
- (3)에서 배송 기준을 구체적으로 말하면 가져오지 않기로 한 문서까지 연결된 것이므로 CLAUDE.md를 다시 확인합니다.
- `/context all`의 Memory files 목록에 `CLAUDE.md`, `docs/policies/refund-policy.md`, `docs/policies/privacy.md`의 세 파일이 나타나는지 확인합니다. 2026-12-02 리허설에서는 세 파일의 토큰 수가 합계 약 2.2k로 표시되었습니다.

**판단 질문**: 정책 문서 4개를 모두 가져오기로 연결하지 않은 이유를 기록지에 적습니다. 세션을 시작할 때마다 가져온 파일을 CLAUDE.md와 함께 불러오므로 파일을 나누어도 컨텍스트 사용량은 줄지 않는다는 점을 근거로 듭니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)

### 3단계. 경로별 규칙 파일 2개 만들기 (9분)

`.claude/rules/` 폴더에는 규칙 파일을 둡니다. 그 가운데 맨 위의 설정 항목(frontmatter)에 `paths`를 적은 파일이 경로별 규칙입니다. `paths`에는 `src/api/**/*`처럼 별표로 여러 경로를 한 번에 가리키는 glob 패턴을 적습니다. Claude가 패턴과 일치하는 파일을 읽거나 고칠 때 그 규칙을 불러옵니다. 아래 프롬프트를 입력합니다.

```
.claude/rules/ 폴더에 경로별 규칙 파일 두 개를 만들어 줘. 두 파일 모두 frontmatter에는 paths만 적어 줘.
1. api-policy.md: paths는 "src/api/**/*" 하나. 내용은 다음 네 가지와 확인용 한 가지다. 정책의 조건이나 숫자를 바꾸기 전에 정책 조항을 찾아 조항 번호를 답변에 적는다. 정책의 숫자는 모듈 맨 위의 상수로 두고 주석에 조항 번호를 적는다. data/의 JSON 파일은 src/api/store.py의 함수로만 읽는다. 처리할 수 없는 요청은 None을 돌려주지 말고 그 모듈의 예외로 알린다. 확인용: 이 경로의 파일을 읽거나 고친 답변의 마지막 줄에 [규칙: api-policy]라고 적는다.
2. testing.md: paths는 "tests/**/*.py"와 "**/test_*.py" 두 개. 내용은 다음 네 가지와 확인용 한 가지다. 테스트는 unittest로만 작성한다. 테스트마다 한국어 docstring을 달고 정책에서 온 기준이면 문서와 조항 번호를 적는다. 실패하는 테스트를 통과시키려고 기대값을 바꾸지 않는다. 날짜는 ISO 형식 문자열로, 금액은 정수로 적는다. 확인용: 테스트 파일을 읽거나 고친 답변의 마지막 줄에 [규칙: testing]이라고 적는다.
```

붙여 넣은 프롬프트가 화면에 다시 표시될 때 `**`가 굵은 글씨 표시로 바뀌어 `"tests//*.py"`처럼 별표가 빠져 보일 수 있습니다. 화면에만 그렇게 보일 뿐 Claude에게는 원래 글자가 그대로 전달되므로 결과는 만들어진 파일을 열어서 확인합니다. 파일을 만드는 승인 질문이 나오면 `1. Yes`를 고릅니다. 질문은 파일마다 나오거나 첫 파일에서만 나올 수 있습니다. 2026-12-02 리허설에서는 첫 파일에서만 질문이 나왔고 2026-12-03 재리허설에서는 두 파일에서 모두 질문이 나왔습니다.

파일이 만들어지면 `/exit`로 끝내고 `claude --permission-mode default`로 다시 시작합니다. 새 세션에서 아래 세 프롬프트를 이 순서대로 하나씩 입력하고 답변의 마지막 줄을 기록합니다. 규칙은 한 번 불러오면 그 세션에 계속 남으므로 순서를 바꾸지 않습니다.

```
README.md를 읽고 이 저장소의 목적을 두 문장으로 요약해 줘. 다른 파일은 읽지 마.
```

```
src/api/refunds.py를 읽고 validate_refund_amount 함수가 무엇을 검사하는지 세 줄 이내로 설명해 줘. 다른 파일은 읽지 마.
```

```
tests/test_refunds.py를 읽고 test_refund_allowed_on_last_day가 무엇을 확인하는 테스트인지 두 줄로 설명해 줘. 다른 파일은 읽지 마.
```

**예상 결과**: `.claude/rules/api-policy.md`와 `.claude/rules/testing.md`가 생기고, 두 파일 모두 첫 줄이 `---`이며 그다음에 `paths:`와 따옴표로 감싼 패턴이 있습니다. 세 답변은 다음과 같아야 합니다.

| 프롬프트 | 읽은 파일 | 파일을 읽은 도구 줄 아래의 표시 | 마지막 줄 |
|---|---|---|---|
| 첫째 | `README.md` | 없음 | 표시 없음 |
| 둘째 | `src/api/refunds.py` | `Loaded .claude/rules/api-policy.md` | `[규칙: api-policy]` |
| 셋째 | `tests/test_refunds.py` | `Loaded .claude/rules/testing.md` | `[규칙: testing]` |

둘째 답변에 300,000원 한도를 검사하지 않는다는 내용이 함께 나올 수 있습니다. 이 결함은 4회차에서 다루므로 지금은 기록만 합니다.

**확인 방법**:
- 첫째 답변에 표시가 붙으면 규칙 파일에 `paths`가 빠졌거나 frontmatter가 깨졌습니다. `paths`가 없는 규칙 파일은 세션을 시작할 때 항상 불러옵니다. 파일을 열어서 첫 줄이 `---`인지, `paths:` 아래 줄이 `  - "src/api/**/*"`처럼 들여쓰기되어 있는지 확인합니다.
- 경로별 규칙을 불러왔는지는 대화 화면에서 확인합니다. 둘째와 셋째 답변에서 파일을 읽은 도구 줄 바로 아래에 `⎿  Loaded .claude/rules/api-policy.md`나 `⎿  Loaded .claude/rules/testing.md`가 나타나면 그때 해당 규칙을 불러온 것입니다. 첫째 답변에는 이 줄이 없어야 합니다.
- 둘째 답변 뒤에 `/context all`을 입력하면 Memory files 목록에는 2단계와 같은 세 파일이 그대로 나오고 Messages(대화 기록) 값만 늘어납니다. 경로별 규칙은 불러온 뒤에도 Memory files 목록에 나타나지 않으므로 목록이 바뀌지 않아도 정상입니다. Claude Code 2.1.318에서 이렇게 동작하는 것을 확인했습니다.
- 확인용 표시 줄은 규칙이 적용되었는지 눈으로 확인하려고 넣었습니다. 실습이 끝난 뒤 팀에서 실제로 쓸 때는 지워도 됩니다.

**판단 질문**: 테스트 규칙을 `tests/CLAUDE.md`(하위 폴더의 CLAUDE.md)에 두지 않고 경로별 규칙으로 둔 이유를 기록지에 적습니다. 테스트 파일이 `tests/` 밖, 예를 들어 `src/` 아래에 `test_*.py`로 생기는 경우를 생각해 봅시다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)
> 출처: [Explore the context window](https://code.claude.com/docs/en/context-window.md) (확인: 2026-12-02)

### 4단계. 문의를 분류하는 프로젝트 명령 만들기 (6분)

프로젝트 명령은 `.claude/commands/` 폴더에 Markdown 파일로 만들어 두고 파일 이름을 써서 `/이름`으로 명령을 호출합니다. 현행 Claude Code에서는 명령이 skill에 합쳐졌고 기존 형식의 명령 파일도 계속 동작합니다. 같은 이름의 skill과 명령이 있으면 skill이 우선합니다. 아래 프롬프트를 입력합니다.

```
.claude/commands/classify-ticket.md에 프로젝트 명령을 만들어 줘. /classify-ticket T-012처럼 문의 번호를 받아서 분류하는 명령이야.
- frontmatter: description(한 줄 설명), argument-hint는 "[문의 번호, 예: T-012]", disable-model-invocation: true, allowed-tools는 Read Grep Bash(python3 scripts/process_ticket.py *)
- 본문: $ARGUMENTS 문의를 python3 scripts/process_ticket.py로 확인하고, docs/policies/escalation.md의 E1~E5에 해당하는지 하나씩 확인하고, 요청이 여러 개면 요청마다 나눠 분류한다. 답은 항목(문의 번호, 요청, 분류, 스크립트 분류와 같은가, 에스컬레이션, 근거 문서)과 내용으로 된 표로만 한다. 파일은 고치지 않는다.
```

파일을 만드는 승인 질문에는 `1. Yes`를 고릅니다. Claude가 요청에 없던 내용(예: 전화번호와 이메일을 가리는 줄)을 덧붙였다고 알릴 수 있으므로 만들어진 파일을 열어 네 항목과 `$ARGUMENTS`가 있는지 확인합니다. 파일이 생기면 `/exit`로 끝내고 `claude --permission-mode default`로 다시 시작한 뒤 아래 명령을 입력합니다.

```
/classify-ticket T-012
```

**예상 결과**: `.claude/commands/classify-ticket.md`가 생기고, frontmatter에 프롬프트에서 지정한 네 항목이 있으며, 본문에 `$ARGUMENTS`가 들어 있습니다. `/`를 입력하면 목록에 설명과 `(project)` 표시가 붙은 `/classify-ticket`이 보입니다. 목록에는 몇 개만 보이므로 `/clas`까지 입력하면 찾기 쉽습니다. 결과는 표 하나로 나오거나 요청마다 표 하나씩 나오며 T-012의 결과는 다음 조건을 충족해야 합니다.
- 요청이 두 개(전기밥솥 환불 진행 상황, 무선 마우스 미수령)로 나뉩니다.
- 두 요청은 각각 환불과 배송으로 분류됩니다.
- 무선 마우스 미수령 요청의 분류는 스크립트 분류(문의 전체를 환불 하나로 분류)와 다르다고 표시됩니다. 표의 문구는 만들어진 명령 파일에 따라 '다름'이나 '아니요(스크립트 분류: 환불)'처럼 나옵니다. 전기밥솥 요청은 '같음'이나 '예'로 표시될 수 있습니다.
- 무선 마우스 미수령에 E5(배송 완료로 표시되었지만 받지 못함)가 붙고 근거 문서로 `escalation.md`가 나옵니다.
- 전기밥솥 요청에 E2(환불 금액 300,000원 초과)가 붙을 수 있습니다. 밥솥 금액이 389,000원이므로 이렇게 판단해도 맞습니다.

**확인 방법**: `python3 scripts/process_ticket.py T-012`의 출력과 `docs/policies/escalation.md`의 표를 기준으로 결과 표의 각 칸을 확인합니다. 명령 파일의 `$ARGUMENTS`는 명령 뒤에 입력한 `T-012`로 바뀌어 전달됩니다. 스크립트를 실행하는 명령이 `allowed-tools`에 적은 규칙과 일치하므로 승인 질문 없이 실행되면 정상입니다. Windows에서 Claude Code가 PowerShell로 명령을 실행하는 환경이면 `allowed-tools`에 적은 실행 규칙이 맞지 않아 승인 질문이 나올 수 있으며 이때는 내용을 확인하고 승인하면 됩니다.

**판단 질문**: 이 분류 절차를 CLAUDE.md에 적지 않고 명령으로 만든 이유와 `disable-model-invocation: true`를 넣은 이유를 기록지에 적습니다. 이 설정이 없으면 Claude가 대화 내용을 보고 스스로 이 명령을 불러 쓸 수 있습니다.

> 출처: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) (확인: 2026-12-02)

### 5단계. 저장소 구조를 요약하는 skill 만들기 (9분)

skill은 특정 작업의 지시와 절차를 `.claude/skills/<이름>/SKILL.md`에 묶어 둔 것입니다. 부를 때만 불러온다는 점에서 매번 불러오는 CLAUDE.md와 다릅니다. `context: fork`를 설정하면 skill이 subagent(별도 컨텍스트에서 일하고 결과만 돌려주는 하위 에이전트)에서 실행되고 `agent`로 그 subagent의 종류를 정합니다. 아래 프롬프트를 입력하고 파일을 만드는 승인 질문에는 `1. Yes`를 고릅니다.

```
.claude/skills/repo-overview/SKILL.md에 skill을 만들어 줘.
- frontmatter: name은 repo-overview, description은 "저장소의 디렉터리 구조와 각 부분의 역할, 테스트와 정책 문서의 위치를 30줄 이내로 요약합니다. 새 팀원이 저장소를 처음 볼 때 사용합니다.", context: fork, agent: Explore, background: false, allowed-tools는 Read Grep Glob
- 본문: 파일은 고치지 않는다. 최상위 디렉터리와 src/ 아래 디렉터리의 역할을 각 파일 맨 위의 설명을 근거로 한 줄씩 적는다. scripts/의 스크립트가 각각 어떤 모듈의 함수를 부르는지, tests/의 파일이 각각 어떤 모듈을 검사하는지, docs/policies/의 문서가 각각 무엇을 다루는지 적는다. 결과는 "저장소 요약, 디렉터리, 스크립트와 호출하는 모듈, 테스트, 정책 문서"의 다섯 소제목으로 30줄 이내로 돌려준다.
```

파일이 만들어지면 아래 명령을 입력합니다. `/reload-skills`는 세션 도중에 새로 만들거나 고친 skill을 다시 읽어 들이는 명령입니다. 세션을 시작할 때 `.claude/skills/` 폴더가 없었다면 그 폴더에 만든 skill은 이 명령을 실행하기 전까지 `/` 목록에 나타나지 않을 수 있습니다. 2026-12-02 리허설에서는 `Reloaded skills: 19 skills available (1 added).`가 나온 뒤에야 목록에 `/repo-overview`가 `(project)` 표시와 함께 보였습니다. 숫자는 계정에 따라 다르며 `(1 added)`가 보이면 됩니다.

```
/reload-skills
```

다음으로 `/context`를 입력해서 지금의 Messages(대화 기록) 값을 기록지 옆에 적어 둡니다. `/context`는 컨텍스트 사용량을 항목별로 보여 주는 명령입니다. 그다음 skill을 실행합니다.

```
/repo-overview
```

결과가 나오면 다시 `/context`를 입력해서 Messages 값을 적습니다. 이어서 같은 세션에서 skill을 쓰지 않고 같은 일을 직접 시켜 봅니다. 작업이 끝나면 `/context`를 한 번 더 입력해서 Messages 값을 적습니다.

```
skill을 쓰지 말고 직접 파일을 읽어서, 저장소의 디렉터리 구조와 각 부분의 역할, 테스트와 정책 문서의 위치를 30줄 이내로 요약해 줘.
```

**예상 결과**: `.claude/skills/repo-overview/SKILL.md`가 생기고, frontmatter에 `context: fork`, `agent: Explore`, `background: false`, `allowed-tools`가 있습니다. `/repo-overview`를 실행하는 동안에는 명령 줄 아래에 subagent가 실행하는 셸 명령 줄이 `Running…`으로 잠깐씩 보입니다. 실행이 끝나면 `/repo-overview` 줄 바로 아래(`⎿`)에 소제목이 다섯 개인 요약 하나만 남습니다. 요약에는 `src/api/`, `src/extraction/`, `src/common/`의 역할, 스크립트 3개와 호출 모듈, 테스트 파일 6개, 정책 문서 4개가 들어 있어야 합니다. 직접 요청하면 Claude가 메인 대화에서 파일을 읽고 그 과정이 화면에 `Ran 1 shell command`처럼 짧게 접혀 보일 수 있습니다.

**확인 방법**:
- 세 번 적은 Messages 값을 바탕으로 두 실행에서 메인 대화의 컨텍스트가 각각 얼마나 늘었는지 계산해서 기록합니다. 도구 호출 줄은 화면에서 접혀 보일 수 있으므로 줄 수를 비교 기준으로 쓰지 않습니다. 2026-12-02 리허설에서는 직접 요청했을 때 Messages가 약 16.1k 토큰 늘었습니다. 2026-12-03 재리허설에서는 Messages 값이 차례로 17.5k, 21.9k, 38.2k 토큰이었습니다. `/repo-overview`를 실행했을 때는 약 4.4k 토큰, 직접 요청했을 때는 약 16.3k 토큰이 늘었습니다.
- `background: false`는 결과를 이 턴 안에서 기다리게 하는 설정입니다. 현행 Claude Code에서는 `context: fork`를 설정하면 기본적으로 백그라운드에서 실행되므로 이 줄이 없으면 다른 작업을 하는 사이에 결과가 나중에 도착합니다. 실습에서는 비교를 쉽게 하려고 이 줄을 넣었습니다.
- `agent: Explore`로 실행된 subagent는 CLAUDE.md를 미리 받지 않고 시작합니다. 그러나 탐색하면서 파일을 읽으면 그 경로의 규칙을 불러올 수 있고 CLAUDE.md 파일 자체를 읽을 수도 있습니다. 2026-12-02 리허설에서도 요약에서 'CLAUDE.md 첫 문단'을 근거로 들었고, 테스트 파일을 읽은 뒤라 마지막 줄에 `[규칙: testing]`이 붙었습니다. 이런 표시가 붙어도 정상입니다. 다만 Explore가 팀 규칙을 반드시 받는 것은 아니므로 이 skill에서 반드시 지켜야 할 조건은 SKILL.md 본문에 직접 적습니다.
- 실행 중에 subagent의 셸 명령(Bash)을 승인하라는 질문이 나올 수 있습니다. `allowed-tools`에 적지 않은 도구는 평소처럼 승인 질문을 거치기 때문입니다. 명령이 파일을 읽기만 하는지 확인하고 승인할지 정합니다. 거절해도 subagent는 다른 방법으로 요약을 마칩니다.

**판단 질문**: 이 skill에 `context: fork`를 설정할지 정하고 근거를 기록지에 적습니다. 그리고 "`allowed-tools`에 Read, Grep, Glob만 적었으니 이 skill은 다른 도구를 쓸 수 없다"는 말이 맞는지 판단해서 적습니다. `allowed-tools`는 승인 질문 없이 쓸 수 있는 도구를 정하는 설정이고 도구를 쓰지 못하게 막는 설정은 `disallowed-tools`입니다. Explore subagent에는 파일을 고치는 Edit와 Write 도구가 없고, 셸 명령(Bash)은 `allowed-tools`에 없으므로 평소처럼 권한 확인을 거칩니다. 그래서 이 skill에서는 파일이 바뀌지 않습니다.

> 출처: [Extend Claude with skills](https://code.claude.com/docs/en/skills.md) (확인: 2026-12-02)
> 출처: [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md) (확인: 2026-12-02)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-02)

### 6단계. 새 팀원에게만 규칙이 적용되지 않는 원인 진단 (4분)

강사가 제시하는 사례는 다음과 같습니다. 기존 팀원 세 명의 Claude Code는 날짜를 `2026-11-20`처럼 출력하는데, 이번 주에 합류한 새 팀원의 Claude Code만 `11/20/2026`처럼 출력합니다. 기존 팀원들은 6개월 전에 각자 자기 컴퓨터의 `~/.claude/CLAUDE.md`에 "날짜는 YYYY-MM-DD로 쓴다"를 적어 두었고 그때 저장소에는 CLAUDE.md가 없었습니다. 아래 프롬프트를 입력합니다.

```
파일은 고치지 말고 진단만 해 줘. 상황: 기존 팀원 세 명의 Claude Code는 날짜를 YYYY-MM-DD로 출력하는데, 이번 주에 합류한 새 팀원의 Claude Code만 11/20/2026처럼 출력한다. 기존 팀원들은 6개월 전에 각자 ~/.claude/CLAUDE.md에 "날짜는 YYYY-MM-DD로 쓴다"를 적어 두었고, 그때 저장소에는 CLAUDE.md가 없었다. 새 팀원은 저장소를 받은 뒤 개인 설정을 하지 않았다. (1) 원인은 어느 수준의 설정에 있는가 (2) 오늘 만든 이 저장소의 CLAUDE.md가 이 문제를 어떻게 해결하는가 (3) 기존 팀원들의 사용자 수준 설정은 어떻게 정리해야 하는가 (4) 새 팀원이 /memory와 /context all로 무엇을 확인하면 되는가를 각각 두세 문장으로 답해 줘.
```

**예상 결과**: 답에 다음 내용이 들어 있어야 합니다. (1) 규칙이 각자의 사용자 수준 CLAUDE.md에만 있어서 저장소와 함께 공유되지 않았습니다. (2) 프로젝트 CLAUDE.md는 저장소에 들어 있으므로 저장소를 받은 모든 팀원의 세션에서 이 파일을 불러옵니다. (3) 같은 규칙이 사용자 수준과 프로젝트 수준에 함께 있으면 한쪽 규칙으로 다른 쪽을 덮어쓰지 않고 두 규칙을 이어 붙입니다. 따라서 사용자 수준의 팀 규칙은 지우고 개인 취향만 남기는 것이 좋습니다. 두 수준의 내용이 서로 다르면 Claude가 어느 쪽을 따를지 보장되지 않습니다. (4) `/memory`로 사용자와 프로젝트 수준 파일의 위치를 확인하고 `/context all`의 Memory files 목록에 프로젝트 CLAUDE.md가 있는지 확인합니다.

**확인 방법**: 답변에 위 네 가지가 모두 들어 있는지 확인합니다. (3)에서 두 수준이 어떻게 합쳐지는지가 빠졌으면 "(3)에서 두 수준에 같은 규칙이 있으면 어떻게 합쳐지는지 다시 답해 줘"처럼 다시 묻습니다. 원인을 "새 팀원의 Claude Code 버전" 같은 다른 곳에서 찾으면 상황 설명에 나온 규칙의 위치를 짚어 다시 묻습니다.

이어서 (4)의 답을 직접 검증하는 확인 과제를 합니다. Claude의 답이 언제나 맞는 것은 아니며, 2026-12-02 리허설과 2026-12-03 재리허설에서는 다시 물어도 (4)에서 `/memory`를 '지금 세션에 불러온 메모리 파일의 목록'이라고 설명했습니다. 이 설명은 틀렸습니다. 아래 순서로 답의 틀린 부분을 찾아 기록지에 적습니다.

1. Claude의 답에서 `/memory`와 `/context all`이 각각 무엇을 보여 준다고 했는지 옮겨 적습니다.
2. 1단계에서 본 화면과 비교합니다. 1단계에서는 아직 프로젝트 CLAUDE.md가 없었는데도 `/memory`의 목록에 `Project instructions  Saved in ./CLAUDE.md`가 나왔고, 같은 때 `/context all`에는 Memory files 줄이 없었거나 개인 `~/.claude/CLAUDE.md`만 보였습니다. 화면에서 확인한 내용이 Claude의 설명과 맞는지 판단합니다.
3. 교안의 '지시가 적용되지 않을 때 진단하기' 소절의 표와 비교합니다. 교안은 `/memory`가 파일의 위치를 나열하고 실제로 불러온 파일은 `/context all`의 Memory files 목록에서 확인한다고 설명합니다.
4. 기록지에 "Claude의 답에서 틀린 문장", "근거가 된 화면이나 교안의 위치", "바르게 고친 문장"을 한 줄씩 적습니다. Claude에게 다시 물어서 고치게 할 필요는 없습니다.

Claude의 답이 처음부터 `/memory`를 '파일의 위치를 나열하는 명령'으로 바르게 설명했다면 4번에는 그 설명이 맞다는 근거만 적습니다.

**판단 질문**: 진단 결과를 기록지의 6번 칸에 '원인이 있는 수준, 고친 위치, 확인 방법'의 세 부분으로 적습니다. 이렇게 작성한 결과물이 설정 계층 진단 메모입니다.

> 출처: [How Claude remembers your project](https://code.claude.com/docs/en/memory.md) (확인: 2026-12-02)

## 결과 확인

- [ ] 저장소 맨 위에 `CLAUDE.md`가 있고, 팀 규칙이 번호 목록으로 적혀 있으며, 개인 취향은 들어 있지 않습니다.
- [ ] `CLAUDE.md`에 `@docs/policies/refund-policy.md`와 `@docs/policies/privacy.md`가 백틱 없이 한 줄씩 있고 배송과 에스컬레이션 문서는 가져오지 않았습니다.
- [ ] 새 세션에서 파일을 읽지 않고도 환불 기간을 세는 방법(다음 날을 1일째로 해서 14일째까지 계산)을 답했습니다.
- [ ] `.claude/rules/api-policy.md`와 `.claude/rules/testing.md`의 frontmatter에 `paths`만 있습니다.
- [ ] `README.md`만 읽은 답변에는 확인용 표시와 `Loaded` 줄이 없고, `src/api/` 파일과 테스트 파일을 읽은 답변에는 각각 맞는 표시와 `Loaded` 줄이 나타났습니다.
- [ ] `/classify-ticket T-012`가 요청 두 개를 나누어 분류하고 무선 마우스 미수령에 E5를 붙였습니다.
- [ ] `/repo-overview`가 subagent에서 실행되어 메인 대화에는 요약 하나만 남았습니다. 이때의 Messages 증가량을 직접 요청했을 때의 증가량과 비교해 기록했습니다.
- [ ] 판단 기록지의 여섯 칸을 모두 채웠습니다.

완성본은 `course/week-02/solutions/lab-1/`에 있습니다. 내 결과물과 완성본의 문장이 같을 필요는 없으며 위 점검 항목을 만족하면 됩니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 폴더 신뢰 확인 화면에서 Enter를 눌렀더니 Claude Code가 종료됐습니다. | 처음 선택된 항목이 종료(`No, exit`)이기 때문입니다. `claude --permission-mode default`로 다시 시작하고 `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다. |
| 승인 질문 없이 진행되거나 `Blocked by auto mode`와 함께 파일 작성이 막힙니다. | 상태 표시줄에 `auto mode on`이 표시됩니다. `manual mode on`이 나올 때까지 `Shift+Tab`을 누르거나 `/exit`로 종료하고 `claude --permission-mode default`로 다시 시작한 뒤 같은 프롬프트를 입력합니다. `Teach auto mode about your environment?` 창이 나오면 `Not now`를 고릅니다. |
| 승인 질문에서 `No`를 골랐더니 `What should Claude do instead?`가 나오고 멈췄습니다. | 거절하면 그 응답이 멈추는 것이 정상입니다. "실습 폴더 안의 파일만 읽어서 다시 해 줘"처럼 입력하거나, 같은 프롬프트를 다시 붙여 넣습니다. |
| CLAUDE.md를 만들었는데 확인 프롬프트에 정책 내용을 모른다고 답합니다. | CLAUDE.md는 세션을 시작할 때 불러옵니다. `/exit` 후 `claude --permission-mode default`로 다시 시작합니다. 그래도 같으면 가져오기 줄이 백틱에 둘러싸여 있지 않은지, 경로가 `docs/policies/refund-policy.md`로 정확한지 확인합니다. |
| `/context all`의 출력이 길어서 Memory files 목록을 찾을 수 없습니다. | MCP 도구와 skill 목록 때문에 출력이 깁니다. 마우스 휠이나 `PageUp`으로 화면을 위로 스크롤해 `Memory files · /memory` 줄을 찾습니다. 불러온 지시 파일이 없으면 이 줄 자체가 나오지 않습니다. |
| `README.md`만 읽었는데 확인용 표시가 붙습니다. | 먼저 화면의 도구 호출 줄에서 Claude가 `src/api/`나 `tests/`의 파일도 읽었는지 확인합니다. 읽지 않았다면 규칙 파일의 frontmatter가 깨져서 `paths`가 없는 규칙으로 불러왔습니다. 첫 줄이 `---`인지, 패턴을 따옴표로 감쌌는지, frontmatter를 닫는 `---`가 있는지 확인합니다. |
| 같은 세션에서 앞서 읽은 파일 때문에 표시가 계속 붙습니다. | 한 번 불러온 규칙은 그 세션에 남습니다. 새 세션을 시작해 3단계의 순서에 따라 다시 확인합니다. |
| 경로별 규칙이 `/context all`의 Memory files 목록에 나타나지 않습니다. | 정상입니다. Claude Code 2.1.318에서는 경로별 규칙을 불러와도 이 목록이 바뀌지 않았습니다. 파일을 읽은 도구의 호출 줄 아래에 `Loaded .claude/rules/...` 줄이 있습니다. 이 줄에서 확인합니다. |
| `/` 목록에 `repo-overview`가 보이지 않습니다. | `/reload-skills`를 입력하고 `(1 added)`가 나오는지 확인합니다. 그래도 없으면 파일 위치가 `.claude/skills/repo-overview/SKILL.md`인지 확인합니다. 폴더 이름 앞의 점(`.`)이 빠지기 쉽습니다. 확인한 뒤 Claude Code를 다시 시작합니다. |
| `/` 목록에 `classify-ticket`이 보이지 않습니다. | 파일 위치가 `.claude/commands/classify-ticket.md`인지 확인하고 Claude Code를 다시 시작합니다. `/` 목록에는 몇 개만 보이므로 `/clas`까지 입력해서 찾습니다. |
| Windows에서 `python3`를 찾을 수 없다는 오류가 납니다. | `py -3 -m unittest discover -s tests`처럼 `python3` 대신 `py -3`을 씁니다. Claude Code에 "이 컴퓨터에서는 python3 대신 py -3을 써 줘"라고 알려 줘도 됩니다. |
| macOS 탐색기(Finder)에서 `.claude` 폴더가 보이지 않습니다. | 이름이 점으로 시작하는 폴더는 기본적으로 숨겨집니다. Finder에서 `Command + Shift + .`을 누르면 보입니다. |
| Windows 파일 탐색기에서 `.claude` 폴더가 보이지 않습니다. | 탐색기의 보기 메뉴에서 '숨긴 항목'을 켭니다. 이 방법은 아직 Windows 리허설에서 확인하지 않았습니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05에 진행한 재리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고의 일부가 영어로 나왔습니다. 응답의 언어만 달라진 것이므로 단계를 다시 실행하지 않습니다. 답이 끝나면 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code를 실행할 수 없으면 `course/week-02/solutions/lab-1/`의 완성본 파일 5개를 메모장으로 열어 읽고 아래 질문에 답합니다. 점(`.`)으로 시작하는 `.claude` 폴더는 숨김 폴더이므로 위 문제 해결 표의 방법으로 보이게 합니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. `CLAUDE.md`에서 가져오기로 연결된 파일은 무엇이고, 연결하지 않고 경로만 적은 파일은 무엇입니까? 두 경우를 구분한 기준을 한 문장으로 적습니다.
2. `CLAUDE.md`의 팀 규칙 여섯 개 가운데, 사용자 수준(`~/.claude/CLAUDE.md`)으로 옮기면 팀에 문제가 생기는 규칙을 두 개 고르고 이유를 적습니다.
3. `.claude/rules/api-policy.md`의 `paths`가 `src/api/**/*`일 때, `src/api/refunds.py`, `src/common/dates.py`, `scripts/refund_order.py` 가운데 어느 파일을 다룰 때 이 규칙을 불러옵니까?
4. `.claude/rules/testing.md`에는 패턴이 두 개 있습니다. `tests/test_money.py`와 `src/common/test_dates_extra.py`라는 파일이 있다면 각각 어느 패턴과 일치합니까?
5. `api-policy.md`에서 `paths` 줄을 지우면 이 규칙을 언제 불러옵니까?
6. `.claude/commands/classify-ticket.md`의 `disable-model-invocation: true`를 지우면 무엇이 달라집니까?
7. 같은 저장소에 `.claude/skills/classify-ticket/SKILL.md`를 추가하면 `/classify-ticket`을 입력했을 때 어느 파일이 실행됩니까?
8. `repo-overview` skill의 `allowed-tools: Read Grep Glob`은 이 skill이 Bash를 쓰지 못하게 막습니까? 막으려면 어떤 항목을 써야 합니까?
9. `repo-overview` skill은 `agent: Explore`로 실행됩니다. 이 subagent는 시작할 때 `CLAUDE.md`의 팀 규칙을 받습니까? 탐색 중에 `tests/`의 파일을 읽으면 무엇을 불러올 수 있습니까? 그렇다면 SKILL.md를 쓸 때 주의할 점은 무엇입니까?
10. `background: false`를 지우면 `/repo-overview`의 결과는 언제 도착합니까?

## 심화 과제

`.claude/commands/classify-ticket.md`를 skill 형식(`.claude/skills/classify-ticket/SKILL.md`)으로 옮기되, 원래 명령 파일은 지우지 않고 남겨 둡니다. 두 파일의 표 형식을 일부러 다르게 만든 뒤 `/reload-skills`를 입력하고 `/classify-ticket T-014`를 실행해서 어느 쪽이 실행되는지 확인합니다. 이어서 skill에 `disallowed-tools`로 Bash를 지정했을 때와 `allowed-tools`에서 Bash 규칙만 뺐을 때 Claude가 스크립트 대신 `data/tickets/tickets.json`을 읽는지, 승인 질문이 나오는지를 비교해서 두 항목의 차이를 한 단락으로 정리합니다. T-014 문의에는 '돌려'라는 단어가 있어서 스크립트가 환불로 분류합니다. 그래서 명령과 스크립트가 서로 다르게 분류하는지도 함께 기록합니다.
