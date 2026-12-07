"""문의 분류 결과를 강사가 나누어 준 정답표와 비교하는 채점 도구입니다.

사용법(작업 폴더에서):
    python3 materials/score_triage.py results/round-1.json ../keys/triage-key.json

- 결과 파일은 문의마다 ticket_id, category, urgency, reason을 담은 JSON 배열입니다.
- 이 파일에는 정답이 들어 있지 않습니다. 정답표는 강사가 실습 도중에 나누어 줍니다.
Python 3.9 이상의 표준 라이브러리만 사용합니다.
"""

import json
import sys
from pathlib import Path


def load_result(path):
    """결과 파일을 읽습니다. 앞뒤에 ``` 표시가 있어도 읽습니다."""
    text = path.read_text(encoding="utf-8").strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("tickets") or data.get("results") or []
    return {row.get("ticket_id"): row for row in data if isinstance(row, dict)}


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    result_path, key_path = Path(sys.argv[1]), Path(sys.argv[2])
    for path in (result_path, key_path):
        if not path.exists():
            print("파일을 찾을 수 없습니다: {}".format(path))
            return 1
    try:
        rows = load_result(result_path)
    except (json.JSONDecodeError, AttributeError) as exc:
        print("결과 파일을 JSON으로 읽을 수 없습니다: {}".format(exc))
        return 1
    key = json.loads(key_path.read_text(encoding="utf-8"))
    answers = key["tickets"]
    excluded = set(key.get("excluded", []))

    urgency_ok, category_ok, total = 0, 0, 0
    false_urgent, missed_urgent, wrong_category, missing = [], [], [], []
    for ticket_id, answer in answers.items():
        if ticket_id in excluded:
            continue
        total += 1
        row = rows.get(ticket_id)
        if row is None:
            missing.append(ticket_id)
            continue
        urgency = str(row.get("urgency", "")).strip().lower()
        category = str(row.get("category", "")).strip().lower()
        reason = str(row.get("reason", ""))[:80]
        if urgency == answer["urgency"]:
            urgency_ok += 1
        elif urgency == "urgent":
            false_urgent.append("{}  {}".format(ticket_id, reason))
        else:
            missed_urgent.append("{}  urgency={}  {}".format(ticket_id, urgency or "(없음)", reason))
        if category in answer["category"]:
            category_ok += 1
        else:
            wrong_category.append("{}  category={}  {}".format(ticket_id, category or "(없음)", reason))

    picked = sorted(t for t, r in rows.items() if str(r.get("urgency", "")).lower() == "urgent" and t not in excluded)
    print("채점: {}  (정답표: {}, 채점한 문의 {}건)".format(result_path, key_path.name, total))
    print("urgent로 고른 문의 {}건: {}".format(len(picked), ", ".join(picked) or "없음"))
    print("urgency 일치: {}/{}".format(urgency_ok, total))
    print("category 일치: {}/{}".format(category_ok, total))
    print()
    print("[urgent가 아닌데 urgent로 고른 문의(오탐)]")
    for line in false_urgent or ["없음"]:
        print("  " + line)
    print("[urgent인데 고르지 않은 문의(누락)]")
    for line in missed_urgent or ["없음"]:
        print("  " + line)
    print("[category가 다른 문의]")
    for line in wrong_category or ["없음"]:
        print("  " + line)
    if missing:
        print("[결과 파일에 없는 문의] " + ", ".join(missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
