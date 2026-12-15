# Claude 에이전트 설계 실무 과정 (CCA-F 범위 기반): 수강생용 자료

> 이 과정은 Anthropic과 관계가 없는 비공식 과정입니다. Anthropic이 제공하거나 인증한 교육 과정이 아니며 수료가 자격증 취득이나 응시 자격을 의미하지 않습니다.

이 저장소는 6주 과정의 수강생에게 나누어 주는 과정 자료 묶음입니다. 교안, 실습 안내서, 퀴즈, 그리고 실습에 쓰는 저장소와 입력 자료가 들어 있습니다. 과정의 목적, 수강 대상, 사전 요건은 [`course/README.md`](course/README.md)에 있습니다.

## 웹에서 읽기

교안을 회차별로 읽는 화면이 있습니다. 강의 본문에는 핵심 개념을 그린 그림 60장이 함께 들어 있습니다. 그림은 단계나 항목을 눌러 가며 볼 수 있고, 흐름도는 상자를 눌러서 이어지는 길을 따라갈 수 있습니다.

- https://nazirite96.github.io/modulabs-cca-f-course/
- 모의고사: https://nazirite96.github.io/modulabs-cca-f-course/exam.html (과정 퀴즈 60문항을 공식 시험 형식인 60문항, 120분으로 풉니다.)

GitHub에서 마크다운 파일을 바로 열어도 같은 글을 읽을 수 있습니다. 다만 그림은 위 화면에만 있습니다.

## 자료를 받아서 정해진 위치에 두기

모든 실습 안내서의 명령은 과정 자료가 홈 폴더 아래의 `cca-f` 폴더에 있다고 가정합니다. 자료를 받은 뒤에는 `cca-f` 바로 아래에 `course` 폴더가 있어야 합니다. 아래 두 방법 가운데 하나를 고릅니다.

### 방법 1. 압축 파일로 받기

Git을 설치하지 않아도 되는 방법입니다.

1. 이 페이지의 위쪽에 있는 초록색 **Code** 버튼을 누르고 **Download ZIP**을 고릅니다.
2. 받은 압축 파일을 풉니다. `modulabs-cca-f-course-main`이라는 폴더가 생깁니다.
3. 이 폴더의 이름을 `cca-f`로 바꾸고 홈 폴더로 옮깁니다. macOS의 홈 폴더는 `/Users/사용자이름`이고 Windows의 홈 폴더는 `C:\Users\사용자이름`입니다.

### 방법 2. Git으로 받기

macOS의 터미널이나 Windows의 Git Bash에서는 아래 명령을 입력합니다.

```
git clone https://github.com/nazirite96/modulabs-cca-f-course.git ~/cca-f
```

Windows의 PowerShell에서는 아래 명령을 입력합니다.

```
git clone https://github.com/nazirite96/modulabs-cca-f-course.git "$HOME\cca-f"
```

자료가 갱신되었다는 안내를 받으면 `cca-f` 폴더에서 `git pull`을 실행해서 새 내용을 받습니다.

### 제자리에 있는지 확인하기

아래 명령은 실습 저장소 폴더의 목록을 보여 줍니다. `README.md`, `data`, `docs`, `scripts`, `src`, `tests`가 보이면 됩니다.

macOS:

```
ls ~/cca-f/course/labs/starter
```

Windows(PowerShell):

```
dir "$HOME\cca-f\course\labs\starter"
```

Claude Code의 설치와 로그인을 포함한 준비 과정 전체는 [`course/prework.md`](course/prework.md)에 있습니다. 사전 학습 자료의 4절에 나오는 '과정 자료 묶음'이 이 저장소입니다.

## 읽는 순서

| 순서 | 문서 | 내용 |
|---|---|---|
| 1 | [`course/README.md`](course/README.md) | 과정의 목적, 수강 대상, 회차 구성, 사전 요건 |
| 2 | [`course/prework.md`](course/prework.md) | 첫 회차 전에 마치는 사전 학습 자료 |
| 3 | [`course/syllabus.md`](course/syllabus.md) | 회차별 학습 목표와 실습 설계 |
| 4 | `course/week-0N/lesson.md` | 회차별 강의 본문 |
| 5 | `course/week-0N/lab-1.md`, `lab-2.md` | 회차별 실습 안내서 |
| 6 | `course/week-0N/quiz.md` | 회차별 퀴즈 |
| 필요할 때 | [`course/glossary.md`](course/glossary.md) | 용어집과 개념 대응표 |

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `course/week-01/` ~ `course/week-06/` | 회차별 강의 본문, 실습 안내서, 퀴즈, 실습에 쓰는 입력 자료(`materials/`) |
| `course/labs/starter/` | 실습 저장소입니다. 가상의 온라인 쇼핑몰 '다온상점'의 고객지원 도구가 들어 있습니다. |
| `course/labs/checkpoints/` | 앞 회차를 끝내지 못한 수강생도 실습을 시작할 수 있게 하는 회차별 시작 상태입니다. |
| `course/week-02/solutions/lab-1/` | 실습 2-1의 완성본입니다. 3회차와 4회차의 실습이 이 폴더를 복사해서 시작합니다. |
| `course/mapping.md`, `course/sources.md` | 과업 진술문 대응표, 교안에 사용한 출처 목록 |
| `docs/` | 웹에서 읽는 화면 |

다온상점과 고객, 주문, 문의, 접속 토큰은 모두 실습을 위해 만든 가상의 자료입니다.

## 이 저장소에 없는 것

실습의 풀이, 판단 질문의 모범 답안, 채점에 쓰는 정답표는 이 저장소에 없습니다. 이 자료는 수업 중 정해진 시점에 강사가 나누어 줍니다. 실습 안내서에서 `course/week-02/solutions/lab-1/`이 아닌 `solutions/` 경로가 나오면 그때 받는 파일을 가리킵니다.

## 이용 허락

이 저장소의 자료는 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko) 조건으로 이용할 수 있습니다. 출처를 밝히고, 영리 목적으로 쓰지 않으며, 고친 자료는 같은 조건으로 공유해야 합니다. 이 조건은 이 과정에서 새로 만든 자료에 적용됩니다. 교안이 인용한 공식 문서의 문장과 제품 이름, 상표의 권리는 각 권리자에게 있습니다. 자세한 내용은 [`LICENSE`](LICENSE)에 있습니다.
