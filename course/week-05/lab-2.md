# 실습 5-2. JSON 스키마로 영수증을 추출하고 검증하기

| 항목 | 내용 |
|---|---|
| 대응 과업 | 4.3, 4.4, 5.5 |
| 실습 방식 | B, C |
| 예상 소요 시간 | 40분(준비 5분 포함) |
| 준비물 | 실습 저장소(`course/labs/starter/`), 강사 자료(`course/week-05/materials/`, 미리 만들어 둔 추출 결과 9건 포함), 실습 도중에 강사가 나누어 주는 정답표 파일 1개, Python 3.9 이상, Claude Code 2.1.318 이상(Team 플랜 계정으로 로그인), 터미널 창 2개, 판단 기록지(종이나 메모장) |
| 결과물 | 추출 스키마(`schemas/document.json`), 실행 스크립트와 검증 스크립트, 문서 3건의 추출 결과와 재추출 결과, 검증과 재시도 기록표, 유형별·필드별 정확도 표, 사람 검토 목록 |

## 목표

이 실습에서는 다온상점 정산 담당자가 매일 들어오는 영수증, 주문서, 주문 안내 메일, 거래명세서에서 주문 번호, 날짜, 금액을 옮겨 적는 일을 자동화합니다. 문서 12건에는 네 가지 형식이 섞여 있고 날짜를 적는 방식도 제각각입니다. 실습을 마치면 다음을 할 수 있습니다.

1. Claude Code에 추출용 JSON 스키마를 만들게 한 뒤 문서에 없을 수 있는 필드에 `null`을 허용하는지, 분류 값 `other`에 상세 필드를 짝지었는지 확인할 수 있습니다.
2. 스키마를 `claude -p`의 구조화 출력 옵션에 넘기는 실행 스크립트를 Claude Code에 만들게 하고 짧은 명령으로 문서에서 정보를 추출할 수 있습니다.
3. 스키마를 통과한 결과에서 검증 규칙으로 의미 오류(합계 불일치, 날짜 형식)를 찾아낼 수 있습니다.
4. 검증에서 찾은 오류를 넘겨 다시 추출하게 하고 재시도하면 고쳐지는 오류와 문서 자체가 틀려서 재시도가 소용없는 경우를 구별할 수 있습니다.
5. 전체 정확도 대신 문서 유형별, 필드별 정확도를 보고 사람 검토로 보낼 결과를 정할 수 있습니다.

## 대신하는 개념

이 실습에서 과업 4.3(JSON 스키마로 출력 구조 강제)과 4.4(검증과 재시도)는 대체 실습이고, 과업 5.5(유형별 정확도와 사람 검토)는 실습의 마지막 단계에서 결과를 분석하는 개념 실습입니다. 시험 가이드에서는 Messages API에서 추출 도구를 정의한다고 가정하고 설명합니다. 수강생에게는 API 키가 없으므로 구독 계정으로 실행할 수 있는 `claude -p`(대화 화면 없이 한 번 실행하고 결과를 출력하는 headless 실행)의 `--json-schema` 옵션으로 대신합니다.

