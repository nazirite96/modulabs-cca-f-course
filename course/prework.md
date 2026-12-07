# 사전 학습 자료

이 문서는 1회차 수업 전에 혼자 마쳐야 할 준비를 안내합니다. 터미널을 처음 써 보는 분도 따라 할 수 있도록 순서대로 적었습니다. 1회차 준비는 30~40분이면 끝나며 마지막의 자가 점검 목록을 모두 확인한 뒤 수업에 참석합니다. 3회차 전에 필요한 추가 설치는 마지막 절에 따로 적었습니다.

이 과정의 실습은 Claude Code 2.1.318을 기준으로 작성했습니다. 설치 중에 이 문서와 다른 화면이 나오면 화면을 사진으로 찍어 강사에게 보냅니다.

## 1. 터미널을 열고 기본 조작 익히기

터미널은 마우스 대신 글자로 명령을 입력해서 컴퓨터를 다루는 프로그램입니다. Claude Code는 터미널 안에서 실행됩니다.

### 터미널 열기

- macOS: `Command + Space`를 눌러 Spotlight 검색을 열고 `Terminal`(또는 `터미널`)을 입력한 뒤 Enter를 누릅니다. 깜빡이는 커서가 있는 창이 열리면 터미널입니다.
- Windows: `Win + X`를 누르고 메뉴에서 **Windows PowerShell** 또는 **터미널**을 고릅니다. 줄 맨 앞에 `PS C:\Users\사용자이름>`처럼 `PS`가 보이면 PowerShell입니다. `PS` 없이 `C:\Users\사용자이름>`만 보이면 명령 프롬프트(CMD)이므로 창을 닫고 PowerShell을 엽니다. 이 과정에서 안내하는 Windows 명령은 모두 PowerShell을 기준으로 합니다. 메뉴에 `(x86)`이 붙은 PowerShell은 고르지 않습니다.

### 기본 조작

| 하고 싶은 일 | macOS | Windows(PowerShell) |
|---|---|---|
| 명령 붙여 넣기 | `Command + V` | `Ctrl + V` 또는 마우스 오른쪽 클릭 |
| 명령 실행 | Enter | Enter |
| 지금 있는 폴더 보기 | `pwd` | `pwd` |
| 폴더 안의 목록 보기 | `ls` | `ls` |
| 홈 폴더로 이동하기 | `cd ~` | `cd ~` |
| 실행 중인 명령 멈추기 | `Ctrl + C` | `Ctrl + C` |
| 창 닫기 | `exit` 입력 후 Enter | `exit` 입력 후 Enter |

`pwd`는 지금 있는 폴더의 경로를 보여 주고 `ls`는 그 폴더 안의 파일과 폴더 목록을 보여 줍니다. `cd`는 다른 폴더로 이동하는 명령입니다. 터미널에서는 마우스로 클릭할 수 없으므로 앞서 입력한 명령을 다시 쓰려면 위 방향키(`↑`)를 누릅니다. 이 과정의 안내서에 나오는 명령은 손으로 치지 말고 복사해서 붙여 넣습니다.

