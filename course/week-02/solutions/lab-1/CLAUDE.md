# 다온상점 고객지원 도구 팀 지침

이 파일은 이 저장소에서 일하는 모든 팀원의 Claude Code가 세션을 시작할 때 읽는 프로젝트 지침입니다. 개인 취향(답변 길이, 말투 등)은 이 파일에 적지 않고 각자의 `~/.claude/CLAUDE.md`나 `CLAUDE.local.md`에 적습니다.

## 저장소 개요

- 가상 쇼핑몰 '다온상점'의 고객지원 도구입니다. Python 3.9 이상의 표준 라이브러리만 사용합니다.
- `src/api/`는 문의, 주문, 환불의 업무 규칙이고, `src/extraction/`은 문서에서 정보를 뽑는 기능이며, `src/common/`은 날짜와 금액을 다루는 공용 함수입니다.
- 테스트는 `python3 -m unittest discover -s tests`로 실행합니다. Windows에서 `python3` 명령이 없으면 `py -3 -m unittest discover -s tests`를 사용합니다.

## 팀 규칙

1. 날짜는 ISO 8601 형식(`YYYY-MM-DD`)으로 출력합니다. 날짜를 문자열로 바꿀 때는 `src/common/dates.py`의 `format_date`를 사용하고, 다른 날짜 형식 상수를 새로 만들지 않습니다.
2. 금액은 원 단위 정수로 다룹니다. 소수를 쓰지 않으며, 화면에 보여 줄 때만 `src/common/money.py`의 `format_won`으로 바꿉니다.
3. 환불과 관련된 코드나 안내문을 바꾸기 전에 아래에서 가져온 환불 정책의 해당 조항을 확인하고, 근거로 삼은 조항 번호를 답변에 적습니다.
4. 고객 전화번호와 이메일은 아래에서 가져온 개인정보 취급 지침에 따라 가려서 표시합니다.
5. 코드와 정책 문서가 다르면 코드를 정책에 맞춥니다. 정책 문서(`docs/policies/`)는 사람의 승인 없이 고치지 않습니다.
6. 코드를 바꾼 뒤에는 테스트를 실행하고, 통과와 실패 개수를 보고합니다.

## 업무 기준 문서

모든 작업에 필요한 정책 두 개는 아래 줄에서 가져옵니다.

@docs/policies/refund-policy.md
@docs/policies/privacy.md

배송 기준(`docs/policies/shipping-policy.md`)과 에스컬레이션 기준(`docs/policies/escalation.md`)은 매번 필요하지 않으므로 가져오지 않습니다. 배송이나 담당자 인계를 다룰 때 해당 파일을 직접 읽습니다.