| 시험 가이드가 전제하는 방식 | 이 실습에서 대신하는 방식 | 차이점 |
|---|---|---|
| 추출 도구의 입력 스키마(`input_schema`)에 JSON 스키마를 넣고 `tool_choice`로 그 도구를 반드시 호출하게 해서 `tool_use` 블록의 입력을 결과로 받습니다. | 스키마 파일의 내용을 `claude -p --output-format json --json-schema '<스키마>'`에 넘기고 출력 JSON의 `structured_output` 필드를 결과로 받습니다. | Claude Code는 스키마에 맞는 출력을 만들 때까지 내부에서 재시도하고 끝내 만들지 못하면 `structured_output` 필드 없이 종료합니다. 그래서 스크립트에서는 이 필드가 있는지부터 확인해야 합니다. `tool_choice`에 해당하는 옵션은 없습니다. |
| 애플리케이션 코드가 결과를 검증하고 실패하면 원문, 실패한 결과, 오류 내용을 담아 같은 요청을 다시 보냅니다. | Claude Code가 만든 검증 스크립트가 `<문서>.check.json`에 오류를 남기고, 실행 스크립트의 `--retry`가 원문, 이전 결과, 검증 결과를 표준 입력으로 넘겨 `claude -p`를 다시 실행합니다. | 재시도 구조는 같습니다. 이 실습에서는 수강생이 터미널에서 스크립트를 실행하므로 재시도할지는 검증 결과를 보고 직접 정합니다. |
| 구조는 스키마로 보장하고 값의 의미(합계, 날짜 형식)는 따로 검증합니다. | 같습니다. Claude Code는 `format` 키워드를 받아들이지만 검사하지 않으므로 날짜 형식도 검증 스크립트에서 확인합니다. | 없음 |

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)
> 출처: [CLI reference](https://code.claude.com/docs/en/cli-reference.md) (확인: 2026-12-03)
> 출처: [Get structured output from agents](https://code.claude.com/docs/en/agent-sdk/structured-outputs.md) (확인: 2026-12-03)
> 출처: [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md) (확인: 2026-12-03)

## 시작하기 전에

### 시간 배분

아래 표의 '응답 대기'는 제작자가 2026-12-03에 Claude가 응답하거나 스크립트가 실행되기를 기다린 시간입니다. 한 건을 추출할 때마다 `claude -p`를 한 번 실행하므로 20~40초가 걸리며 드물게 몇 분이 걸린 적도 있습니다.

| 구간 | 배정 시간 | 그 가운데 응답 대기(실측) |
|---|---|---|
| 시작하기 전에(폴더 복사, 둘째 창 열기, Claude Code 시작과 권한 모드 확인, 기록지 준비) | 5분 | 수 초 |
| 1단계 | 5분 | 약 25초(승인 질문 1회 포함) |
| 2단계 | 8분 | 약 55초(스크립트 작성) + 약 1분 20초(문서 3건 추출) |
| 3단계 | 9분 | 약 1분 30초(승인 질문 1회 포함) + 수 초(검증 실행) |
| 4단계 | 6분 | 약 1분 20초(문서 3건 재추출) |
| 5단계(파일 옮기기 포함) | 7분 | 수 초 |

문서 12건을 모두 추출하면 `claude -p`를 12번 실행해야 해서 시간과 사용량이 많이 듭니다. 그래서 수강생은 3건만 직접 추출하고, 나머지 9건은 강사가 같은 방식으로 실제로 실행해서 만들어 둔 결과(`materials/premade/`)를 함께 검증하고 분석합니다.

### 실습 폴더 만들기

강사가 나눠 준 과정 자료 묶음을 홈 폴더 아래의 `cca-f` 폴더에 압축 해제했다고 가정합니다. 이 실습은 앞 회차의 결과물(CLAUDE.md, 규칙, MCP 서버 등)을 쓰지 않고 실습 저장소 원본에 이 회차의 강사 자료만 더한 상태에서 시작합니다. `claude -p`도 작업 폴더의 CLAUDE.md를 불러오므로 앞 회차의 팀 규칙(예: 날짜 형식)이 들어 있으면 1단계의 '필드 설명이 없는 스키마'라는 조건이 흐려지기 때문입니다. 아래 명령은 실습 저장소를 작업 폴더 `lab-5-2`로 복사하고, 이 회차의 강사 자료를 넣고, 처음 상태를 `lab-5-2-start`로 보관합니다. 끝에서 둘째 줄은 작업 폴더 밖에 `keys` 폴더를 만듭니다. 5단계에서 받을 정답표를 넣어 둘 폴더입니다. 실습 5-1에서 이미 만들었다면 그대로 둡니다.

macOS(터미널 앱):

```
mkdir -p ~/cca-lab
cp -R ~/cca-f/course/labs/starter ~/cca-lab/lab-5-2
cp -R ~/cca-f/course/week-05/materials ~/cca-lab/lab-5-2/materials
cp -R ~/cca-lab/lab-5-2 ~/cca-lab/lab-5-2-start
mkdir -p ~/cca-lab/keys
cd ~/cca-lab/lab-5-2
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab"
Copy-Item -Recurse "$HOME\cca-f\course\labs\starter" "$HOME\cca-lab\lab-5-2"
Copy-Item -Recurse "$HOME\cca-f\course\week-05\materials" "$HOME\cca-lab\lab-5-2\materials"
Copy-Item -Recurse "$HOME\cca-lab\lab-5-2" "$HOME\cca-lab\lab-5-2-start"
New-Item -ItemType Directory -Force "$HOME\cca-lab\keys"
Set-Location "$HOME\cca-lab\lab-5-2"
```

이어서 터미널 창을 하나 더 엽니다. macOS에서는 터미널 앱이 화면 맨 앞에 있을 때 `Command + N`을 누릅니다. Windows에서는 사전 학습 자료에서와 같은 방법으로 PowerShell을 엽니다(`Win + X`를 누르고 **Windows PowerShell** 또는 **터미널**을 고릅니다). 새 창에서 macOS는 `cd ~/cca-lab/lab-5-2`를 입력하고 Windows는 `Set-Location "$HOME\cca-lab\lab-5-2"`를 입력합니다. 이어서 macOS는 `pwd`를 입력하고 Windows는 `Get-Location`을 입력해 경로가 `lab-5-2`로 끝나는지 확인합니다.

이 실습에서 Claude Code가 실행 중인 창을 '첫째 창', 만든 스크립트를 실행하는 창을 '둘째 창'이라고 부릅니다. 스크립트가 `claude -p`를 실행하므로 Claude Code 안에서 실행하지 않고 둘째 창에서 실행합니다. 둘째 창에 명령을 입력하기 전에는 그 창의 마지막 줄이 Claude Code의 입력창이 아니라 `%`나 `>`로 끝나는 명령 줄인지 확인합니다.

둘째 창에서 `claude --version`을 입력해서 `2.1.318 (Claude Code)`처럼 버전이 나오는지 확인합니다. 실행 스크립트는 이 `claude` 명령을 찾아 호출합니다.

### Claude Code 시작과 권한 모드 확인

첫째 창의 작업 폴더에서 아래 명령으로 Claude Code를 시작합니다. 이 명령으로 시작하면 manual 모드가 켜집니다. 이 모드에서는 파일을 편집하거나 대부분의 셸 명령을 실행하기 전에 승인을 요청합니다.

```
claude --permission-mode default
```

1. 폴더 신뢰 확인 화면에서는 처음 선택된 항목이 `No, exit`입니다. `↓`로 `Yes, I trust this folder`를 고른 뒤 Enter를 누릅니다.
2. 상태 표시줄에 `⏸ manual mode on`이 보이는지 확인합니다. 다른 모드가 보이면 `manual mode on`이 나올 때까지 `Shift+Tab`을 누릅니다.

### 승인 질문에 답하는 방법

아래 화면 문구는 Claude Code 2.1.318에서 확인한 것입니다. 이 실습에서 수강생은 파일 만들기만 승인합니다.

- 파일을 만드는 승인 질문(`Create file`, `Do you want to create document.json?`)은 파일 이름이 그 단계에서 만들라고 한 파일(`schemas/document.json`, `scripts/run_extract.py`, `scripts/validate_results.py`)이면 `1. Yes`를 고릅니다. 그 밖의 파일이면 `No`를 고르고 "이 단계에서 말한 파일 하나만 만들어 줘."라고 입력합니다.
- 셸 명령의 승인 질문(`Bash command`)이 나오면 `No`를 고릅니다. 문서나 결과 파일을 보려는 명령이면 "셸 명령 말고 파일 읽기 기능으로 읽어 줘."라고, `claude`나 `python3 scripts/...`를 실행하려는 명령이면 "실행은 내가 다른 창에서 할게."라고 입력합니다. 이 실습의 프롬프트에는 셸 명령으로 파일을 쓰거나 스크립트를 실행하지 말라는 지시가 들어 있고 3단계에는 문서를 읽을 때도 셸 명령을 쓰지 말라는 지시까지 들어 있습니다.
- 모드를 바꾸는 항목(`switch to accept edits`, `switch to auto mode`)은 고르지 않습니다. 질문 위에 auto mode를 권하는 `Tip:` 줄이 보여도 따르지 않습니다.
- 답이 끝난 뒤 입력창에 회색 문장이 미리 채워져 보이면 그 문장은 Claude Code의 제안입니다. 따르지 말고 안내서의 프롬프트를 붙여 넣습니다.

> 출처: [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) (확인: 2026-12-03)

### 처음 상태로 되돌리기

Claude Code를 `/exit`로 끝낸 뒤 아래 명령을 실행하면 작업 폴더가 처음 상태로 돌아갑니다. 둘째 창에서는 현재 경로가 지워진 폴더를 계속 가리키므로 작업 폴더로 다시 이동합니다.

macOS:

```
cd ~/cca-lab && rm -rf lab-5-2 && cp -R lab-5-2-start lab-5-2 && cd lab-5-2
```

Windows(PowerShell):

```
Set-Location "$HOME\cca-lab"; Remove-Item -Recurse -Force lab-5-2; Copy-Item -Recurse lab-5-2-start lab-5-2; Set-Location lab-5-2
```

### 판단 기록지

아래 표를 종이나 메모장에 옮겨 둡니다.

스키마 점검표(1단계):

| 점검 항목 | 있는가 | 해당 필드 |
|---|---|---|
| 모든 필드가 required인가 | | |
| 문서에 없을 수 있는 값이 `null`을 허용하는가 | | |
| 분류 값에 `other`가 있고 상세 필드가 짝지어져 있는가 | | |
| 날짜 형식을 정하는 내용이 스키마에 있는가 | | |

검증과 재시도 기록표(3, 4단계):

| 문서 | 처음 검증 결과(규칙, error_type) | 재시도했는가 | 재시도 뒤 검증 결과 | 재시도 결과 파일의 값(열어서 확인) | 오류의 출처(추출의 잘못, 문서 자체) | 다음 처리(자동 저장, 사람 검토) |
|---|---|---|---|---|---|---|
| email-03 | | | | | | |
| receipt-04 | | | | | | |
| receipt-06 | | | | | | |
| (premade의 오류 문서) | | | | | | |

정확도 표(5단계):

| 구분 | 재시도 전 | 재시도 뒤 |
|---|---|---|
| 전체 | | |
| 가장 낮은 문서 유형과 값 | | |
| 가장 낮은 필드와 값 | | |

## 단계

### 1단계. 추출 스키마 만들기 (5분)

JSON 스키마는 결과에 어떤 필드가 있어야 하고 각 필드에 어떤 종류의 값이 들어가는지 정한 문서입니다. 이 단계에서는 Claude Code에 스키마 파일을 만들게 합니다. 이번에는 필드 이름, 값의 종류, 허용 값만 정하고 필드를 설명하는 문장은 넣지 않습니다. 스키마만으로 보장할 수 있는 것과 보장할 수 없는 것을 3단계의 검증에서 확인하려고 이렇게 합니다. 프롬프트의 `additionalProperties`를 `false`로 두면 스키마에 없는 필드를 결과에 넣지 못합니다. 첫째 창의 Claude Code에 아래 프롬프트를 입력합니다.

```
schemas/document.json에 영수증과 주문서에서 정보를 뽑을 JSON 스키마를 만들어 줘. claude -p의 --json-schema 옵션에 넘길 파일이야. data/documents/의 문서를 읽어 보고 만들어도 돼.
1. 최상위는 object이고, 아래 필드를 모두 required로 두고 additionalProperties는 false로 한다.
2. document_type: 문자열이고 값은 receipt, order_form, order_email, statement, other 가운데 하나. document_type_detail: 문자열 또는 null(other일 때 문서의 종류를 적는 칸).
3. order_id, order_date, customer_name: 각각 문자열 또는 null. 문서에 없을 수 있는 값이다.
4. payment_method: card, bank_transfer, other, null 가운데 하나. payment_method_detail: 문자열 또는 null(other일 때 결제 수단을 적는 칸).
5. line_items: 배열. 항목마다 description(문자열), line_type(product, shipping_fee, discount, gift, other 가운데 하나), amount(정수)를 두고 셋 다 required로 한다.
6. stated_total: 정수 또는 null(문서에 적힌 합계). calculated_total: 정수(line_items의 amount 합). conflict_detected: 참 또는 거짓(두 합계가 다른가).
7. 이번에는 type, enum, required, additionalProperties만 정하고, 필드를 설명하는 description 키워드와 pattern, format은 넣지 마. line_items의 description은 필드 이름이므로 그대로 둔다.
작업 방식: 이 파일 하나만 파일 쓰기 기능으로 만들고, 다른 파일은 만들거나 고치지 마. 셸 명령이나 Python 코드로 파일을 쓰지 마.
```

`Create file`, `schemas/document.json`의 승인 질문에 `1. Yes`를 고릅니다.

**예상 결과**: `schemas/document.json`이 생깁니다. 파일에는 `"required": [`로 시작하는 목록에 11개 필드가 모두 있고, `order_id`, `order_date`, `customer_name` 등에 `["string", "null"]`이, `payment_method`의 `enum`에 `null`이 들어 있습니다. Claude가 문서를 읽지 않고 조건만으로 만들었다고 알릴 수 있으며 그래도 됩니다.

**확인 방법**: 스키마 파일을 메모장(macOS는 TextEdit)의 '열기'로 열고 찾기 기능으로 `null`, `other`, `required`를 차례로 찾아 스키마 점검표를 채웁니다. 점검표의 넷째 줄(날짜 형식)은 '없음'이 정상입니다.

**판단 질문**: `customer_name`을 required에서 빼는 설계(선택 필드)와 required에 두면서 `null`을 허용하는 설계가 어떻게 다른지 적습니다. 영수증에는 고객 이름이 없습니다. `customer_name`이 `null`을 허용하지 않는 문자열이었다면 Claude가 영수증에서 무엇을 적었을지 예상해서 적습니다. 거래명세서 종류가 enum에 없었다면 `other`와 `document_type_detail`이 어떤 역할을 했을지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

### 2단계. 실행 스크립트를 만들게 하고 문서 3건 추출하기 (8분)

`claude -p` 명령에 스키마 전체를 따옴표로 감싸 직접 입력하면 길고 틀리기 쉽습니다. 그래서 Claude Code에 실행 스크립트를 만들게 합니다. 이 스크립트가 스키마 파일을 읽어서 `claude -p`에 넘기므로 수강생은 `python3 scripts/run_extract.py 문서이름`처럼 짧은 명령만 입력합니다. 같은 세션에서 아래 프롬프트를 입력합니다.

```
scripts/run_extract.py를 만들어 줘. Python 3.9의 표준 라이브러리만 쓰고, macOS와 Windows에서 모두 동작하게 해.
1. python3 scripts/run_extract.py email-03 receipt-04처럼 data/documents/의 문서 이름(.txt를 뺀 것)을 하나 이상 받는다.
2. 문서마다 claude를 한 번 실행한다. 인자는 -p "<지시문>" --model haiku --output-format json --json-schema "<schemas/document.json의 내용>" --tools "" --no-session-persistence이고, 문서 본문은 표준 입력으로 넘긴다. claude 실행 파일은 shutil.which로 찾고, 셸을 거치지 않고 인자 목록으로 실행한다.
3. 지시문: 표준 입력의 문서 내용을 스키마의 필드에 옮기되, 문서의 값을 고치거나 추측해서 채우지 말고 문서에 없는 값은 null로 둔다. 도구를 쓰지 않는다.
4. 출력 JSON의 structured_output을 results/<문서 이름>.json에 저장하고, 저장할 때 "source": "<문서 이름>.txt"를 더한다. structured_output이 없거나 is_error가 true면 저장하지 말고 이유를 한 줄로 출력한다.
5. --retry 옵션을 주면 이전 결과 <이름>.json과 검증 결과 <이름>.check.json을 results/에서 찾고, 없으면 materials/premade/에서 찾는다. 원문, 이전 결과, 검증 결과를 표준 입력으로 함께 넘기고, 지시문에는 "이전 결과가 원문을 잘못 옮긴 값은 원문대로 고친다. 검증 결과가 형식을 지적한 값(예: 날짜)은 원문에 적힌 같은 값을 그 형식으로 바꿔 적는다. 형식만 바꾸는 것은 값을 지어내는 것이 아니므로 null로 비우지 않는다. 원문 자체에 적힌 값이 서로 맞지 않으면 원문의 값을 바꾸지 말고 그대로 둔다. 원문에 없는 값을 지어내지 않는다."를 넣는다. 결과는 results/<이름>.retry.json에 저장한다.
6. 문서마다 시작할 때와 저장했을 때 한 줄씩 출력한다.
3번과 5번의 지시문은 적힌 문장을 그대로 쓰고, 다른 규칙 문장을 덧붙이지 마.
작업 방식: 이 파일 하나만 파일 쓰기 기능으로 만들고, 만든 뒤에 실행하지는 마. 실행은 내가 다른 터미널 창에서 한다.
```

프롬프트의 낱말과 옵션이 하는 일은 다음과 같습니다. 표준 입력은 명령에 파일 내용을 전달하는 통로입니다. 스크립트는 표준 입력으로 문서 본문을 넘깁니다. '셸을 거치지 않고 인자 목록으로 실행'은 스키마 안의 따옴표가 명령 줄에서 깨지지 않게 하는 방법입니다. `--model haiku`는 빠르고 사용량이 적은 모델을 쓰게 합니다. `--output-format json`과 `--json-schema`는 결과를 스키마에 맞는 JSON으로 받게 하고 `--tools ""`는 Claude가 내장 도구로 파일을 읽거나 명령을 실행하지 않고 넘겨받은 문서만 보게 합니다. `--no-session-persistence`는 추출할 때마다 대화 기록 파일이 쌓이지 않게 합니다. `--tools ""`는 MCP 서버의 도구는 끄지 않으므로 3회차의 `daon-sandbox`가 남아 있으면 둘째 창에서 `claude mcp list`로 확인하고 `claude mcp remove daon-sandbox --scope user`로 해제합니다. 마지막의 '덧붙이지 마'는 Claude가 재시도 지시문에 "원문에 없는 값은 null로 둔다" 같은 문장을 더해서, 형식을 바꾼 날짜까지 비우지 않게 하려고 넣었습니다. `scripts/run_extract.py`의 승인 질문에 `1. Yes`를 고릅니다.

파일이 만들어지면 둘째 창에서 아래 명령으로 문서 3건을 추출합니다. Windows에서는 `python3` 대신 `py -3`을 씁니다. 세 건에 1~2분이 걸립니다.

```
python3 scripts/run_extract.py email-03 receipt-04 receipt-06
```

**예상 결과**: 문서마다 시작 줄과 저장 줄(예: `[email-03] 저장: results/email-03.json`)이 나오고 `results/` 폴더에 JSON 파일 세 개가 생깁니다. 출력 문구는 Claude가 만든 스크립트에 따라 다를 수 있습니다. Claude는 스크립트를 만든 뒤 요약에 Windows에서 `claude.cmd`를 쓸 때 주의할 점을 적을 수 있습니다.

**확인 방법**: `results/email-03.json`을 메모장(macOS는 TextEdit)의 '열기'로 열어 `order_date` 값을 원문 `data/documents/email-03.txt`의 날짜(`11/03/2026`)와 비교합니다. `results/receipt-04.json`의 `stated_total`과 `calculated_total`, `results/receipt-06.json`의 `order_date`도 확인합니다. 2026-12-03에 실행했을 때는 email-03의 `order_date`가 원문 그대로 `11/03/2026`인 경우가 많았습니다(제작자가 같은 설정으로 네 번 실행한 결과 세 번). receipt-06의 날짜도 원문 형식 그대로 `2026.11.08`로 나온 경우가 있었습니다. 2026-12-04의 재리허설에서는 receipt-04의 날짜도 원문 형식 그대로 `2026.11.06`으로 나왔습니다. 세 결과 모두 스키마에 맞습니다.

**판단 질문**: email-03의 날짜가 `11/03/2026`으로 나왔다면 이 결과가 스키마를 통과한 이유를 1단계의 스키마로 설명합니다. 이 날짜를 11월 3일로 읽어야 하는지 3월 11일로 읽어야 하는지, 결과 파일만 보고 판단할 수 있는지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)
> 출처: [CLI reference](https://code.claude.com/docs/en/cli-reference.md) (확인: 2026-12-03)

### 3단계. 검증 스크립트로 의미 오류 찾기 (9분)

스키마를 통과했다는 것은 필드와 값의 종류가 맞다는 뜻일 뿐입니다. 합계가 맞는지, 날짜가 정한 형식인지, `null`로 둔 값이 정말 문서에 없는지는 따로 검증해야 합니다. 첫째 창에서 아래 프롬프트를 입력합니다. V-1~V-5는 검증 규칙의 번호이고 `error_type`은 실패의 종류를 담는 항목입니다. 교안의 V-1(`structured_output`이 있는가)은 2단계의 실행 스크립트가 맡습니다. 그래서 이 실습에서는 그다음 점검 항목인 필수 필드를 V-1에서 확인합니다.

```
scripts/validate_results.py를 만들어 줘. Python 3.9의 표준 라이브러리만 쓴다.
python3 scripts/validate_results.py results materials/premade처럼 폴더를 하나 이상 받아서, 폴더 안의 결과 파일(<이름>.json과 <이름>.retry.json, .check.json은 빼고)을 아래 규칙으로 검사한다. 원문은 결과의 source 값으로 data/documents/에서 찾는다.
V-1 필수 필드 11개가 모두 있는가. 아니면 error_type은 missing_output
V-2 line_items의 amount 합이 calculated_total과 같은가. 아니면 calculation_error
V-3 stated_total이 amount 합과 다른데 conflict_detected가 false이면 flag_error. 두 값이 다르면 표시가 맞아도 source_conflict를 함께 기록한다.
V-4 order_date가 null이 아니고, YYYY-MM-DD 형식이며, order_id의 날짜 8자리와 같은가. 하나라도 아니면 date_error. 이 실습의 문서에는 모두 날짜가 있으므로 null도 date_error로 본다.
V-5 null로 둔 값이 원문에 정말 없는가. payment_method가 null인데 원문에 '결제수단'이 있거나, customer_name이 null인데 원문에 '박도윤 고객님'처럼 이름 뒤에 '고객님'이 붙은 말이 있거나, stated_total이 null인데 원문에 합계 줄이 있으면 null_check
결과 파일마다 같은 폴더에 <이름>.check.json을 남긴다. 내용은 {"result_file", "source", "passed", "errors": [{"rule", "error_type", "message"}]}이다. 화면에는 오류마다 한 줄씩 파일 이름, 규칙 번호, error_type, 메시지를 출력하고, 오류가 없는 파일은 '통과'라고 한 줄 출력한다.
작업 방식: 문서와 결과 파일을 보려면 파일 읽기 기능만 쓰고, 셸 명령은 실행하지 마. 이 파일 하나만 파일 쓰기 기능으로 만들고, 만든 뒤에 실행하지는 마.
```

`scripts/validate_results.py`의 승인 질문에 `1. Yes`를 고릅니다. 셸 명령의 승인 질문이 나오면 '승인 질문에 답하는 방법'대로 `No`를 고릅니다. 파일이 만들어지면 둘째 창에서 아래 명령으로 직접 추출한 3건과 미리 만든 9건을 함께 검증합니다. Windows에서는 `python3` 대신 `py -3`을 씁니다.

```
python3 scripts/validate_results.py results materials/premade
```

**예상 결과**: 12개 파일 각각에 대해 한 줄 이상이 출력됩니다. 2026-12-03에 제작자가 실행했을 때는 아래와 같이 출력되었습니다(메시지 문구는 Claude가 만든 스크립트에 따라 다릅니다). 검증 스크립트는 `materials/premade/` 안에도 `.check.json`을 남기며 4단계에서 재시도할 때 이 파일을 씁니다.

| 파일 | 출력 |
|---|---|
| `results/email-03.json` | `V-4 date_error`, 날짜 `11/03/2026`이 YYYY-MM-DD 형식이 아님 |
| `results/receipt-04.json` | `V-3 source_conflict`, 58000과 48000이 다름. 날짜가 `2026.11.06`으로 추출되었다면 `V-4 date_error`도 |
| `results/receipt-06.json` | 통과. 날짜가 `2026.11.08`로 추출되었다면 `V-4 date_error` |
| `materials/premade/email-08.json` | `V-4 date_error`, 날짜 `11/12/2026` |
| `materials/premade/email-10.json` | `V-3 source_conflict`, 87000과 82000이 다름 |
| `materials/premade/order-07.json` | `V-3 source_conflict`, 169000과 159000이 다름 |
| 나머지 premade 6건 | 통과 |

내 email-03이 이미 `2026-11-03`으로 추출되었다면 email-03은 통과로 나옵니다. 그래도 premade의 email-08에서 같은 종류의 오류를 볼 수 있습니다.

**확인 방법**: 검증과 재시도 기록표의 '처음 검증 결과' 열을 채웁니다. premade의 오류 문서도 행을 더해 적습니다. receipt-06은 배송비와 할인 줄이 있는데도 합계 규칙(V-2, V-3)을 통과해야 하고 receipt-12는 0원 사은품 줄이 있는데도 통과해야 합니다. 둘 가운데 하나라도 합계 규칙의 오류로 나오면 검증 규칙이 정상 문서를 잘못 잡은 것이므로 기록합니다. receipt-06이나 receipt-04에 `V-4 date_error`가 나왔다면 검증 규칙이 잘못된 것이 아니라 추출이 잘못된 것이므로 email-03과 같은 종류로 적습니다. receipt-04에 오류가 두 개 나오면 두 오류를 따로 적습니다. 원문 `data/documents/receipt-04.txt`를 열어 품목 두 줄을 직접 더해 보고 합계 줄과 비교합니다.

**판단 질문**: `data/documents/email-10.txt`를 열어 각 줄의 금액을 직접 더해 봅니다. 할인 줄을 무시하는 검증 규칙을 만들었다면 이 문서에 어떤 판정이 나왔을지, 그리고 그 판정이 왜 위험한지 적습니다.

### 4단계. 오류를 되돌려 주어 다시 추출하기 (6분)

검증에서 오류가 나온 결과는 원문, 실패한 결과, 구체적인 오류 내용을 함께 넣어 다시 추출하게 합니다. 둘째 창에서 아래 명령을 입력합니다. email-03과 receipt-04는 2단계에서 추출한 결과를 바탕으로 재추출하고 email-08은 미리 만든 결과를 바탕으로 재추출합니다. 3단계에서 receipt-06에도 오류가 나왔다면 명령 끝에 공백을 두고 `receipt-06`을 추가합니다. 세 건에 1~2분이 걸립니다.

```
python3 scripts/run_extract.py --retry email-03 receipt-04 email-08
```

끝나면 재추출 결과를 검증합니다.

```
python3 scripts/validate_results.py results
```

**예상 결과**: `results/`에 `email-03.retry.json`, `receipt-04.retry.json`, `email-08.retry.json`이 생깁니다. 검증 출력에서 다음을 확인합니다. 처음 결과(`email-03.json` 등)는 지우지 않고 남아 있으므로 검증 출력에 처음 결과의 오류도 함께 나옵니다.

| 문서 | 재추출 뒤 검증 | 바뀐 값 |
|---|---|---|
| email-03 | 통과 | `order_date`가 `2026-11-03`으로 바뀜 |
| email-08 | 통과 | `order_date`가 `2026-11-12`로 바뀜 |
| receipt-04 | `V-3 source_conflict` 그대로 | `stated_total` 58000을 유지. 3단계에서 날짜 오류도 나왔다면 `order_date`만 `2026-11-06`으로 바뀜 |
| receipt-06(더한 경우) | 통과 | `order_date`가 `2026-11-08`로 바뀜 |

email-03이 처음부터 통과했다면 재추출 결과도 검증을 통과해야 하고 값도 바뀌지 않아야 합니다. 재추출 결과의 `order_date`가 `null`이면 V-4가 `date_error`로 잡습니다.

**확인 방법**: 검증 출력이 '통과'여도 결과가 맞다는 뜻은 아닙니다. 재추출 결과 파일(`results/email-03.retry.json`, `email-08.retry.json`, `receipt-04.retry.json`)을 하나씩 열어 원문과 나란히 놓고 확인합니다. 날짜가 원문의 날짜를 `YYYY-MM-DD`로 바꾼 값인지, receipt-04의 `stated_total`이 원문의 합계 줄과 같은지 확인합니다. 확인한 값을 검증과 재시도 기록표의 '재시도 결과 파일의 값' 열에 적고 나머지 열을 채웁니다. 원문과 다른 값이 있으면 그 문서는 '사람 검토'로 적고 '문제 해결' 표를 봅니다.

**판단 질문**: 재시도해서 고친 오류와 고치지 못한 오류가 각각 어디에서 생겼는지 적습니다. receipt-04를 열 번 더 재시도하면 결과가 달라질지, 달라져야 하는지 적습니다. 그리고 원문에 정보가 아예 없는 경우(예: 영수증의 고객 이름, 거래명세서의 결제 수단)는 재시도해야 하는지 판단합니다. 마지막으로, 처음부터 날짜 오류가 나지 않게 하려면 지시문과 스키마 가운데 어디에 어떤 문장을 더할지 적습니다.

> 출처: [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md) (확인: 2026-12-03)

### 5단계. 유형별·필드별 정확도와 사람 검토 목록 (7분)

4단계를 마친 수강생에게 강사가 정답표 파일 `extraction-key.json`을 메신저나 메일로 보냅니다. 받은 파일은 대개 다운로드 폴더에 저장됩니다. 둘째 창에 아래 명령을 붙여 넣어 `keys` 폴더로 옮깁니다. 첫 줄은 파일을 옮기고 둘째 줄은 `keys` 폴더의 목록을 보여 줍니다. 명령 대신 Finder(Windows는 파일 탐색기)에서 파일을 홈 폴더의 `cca-lab` 안에 있는 `keys` 폴더로 끌어다 놓아도 됩니다.

macOS:

```
mv ~/Downloads/extraction-key.json ~/cca-lab/keys/
ls ~/cca-lab/keys
```

Windows(PowerShell):

```
Move-Item "$HOME\Downloads\extraction-key.json" "$HOME\cca-lab\keys"
Get-ChildItem "$HOME\cca-lab\keys"
```

둘째 창에서 먼저 재시도 전의 결과로 채점합니다. `--no-retry`를 붙이면 재추출 결과를 쓰지 않고 첫 추출 결과로 채점합니다. Windows는 `python3` 대신 `py -3`을 씁니다.

```
python3 materials/score_extraction.py --no-retry ../keys/extraction-key.json results materials/premade
```

이어서 재추출 결과를 반영해서 다시 채점합니다.

```
python3 materials/score_extraction.py ../keys/extraction-key.json results materials/premade
```

**예상 결과**: 출력은 `[문서 유형별 정확도]`, `[필드별 정확도]`, `[전체]`, `[정답과 다른 값]`의 네 부분으로 나뉩니다. 제작자가 2026-12-03에 실행했을 때 재시도 전 전체 정확도는 106/108(98.1%)이었지만 주문 메일의 정확도는 93%였습니다. `order_date`는 12건 가운데 10건(83%)이 맞았고 틀린 값은 두 주문 메일의 날짜였습니다. 재시도 뒤에는 108/108(100%)이었습니다. 직접 추출한 3건의 결과에 따라 숫자는 다를 수 있습니다. 2026-12-04 재리허설에서는 직접 추출한 3건의 날짜가 모두 원문 형식이어서 재시도 전이 104/108(`order_date` 8/12)이었고, 재시도 뒤는 108/108이었습니다. 재시도 뒤에도 틀린 값이 남으면 `[정답과 다른 값]`에 나옵니다.

**확인 방법**: 정확도 표를 채웁니다. 이어서 아래 기준으로 사람 검토 목록을 기록지에 적습니다. 문서 이름 옆에는 검토하는 이유를 한 줄씩 적습니다.

1. 재시도 뒤에도 `source_conflict`가 남은 문서
2. 재시도로 값이 바뀐 문서, 그리고 4단계에서 파일을 열어 원문과 다른 값을 찾은 문서
3. 사람이 표본으로 확인할 문서 1건을 고릅니다. 정확도가 가장 낮았던 문서 유형에서 1, 2번에 해당하지 않는 문서가 있으면 그중에서 고릅니다. 없으면 다른 유형에서 검증을 통과한 문서 중에서 고릅니다.

**판단 질문**: 재시도 뒤 정확도가 100%인데도 사람 검토 목록이 비지 않는 이유를 적습니다. 재시도 전의 전체 정확도(제작자 실행에서는 98.1%)만 보고 "날짜는 사람이 보지 않아도 된다"고 정했다면 어떤 문서에서 문제가 생겼을지 적습니다.

## 결과 확인

- [ ] `schemas/document.json`의 required에는 필드가 11개 있습니다. 값이 없을 수 있는 필드에는 `null`을 허용하며 `document_type`과 `payment_method`에서는 각각 `other`와 상세 필드가 짝을 이룹니다.
- [ ] 둘째 창에서 `python3 scripts/run_extract.py`로 문서 3건을 추출했고 `results/`에 결과가 있습니다.
- [ ] 검증 스크립트로 12건을 검증해서 `date_error`와 `source_conflict`를 찾았고 receipt-06과 receipt-12가 합계 규칙을 통과한 것을 확인했습니다.
- [ ] 재추출로 날짜 오류가 고쳐진 문서와 재추출해도 `source_conflict`가 남은 문서를 기록했습니다.
- [ ] 재추출 결과 파일을 열어 날짜와 receipt-04의 `stated_total`(원문대로 58000)을 원문과 대조했습니다.
- [ ] 재시도 전과 뒤의 유형별·필드별 정확도를 기록했습니다.
- [ ] 사람 검토 목록에 문서마다 이유를 붙였습니다.

완성본 스크립트는 실습이 끝난 뒤 강사가 나누어 주고 판단 질문의 모범 답안은 정리 시간에 화면으로 보여 줍니다. 내 스크립트가 완성본과 같을 필요는 없으며 위 점검 항목을 만족하면 됩니다.

## 문제 해결

| 증상 | 원인과 해결 방법 |
|---|---|
| 폴더 신뢰 확인 화면에서 Enter를 눌렀더니 Claude Code가 끝났습니다. | 처음 선택된 항목이 `No, exit`입니다. 다시 시작하고 `↓`로 `Yes, I trust this folder`를 고릅니다. |
| Claude가 만든 스키마에 `description`, `pattern`, `format`이 들어 있습니다. | 프롬프트의 7번을 따르지 않은 것입니다. "스키마에서 필드를 설명하는 description 키워드와 pattern, format을 지워 줘. line_items의 description 필드는 남겨."라고 입력합니다. 이미 추출했다면 그대로 진행하고 2단계에서 날짜가 처음부터 맞게 나왔을 수 있다고 기록합니다. |
| Claude가 스크립트를 만든 뒤 스스로 실행하려고 합니다. | 셸 명령의 승인 질문에서 `No`를 고르고 "실행은 내가 다른 창에서 할게."라고 입력합니다. |
| 둘째 창에서 `claude 실행 파일을 찾지 못했습니다`와 비슷한 문장이 나옵니다. | 둘째 창에서 `claude --version`을 입력해 봅니다. 실행되지 않으면 첫째 창에서 `/exit`로 Claude Code를 끝낸 뒤 그 창에서 `claude --version`을 입력해 봅니다. 그 창에서는 실행된다면 강사에게 알리고 첫째 창과 둘째 창의 역할을 바꾸어 진행합니다. |
| `structured_output이 없다`는 줄이 나오고 결과가 저장되지 않습니다. | Claude가 스키마에 맞는 출력을 만들지 못했습니다. 스키마가 모순되면(예: required에 있는 필드가 properties에 없음) 이런 문제가 생깁니다. 2026-12-03에 필드 이름 `description`을 실수로 지운 스키마로 실행했을 때도 같은 문제가 생겼습니다. Claude Code에 "schemas/document.json의 required와 properties가 서로 맞는지 확인해 줘."라고 입력합니다. |
| 몇 분이 지나도 한 건의 추출이 끝나지 않습니다. | 2026-12-03 실행에서도 한 건이 3분 가까이 걸린 적이 있습니다. 5분이 지나도 끝나지 않으면 `Ctrl+C`로 멈추고 그 문서만 다시 실행합니다. |
| Windows에서 `--json-schema` 관련 오류가 납니다. | `claude`를 npm으로 설치한 경우(`claude.cmd`) 스키마의 큰따옴표가 명령 줄을 거치면서 깨질 수 있다고 Claude가 알렸습니다. Windows에서는 확인하지 못했습니다. 강사에게 알리고 강사가 나누어 주는 결과로 '한도에 걸렸을 때'의 과제를 합니다. |
| `--retry`가 `파일이 없습니다`로 끝납니다. | 재시도 전에 검증을 실행하지 않아 `.check.json`이 없습니다. 3단계의 검증 명령을 먼저 실행합니다. |
| 재추출 결과의 `order_date`가 `null`이거나 원문과 다른 날짜입니다. | 형식을 바꾼 날짜를 '원문에 없는 값'으로 보고 비웠거나 잘못 바꾼 것입니다. 첫째 창에서 "scripts/run_extract.py의 재시도 지시문이 2단계 프롬프트 5번의 문장과 같은지 확인하고, 다른 문장이 덧붙어 있으면 지워 줘."라고 입력하고 승인한 뒤 그 문서만 재시도합니다. 문제가 해결되지 않으면 그 문서를 사람 검토 목록에 넣고 기록표에 적습니다. |
| receipt-04의 재추출 결과에서 `stated_total`이 48000으로 바뀌었습니다. | 원문의 합계 줄과 다른 값입니다. 실행 스크립트의 재시도 지시문에 "원문의 값을 바꾸지 말고 그대로 둔다"가 들어 있는지 Claude Code에 확인해 달라고 합니다. 이 결과는 자동으로 저장하지 않고 사람 검토 목록에 넣으며 판단 질문에 그 사실을 적습니다. |
| 파일을 옮기는 명령이 `No such file or directory`나 `Cannot find path`로 끝납니다. | 파일이 다운로드 폴더가 아닌 곳에 저장되었거나 같은 파일을 두 번 받아 `extraction-key (1).json`처럼 이름이 바뀌었습니다. Finder(Windows는 파일 탐색기)에서 파일을 찾아 `cca-lab/keys`로 끌어다 놓고 이름을 `extraction-key.json`으로 바꿉니다. |
| 채점 도구가 `결과가 없는 문서`를 보여 줍니다. | 그 문서의 결과 파일이 `results/`와 `materials/premade/` 어디에도 없습니다. 2단계에서 추출에 실패했으면 그 문서만 다시 추출합니다. |
| 내 결과가 리허설 기록과 많이 다릅니다. | 수업에서는 사용자 설정(`~/.claude/`)도 함께 불러오므로 개인 CLAUDE.md나 사용자 범위의 MCP 서버가 `claude -p`의 결과에 영향을 줄 수 있습니다. 강사에게 알리고 그대로 기록합니다. |
| Windows에서 `python3`를 찾을 수 없다는 오류가 납니다. | `python3` 대신 `py -3`을 씁니다. |
| Claude가 한국어 프롬프트에 영어로 답합니다. | 2026-12-05의 재리허설 두 건(실습 3-2, 실습 4-1)에서 설명이나 보고가 일부 영어로 나왔습니다. 응답의 언어만 달라졌을 뿐이므로 단계를 다시 실행하지 않습니다. 답이 끝난 뒤에 입력창에 "방금 보고를 한국어로 다시 정리해 줘. 앞으로도 한국어로 답해 줘."라고 입력합니다. 이 입력은 파일을 바꾸지 않으므로 승인 질문 없이 답이 나옵니다. |

## 한도에 걸렸을 때

사용량 한도나 회사 보안 정책 때문에 Claude Code나 `claude -p`를 실행할 수 없으면 강사에게 알립니다. 그러면 강사가 완성본 스크립트 두 개(`run_extract.py`, `validate_results.py`), 1단계 조건에 맞는 스키마(`document.json`), 제작자가 2026-12-03에 실행해 얻은 추출 결과와 재추출 결과를 나누어 줍니다. 스크립트는 작업 폴더의 `scripts/`에, 스키마는 `schemas/`에, 추출 결과는 `results/`에 넣습니다. 검증 스크립트와 채점 도구는 `claude` 없이 실행됩니다. 답은 판단 기록지에 적고 다음 회차 시작 전에 강사의 확인을 받습니다.

1. 스키마 파일로 스키마 점검표를 채우고 1단계의 판단 질문에 답합니다.
2. `python3 scripts/validate_results.py results materials/premade`를 실행해서 검증과 재시도 기록표를 채웁니다. 이 명령은 처음 결과와 `.retry.json` 결과를 모두 검증합니다.
3. `results/receipt-04.json`과 `receipt-04.retry.json`, `email-03.json`과 `email-03.retry.json`을 나란히 열고 재시도로 바뀐 값과 바뀌지 않은 값을 적습니다.
4. 강사에게 정답표 파일을 받아 5단계의 방법으로 `cca-lab/keys`에 둔 뒤, 5단계의 채점 명령 두 개를 실행해서 정확도 표를 채우고 사람 검토 목록을 만듭니다.
5. 완성본 `scripts/run_extract.py`의 재시도 지시문을 찾아 읽고, 이 문장이 없었다면 receipt-04의 재추출 결과가 어떻게 달라질 수 있었을지 적습니다.

## 심화 과제

1단계에서 일부러 넣지 않은 설명을 더해서 처음부터 오류를 줄여 봅시다. `schemas/document.json`을 `schemas/document-v1.json`으로 복사해 두고 Claude Code에 "schemas/document.json의 각 필드에 description을 넣어 줘. order_date에는 'YYYY-MM-DD 형식으로 적는다', stated_total에는 '계산한 값과 달라도 문서의 합계를 그대로 적는다'를 넣어 줘."라고 요청합니다. 둘째 창에서 `python3 scripts/run_extract.py email-03 email-08`을 실행해서 재시도 없이 날짜가 맞게 나오는지 확인합니다. 2026-12-03에 같은 설명을 넣은 스키마로 이 두 건을 추출했을 때는 두 건 모두 `YYYY-MM-DD`로 나왔습니다. 설명을 넣은 완성본 스키마는 실습이 끝난 뒤 강사가 나누어 주므로 내 스키마와 비교할 수 있습니다. 이어서 추출 결과에 오류 종류를 남기는 필드를 더하고 기각된 결과를 오류 종류별로 세어 지시문과 스키마 가운데 무엇을 먼저 고칠지 정합니다. 오류 종류 필드는 제작 과정에서 실행해서 확인하지 않았습니다.
