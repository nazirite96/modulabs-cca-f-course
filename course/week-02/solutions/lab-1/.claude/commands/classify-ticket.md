---
description: 고객 문의 한 건을 팀 기준(분류, 섞인 사안, 에스컬레이션 조건)으로 분류합니다.
argument-hint: "[문의 번호, 예: T-012]"
disable-model-invocation: true
allowed-tools: Read Grep Bash(python3 scripts/process_ticket.py *)
---

문의 $ARGUMENTS 한 건을 아래 순서로 분류합니다. 파일은 고치지 않습니다.

1. `python3 scripts/process_ticket.py $ARGUMENTS`를 실행해서 문의 내용과 관련 주문을 확인합니다. 명령을 실행할 수 없으면 `data/tickets/tickets.json`에서 해당 문의를 읽습니다.
2. `docs/policies/escalation.md`를 읽고 조건 E1~E5에 해당하는지 하나씩 확인합니다.
3. 문의 안에 요청이 여러 개이면 요청마다 나누어 분류합니다.
4. 아래 형식으로만 답합니다. 표 밖에 다른 설명을 붙이지 않습니다.

| 항목 | 내용 |
|---|---|
| 문의 번호 | |
| 요청 | 요청이 여러 개이면 번호를 붙여 나열 |
| 분류 | 요청마다 환불, 교환, 배송, 일반 가운데 하나 |
| 스크립트 분류와 같은가 | 같음 또는 다름(다르면 이유 한 줄) |
| 에스컬레이션 | 해당하는 조건 번호(E1~E5)와 근거 문장, 없으면 '없음' |
| 근거 문서 | 판단에 사용한 정책 문서와 조항 번호 |