> 출처: [Terminal guide for new users](https://code.claude.com/docs/en/terminal-guide.md) (확인: 2026-12-03)

## 2. Claude Code 설치하기

Claude Code는 터미널에서 대화하며 파일을 읽고 고치는 Anthropic의 코딩 도구입니다. macOS 13.0 이상과 Windows 10 1809 이상을 지원하며 4GB 이상의 메모리와 인터넷 연결이 필요합니다.

### macOS

터미널에 아래 명령을 붙여 넣고 Enter를 누릅니다. 이 명령은 claude.ai에서 설치 프로그램을 내려받아 실행합니다. 내려받는 동안 진행 표시가 없으므로 창을 닫지 말고 기다립니다. 끝나면 `Claude Code successfully installed!`가 나옵니다.

```
curl -fsSL https://claude.ai/install.sh | bash
```

### Windows

1. (권장) [Git for Windows](https://git-scm.com/downloads/win)를 내려받아 설치합니다. 설치 화면마다 기본값을 그대로 두고 Next를 누릅니다. 공식 문서는 이 단계를 선택 사항으로 안내합니다. 설치하면 Claude Code가 셸 명령을 Git Bash에서 실행하고 설치하지 않으면 PowerShell에서 실행합니다. 이 과정의 안내서에는 Bash 화면이 많이 나오므로 설치를 권장합니다.
2. PowerShell을 열고 아래 명령을 붙여 넣은 뒤 Enter를 누릅니다. 관리자 권한으로 실행할 필요는 없습니다. 이 명령은 설치 스크립트를 내려받아(`irm`) 실행합니다(`iex`). 끝나면 `Claude Code successfully installed!`가 나옵니다.

```
irm https://claude.ai/install.ps1 | iex
```

`'irm' is not recognized`가 나오면 CMD에서 입력한 것이므로 PowerShell을 열어 다시 입력합니다.

### 설치 확인

설치가 끝나면 **터미널 창을 닫고 새 창을 연 뒤** 아래 명령을 입력합니다. 이 명령은 설치된 Claude Code의 버전을 보여 줍니다. `2.1.318 (Claude Code)`처럼 버전 번호가 나오면 설치가 완료된 것입니다. 이 방법으로 설치한 Claude Code는 백그라운드에서 자동으로 업데이트되므로 버전 번호가 2.1.318보다 높아도 괜찮습니다.

```
claude --version
```

`command not found: claude`(macOS)나 `'claude' is not recognized`(Windows)가 나오면 설치 폴더가 명령을 찾는 경로(PATH)에 아직 등록되지 않은 것입니다. 설치 프로그램이 마지막에 `Setup notes` 아래에 표시한 명령을 실행하거나 아래 방법을 따른 뒤 터미널을 새로 엽니다. 그래도 해결되지 않으면 화면을 찍어 강사에게 보냅니다.

macOS(기본 셸인 Zsh 기준):

```
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

Windows(PowerShell):

```
$currentPath = [Environment]::GetEnvironmentVariable('PATH', 'User')
[Environment]::SetEnvironmentVariable('PATH', "$currentPath;$env:USERPROFILE\.local\bin", 'User')
```

위 명령은 설치 폴더(`~/.local/bin`, Windows는 `사용자 폴더\.local\bin`)를 PATH에 더하는 설정을 저장합니다. 설치 문제를 해결하는 자세한 방법은 공식 문서의 Troubleshoot installation 페이지에 있습니다.

> 출처: [Advanced setup](https://code.claude.com/docs/en/setup.md) (확인: 2026-12-03)
> 출처: [Terminal guide for new users](https://code.claude.com/docs/en/terminal-guide.md) (확인: 2026-12-03)

## 3. Team 플랜 계정으로 로그인하기

이 과정에서는 회사가 가입한 Claude Team 플랜의 계정을 씁니다. 무료 claude.ai 계정으로는 Claude Code를 쓸 수 없으며 API 키는 필요하지 않습니다. 로그인하기 전에 팀 관리자가 보낸 초대를 수락해 claude.ai 계정이 Team 조직에 속해 있어야 합니다.

연습용 빈 폴더에서 Claude Code를 처음 시작할 때 로그인합니다. 홈 폴더에서는 아래 4단계의 폴더 신뢰 확인이 저장되지 않아 시작할 때마다 같은 화면이 다시 나옵니다. 그래서 홈 폴더에서 바로 시작하지 않습니다.

1. 아래 명령을 붙여 넣고 Enter를 누릅니다. 이 명령은 홈 폴더 아래에 연습용 폴더 `cca-lab/prework`를 만들고 그 폴더로 이동한 뒤 Claude Code를 시작합니다.

macOS:

```
mkdir -p ~/cca-lab/prework && cd ~/cca-lab/prework && claude
```

Windows(PowerShell):

```
New-Item -ItemType Directory -Force "$HOME\cca-lab\prework"; Set-Location "$HOME\cca-lab\prework"; claude
```

2. 처음 실행하면 로그인을 포함한 첫 설정 화면이 차례로 나옵니다. 로그인 이외의 설정을 묻는 화면에서는 Enter를 눌러 처음 선택된 값을 그대로 사용합니다. 로그인 방식을 고르는 화면이 나오면 claude.ai 계정(구독 계정)으로 로그인하는 항목을 고릅니다. Console, API 키, `3rd-party platform`이 들어간 항목은 이 과정에서 쓰지 않으므로 고르지 않습니다.
3. 로그인 단계에서 브라우저 창이 열립니다. 팀 관리자가 초대한 claude.ai 계정으로 로그인합니다. 브라우저가 열리지 않으면 터미널에서 `c`를 눌러 로그인 주소를 복사한 뒤 브라우저에 붙여 넣습니다. 브라우저가 로그인 코드를 보여 주면 터미널의 `Paste code here if prompted`에 붙여 넣습니다. 로그인이 끝나면 터미널에 `Login successful` 메시지와 함께 Enter를 누르라는 안내가 나옵니다.
4. 폴더를 신뢰하는지 묻는 화면이 나옵니다. 화면은 `Accessing workspace:`와 `Quick safety check`로 시작하고 그 아래에 `No, exit`와 `Yes, I trust this folder` 두 항목이 있습니다. 처음 선택된 항목은 Claude Code를 끝내는 `No, exit`입니다. 아래 방향키(`↓`)를 한 번 눌러 선택을 `Yes, I trust this folder`로 옮긴 뒤 Enter를 누릅니다. 이 폴더는 방금 만든 빈 연습용 폴더이므로 신뢰해도 됩니다. 실수로 Claude Code를 끝냈다면 `claude`를 다시 입력합니다. 같은 폴더에서 다시 시작할 때는 이 화면이 나오지 않습니다.
5. 화면 아래에 입력창과 상태 표시줄이 보이면 Claude Code가 시작된 것입니다.

로그인 화면과 첫 설정 화면의 문구와 순서는 버전과 계정에 따라 다를 수 있습니다. 4단계에는 Claude Code 2.1.318에서 확인한 신뢰 확인 화면의 문구를 적었습니다. 2~3단계의 로그인과 첫 설정 화면은 공식 문서의 설명을 참고해 적었습니다. 화면이 이 문서와 다르면 사진을 찍어 강사에게 보냅니다.

로그인 여부는 Claude Code에서 `/status`를 입력해 확인합니다. `/status`를 입력하면 버전, 모델, 로그인한 계정을 보여 주는 화면이 열립니다. Claude Code 2.1.318의 Team 계정에서는 `Login method:` 줄에 `Claude Team account`가 표시되었습니다. 확인했으면 `Esc`로 화면을 닫고 이어서 7절의 `/usage`를 입력해 봅니다. 마지막으로 `/exit`를 입력해서 Claude Code를 끝냅니다. 다른 계정으로 로그인했다면 Claude Code 안에서 `/logout`을 입력한 뒤 `claude`를 다시 실행해서 로그인합니다.

> 출처: [Authentication](https://code.claude.com/docs/en/authentication.md) (확인: 2026-12-03)
> 출처: [Advanced setup](https://code.claude.com/docs/en/setup.md) (확인: 2026-12-03)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-03)
> 출처: [Security](https://code.claude.com/docs/en/security.md) (확인: 2026-12-03)

## 4. 과정 자료를 내려받아 정해진 위치에 두기

강사가 나누어 준 과정 자료 묶음(압축 파일)을 홈 폴더 아래의 `cca-f` 폴더에 풉니다. 모든 실습 안내서의 명령은 이 위치를 기준으로 작성했습니다.

1. 홈 폴더에 `cca-f`라는 폴더를 만듭니다. macOS의 홈 폴더는 Finder의 사용자 이름 폴더(`/Users/사용자이름`)이고 Windows의 홈 폴더는 `C:\Users\사용자이름`입니다.
2. 압축 파일을 그 폴더 안에 풉니다. 풀고 나면 `cca-f` 바로 아래에 `course` 폴더가 있어야 합니다. `cca-f\cca-f\course`처럼 폴더가 한 겹 더 생겼다면 안쪽 폴더의 내용을 바깥으로 옮깁니다.
3. 아래 명령으로 실습 저장소가 제자리에 있는지 확인합니다. 이 명령은 실습 저장소 폴더의 목록을 보여 줍니다. `README.md`, `data`, `docs`, `scripts`, `src`, `tests`가 보이면 됩니다.

macOS:

```
ls ~/cca-f/course/labs/starter
```

Windows(PowerShell):

```
ls "$HOME\cca-f\course\labs\starter"
```

다른 위치에 풀었다면, 실습 안내서의 명령에서 `~/cca-f`(Windows는 `$HOME\cca-f`)를 실제 위치로 바꿔서 입력해야 합니다. 실습할 때 쓰는 작업 폴더는 3절에서 만든 `~/cca-lab` 아래에 1회차 실습 안내서의 명령으로 만듭니다. 과정 자료 묶음 안의 파일은 직접 고치지 않습니다.

## 5. Python이 설치되어 있는지 확인하기

실습 저장소는 Python(프로그래밍 언어)으로 만든 작은 프로그램입니다. 수강생이 Python 코드를 쓰지는 않지만 Claude Code가 테스트와 스크립트를 실행하려면 Python 3.9 이상이 필요합니다. 아래 명령으로 버전을 확인합니다.

macOS:

```
python3 --version
```

Windows(PowerShell):

```
py -3 --version
```

`Python 3.12.4`처럼 3.9 이상의 버전이 나오면 됩니다. Windows에서 `py`를 찾을 수 없다는 오류가 나오면 `python --version`도 입력해 봅시다.

### 설치되어 있지 않을 때

- macOS: [python.org의 macOS 다운로드 페이지](https://www.python.org/downloads/macos/)에서 최신 버전의 설치 파일(`.pkg`)을 내려받아 두 번 클릭하고 설치 화면의 안내대로 진행합니다. 설치가 끝나면 터미널을 새로 열고 `python3 --version`을 다시 입력합니다.
- Windows: Python 공식 문서는 Python install manager로 설치하도록 안내합니다. Microsoft Store 앱에서 Python install manager를 찾아 설치하거나, [python.org의 다운로드 페이지](https://www.python.org/downloads/)에서 내려받아 설치합니다. 설치하면 `python`과 `py` 명령을 쓸 수 있으며 `py -3`처럼 3으로 시작하는 버전을 지정할 수 있습니다. 설치 뒤 처음 실행할 때 폴더를 PATH에 더할지 묻는 안내가 나올 수 있으며 안내에 따라 진행합니다.

> 출처: [Using Python on macOS](https://docs.python.org/3/using/mac.html) (확인: 2026-12-03)
> 출처: [Using Python on Windows](https://docs.python.org/3/using/windows.html) (확인: 2026-12-03)

## 6. 회사 계정의 관리자 설정 확인하기

Team 플랜의 관리자(Owner)는 claude.ai 관리 화면에서 조직 전체의 Claude Code 설정을 배포할 수 있습니다. 이 설정으로 hooks(도구 실행 전후에 정해 둔 명령을 자동으로 실행하는 기능)와 MCP 서버(외부 기능을 Claude Code의 도구로 연결하는 서버)의 사용을 막거나, 관리자가 허용한 것만 쓰게 할 수 있습니다. 이 과정에서는 3회차에 MCP 서버를, 4회차에 hooks를 직접 만들어 실습합니다. 회사 설정에서 이를 제한하면 실습을 진행할 수 없습니다.

1. 회사의 Claude 관리자에게 "Claude Code의 관리형 설정(server-managed settings)으로 hooks나 MCP 서버를 제한하고 있는지"를 물어봅니다. 관리자가 확인할 설정 이름은 hooks의 경우 `allowManagedHooksOnly`, `disableAllHooks`이고, MCP 서버의 경우 `allowedMcpServers`, `deniedMcpServers`, `allowManagedMcpServersOnly`입니다.
2. 제한이 있거나 관리자의 답을 받지 못했으면 **1회차 수업 전에** 강사에게 알립니다. 강사는 해당 수강생을 위해 대체 과제를 준비합니다.
3. 회사 보안 정책 때문에 실습 폴더에서 Claude Code가 파일을 읽거나 명령을 실행하지 못하는 경우도 강사에게 미리 알립니다.

> 출처: [Configure server-managed settings](https://code.claude.com/docs/en/server-managed-settings.md) (확인: 2026-12-02)
> 출처: [Control MCP server access for your organization](https://code.claude.com/docs/en/managed-mcp.md) (확인: 2026-12-02)

## 7. 사용량 한도 알아 두기

Team 플랜의 Claude Code에는 일정 시간 단위의 사용량 한도와 주간 한도가 있습니다. Claude Code 안에서 `/usage`를 입력하면 `Current session`(5시간 단위 한도)과 `Current week`(주간 한도)를 몇 퍼센트 썼는지 볼 수 있습니다. 제작자가 측정한 결과 실습 하나에 5시간 한도의 약 3~10%p를 썼으므로, 수업 당일에는 수업 전에 다른 작업으로 한도를 많이 쓰지 않도록 합니다. 실습 1-1에는 수업을 시작할 때 `/usage`로 현재까지의 사용량을 확인하는 단계가 있습니다. `/usage` 화면 위쪽의 `Total cost`는 API 사용자를 위한 금액이며 구독 요금과 관계가 없습니다.

> 출처: [Manage costs effectively](https://code.claude.com/docs/en/costs.md) (확인: 2026-12-03)
> 출처: [Commands](https://code.claude.com/docs/en/commands.md) (확인: 2026-12-03)

## 8. 자가 점검 목록

아래 항목을 모두 확인했으면 1회차 준비가 끝난 것입니다. 하나라도 되지 않으면 수업 전날까지 강사에게 알립니다. 1회차 수업의 첫 10분은 설치와 로그인 문제 해결을 돕는 사전 점검 시간입니다.

- [ ] 터미널(macOS의 터미널 앱, Windows의 PowerShell)을 열고 `pwd`와 `ls`를 실행할 수 있습니다.
- [ ] 새 터미널 창에서 `claude --version`을 입력하면 2.1.318 이상의 버전이 나옵니다.
- [ ] 연습용 폴더(`~/cca-lab/prework`, Windows는 `$HOME\cca-lab\prework`)에서 `claude`를 실행해서 입력창이 있는 화면까지 들어갈 수 있습니다.
- [ ] Claude Code 안에서 `/status`를 입력하면 `Login method`에 Team 계정이 표시됩니다.
- [ ] Claude Code 안에서 `/usage`를 입력해서 사용량 화면을 열고 `Esc`로 닫을 수 있습니다.
- [ ] `/exit`로 Claude Code를 끝낼 수 있습니다.
- [ ] `ls ~/cca-f/course/labs/starter`(Windows는 `ls "$HOME\cca-f\course\labs\starter"`)로 실습 저장소의 목록이 보입니다.
- [ ] `python3 --version`(Windows는 `py -3 --version`)으로 Python 3.9 이상이 확인됩니다.
- [ ] 회사의 관리자 설정이 hooks와 MCP 서버를 제한하는지 확인했고 제한이 있거나 모르면 강사에게 알렸습니다.
- [ ] (Windows) Git for Windows를 설치했거나, 설치하지 않았다는 사실을 강사에게 알렸습니다.

## 9. 3회차 전에 확인할 것

3회차에는 강사가 나누어 주는 작은 MCP 서버(외부 기능을 Claude Code의 도구로 연결하는 프로그램)를 Claude Code에 연결합니다. 이 서버는 Python 표준 기능만으로 동작하므로, 5절에서 확인한 Python 3.9 이상 외에 따로 설치할 것은 없습니다. 2회차가 끝나면 3회차 전에 아래 항목을 확인합니다.

- [ ] `python3 --version`(Windows는 `py -3 --version`)으로 확인한 버전이 3.9 이상입니다.
- [ ] 회사의 관리자 설정이 MCP 서버를 제한하지 않는다는 답을 받았습니다(6절). 제한이 있거나 답을 받지 못했으면 3회차 전에 강사에게 알립니다.
- [ ] (Windows) `py -3 --version`은 되는데 `python3 --version`이 되지 않으면 3회차 전에 강사에게 알립니다. 실습 3-1의 서버 설정이 `python3`로 서버를 실행하기 때문입니다.

### 심화 과제를 할 수강생만: Python 3.10 이상과 uv

실습 3-1의 심화 과제는 공식 MCP Python SDK로 서버를 다시 만들어 보는 개발 직군용 선택 과제이며 Python 3.10 이상과 패키지 관리 도구 uv가 필요합니다. uv는 Python 프로그램이 쓰는 부품(패키지)을 내려받고 실행 환경을 만들어 주는 도구입니다. 이 과제를 하지 않는 수강생은 이 절을 건너뜁니다. 회사 컴퓨터에서는 설치 전에 사내 보안 정책을 확인합니다.

#### Python 3.10 이상

5절의 명령으로 버전을 확인합니다. 3.10 이상이면 그대로 둡니다. 3.9 이하이면 5절의 '설치되어 있지 않을 때'에 나온 방법으로 최신 버전을 설치하고 터미널을 새로 연 뒤 다시 확인합니다.

#### uv 설치

macOS(터미널):

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows(PowerShell):

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

두 명령 모두 uv의 설치 스크립트를 내려받아 실행합니다. Windows 명령의 `-ExecutionPolicy ByPass`는 인터넷에서 받은 스크립트를 이번 한 번만 실행할 수 있게 허용하는 옵션입니다. 회사 컴퓨터에서 이 명령이 막히면 강사에게 알립니다. 설치가 끝나면 터미널을 새로 열고 아래 명령으로 확인합니다. `uv 0.13.12`처럼 버전이 나오면 됩니다.

```
uv --version
```

#### 심화 과제 전 자가 점검(심화 과제를 할 때만)

- [ ] `python3 --version`(Windows는 `py -3 --version`)으로 확인한 버전이 3.10 이상입니다.
- [ ] 새 터미널 창에서 `uv --version`을 실행하면 버전이 표시됩니다.

> 출처: [Installing uv](https://docs.astral.sh/uv/getting-started/installation/) (확인: 2026-12-03)
> 출처: [Build an MCP server (2026-07-28)](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server.md) (확인: 2026-12-02)
