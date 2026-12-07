# 6회차 강사 자료

실습 6-1, 6-2와 종합 설계 워크숍에서 수강생에게 수업 전에 나누어 주는 자료입니다. 실습 안내서의 폴더 만들기 명령을 실행하면 이 폴더 전체가 작업 폴더의 `materials/`로 복사됩니다. 정답과 해설은 들어 있지 않습니다.

| 경로 | 쓰는 실습 | 내용 |
|---|---|---|
| `worksheet.md` | 6-1, 6-2 | 판단 기록지. 실습 6-1의 표 1~3과 실습 6-2의 표 4~5 |
| `change-42/request.md` | 6-1 | 고객지원 팀장의 작업 요청서(PR-42) |
| `change-42/PR-42.diff` | 6-1 | 리뷰 대상 변경 묶음입니다. 실습 저장소의 파일 네 개(`src/common/dates.py`, `src/api/orders.py`, `src/api/refunds.py`, `tests/test_refunds.py`)를 고칩니다. |
| `change-42/PR-42-followup.diff` | 6-1 | 리뷰 뒤에 올라온 추가 커밋입니다. 작업 폴더에 적용하지 않고 리뷰만 합니다. |
| `change-42/check_applied.py` | 6-1 | 변경 묶음이 작업 폴더에 그대로 적용되었는지 확인하는 도구입니다. 파일을 읽기만 합니다. Python 3.9 표준 라이브러리만 씁니다. |
| `reports/ops-report-operations-2026-11.md` | 6-2 | 운영팀의 11월 고객지원 운영 보고서(가상 자료) |
| `reports/cs-quality-review-2026-11.md` | 6-2 | 품질관리팀의 11월 CS 품질 점검 보고서(가상 자료) |
| `batch-problems.md` | 6-2 | 배치 처리 판단과 계산 문제, 배치 처리 설계표입니다. 6단계에서 문제 2~4를 풀고 나머지는 과정 정리 뒤의 과제입니다. |
| `workshop-sheet.md` | 6-2 | 종합 설계 워크숍의 업무 상황 카드와 기록지, 다른 조의 설계를 검토하는 항목, 과정을 마친 뒤 쓰는 점검 질문 |

실습 6-2는 이 자료 말고도 실습 저장소의 `data/tickets/tickets.json`(문의 20건)과 6회차 시작 상태(`course/labs/checkpoints/week-06/`)를 씁니다.

`check_applied.py`는 파일 내용의 SHA-256을 비교하므로, `PR-42.diff`나 실습 저장소의 네 파일을 고치면 이 도구의 기대값도 함께 고쳐야 합니다.
