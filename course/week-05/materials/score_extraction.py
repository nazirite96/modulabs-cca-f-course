"""추출 결과를 강사가 나누어 준 정답표와 비교해서 문서 유형별, 필드별 정확도를 보여 주는 채점 도구입니다.

사용법(작업 폴더에서):
    python3 materials/score_extraction.py ../keys/extraction-key.json results materials/premade
    python3 materials/score_extraction.py --no-retry ../keys/extraction-key.json results materials/premade

- 첫 인자는 정답표 파일, 나머지는 결과 폴더입니다. 같은 문서가 여러 폴더에 있으면 앞에 적은 폴더의 결과를 씁니다.
- 어느 폴더에든 <문서>.retry.json이 있으면 <문서>.json 대신 그 재추출 결과를 씁니다.
  --no-retry를 붙이면 재추출 결과를 쓰지 않고 첫 추출 결과로 채점합니다.
- 이 파일에는 정답이 들어 있지 않습니다. 정답표는 강사가 실습 도중에 나누어 줍니다.
Python 3.9 이상의 표준 라이브러리만 사용합니다.
"""

import json
import sys
from pathlib import Path

FIELDS = [
    "document_type", "order_id", "order_date", "customer_name", "payment_method",
    "line_items", "stated_total", "calculated_total", "conflict_detected",
]
TYPE_NAMES = {
    "receipt": "영수증", "order_form": "주문서", "order_email": "주문 메일", "statement": "거래명세서",
}


def squeeze(text):
    return "".join(str(text).split())


def same_lines(result_lines, key_lines):
    """금액 줄이 같은지 비교합니다. 상품 이름은 결과의 줄 이름에 정답 이름이 들어 있으면 같다고 봅니다."""
    if not isinstance(result_lines, list) or len(result_lines) != len(key_lines):
        return False
    remaining = list(result_lines)
    for key in key_lines:
        found = None
        for line in remaining:
            if not isinstance(line, dict):
                continue
            if line.get("line_type") != key["line_type"] or line.get("amount") != key["amount"]:
                continue
            if key["line_type"] in ("product", "gift"):
                label = squeeze(line.get("description", line.get("name", "")))
                if squeeze(key["name"]) not in label:
                    continue
            found = line
            break
        if found is None:
            return False
        remaining.remove(found)
    return True


def load_results(folders, use_retry):
    """폴더에서 문서별 결과를 읽습니다. {문서 이름: (결과, 파일 경로)}"""
    folders = [Path(folder) for folder in folders]
    for folder in folders:
        if not folder.is_dir():
            print("결과 폴더를 찾을 수 없습니다: {}".format(folder))
    folders = [folder for folder in folders if folder.is_dir()]
    retries = {}
    for folder in folders:
        for path in sorted(folder.glob("*.retry.json")):
            if use_retry:
                retries.setdefault(path.name[:-len(".retry.json")], path)
    chosen = {}
    for folder in folders:
        for path in sorted(folder.glob("*.json")):
            if path.name.endswith(".check.json") or path.name.endswith(".retry.json"):
                continue
            name = path.name[:-5]
            if name in chosen:
                continue
            use = retries.get(name, path)
            try:
                chosen[name] = (json.loads(use.read_text(encoding="utf-8")), use)
            except (OSError, json.JSONDecodeError):
                print("읽을 수 없는 결과 파일을 건너뜁니다: {}".format(use))
    return chosen


def main():
    args = sys.argv[1:]
    use_retry = "--no-retry" not in args
    args = [arg for arg in args if arg != "--no-retry"]
    if len(args) < 2:
        print(__doc__)
        return 1
    key_path = Path(args[0])
    if not key_path.exists():
        print("정답표 파일을 찾을 수 없습니다: {}".format(key_path))
        return 1
    key = json.loads(key_path.read_text(encoding="utf-8"))["documents"]
    results = load_results(args[1:], use_retry)

    by_type = {}
    by_field = {field: [0, 0] for field in FIELDS}
    wrong = []
    missing = []
    for name, answer in key.items():
        if name not in results:
            missing.append(name)
            continue
        data, path = results[name]
        doc_type = TYPE_NAMES.get(answer["document_type"], answer["document_type"])
        stats = by_type.setdefault(doc_type, [0, 0, 0])
        stats[2] += 1
        for field in FIELDS:
            if field == "line_items":
                ok = same_lines(data.get("line_items"), answer["line_items"])
            else:
                ok = field in data and data[field] == answer[field]
            by_field[field][1] += 1
            stats[1] += 1
            if ok:
                by_field[field][0] += 1
                stats[0] += 1
            else:
                shown = data.get(field, "(필드 없음)")
                if field == "line_items":
                    shown = "금액 줄 {}개".format(len(shown)) if isinstance(shown, list) else shown
                wrong.append("{:<14} {:<18} 결과: {}  ({})".format(name, field, json.dumps(shown, ensure_ascii=False), path))

    print("정답표: {}  채점한 문서: {}건  ({})".format(
        key_path.name, sum(v[2] for v in by_type.values()),
        "재추출 결과가 있으면 재추출 결과로 채점" if use_retry else "첫 추출 결과로 채점"))
    if missing:
        print("결과가 없는 문서: {}".format(", ".join(missing)))
    print()
    print("[문서 유형별 정확도] (맞은 필드 수 / 검사한 필드 수)")
    for doc_type, stats in by_type.items():
        print("  {:<8} 문서 {}건  {}/{}  {:.0f}%".format(doc_type, stats[2], stats[0], stats[1], 100.0 * stats[0] / stats[1]))
    print()
    print("[필드별 정확도] (맞은 문서 수 / 검사한 문서 수)")
    for field, (right, total) in by_field.items():
        if total:
            print("  {:<18} {}/{}  {:.0f}%".format(field, right, total, 100.0 * right / total))
    total_right = sum(v[0] for v in by_field.values())
    total_all = sum(v[1] for v in by_field.values())
    if total_all:
        print()
        print("[전체] {}/{}  {:.1f}%".format(total_right, total_all, 100.0 * total_right / total_all))
    print()
    print("[정답과 다른 값]")
    for line in wrong or ["  없음"]:
        print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
