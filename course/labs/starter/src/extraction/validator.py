"""문서에서 뽑아낸 결과에 필요한 항목이 모두 있는지 확인하는 모듈입니다."""

# 추출 결과에 반드시 있어야 하는 항목입니다.
REQUIRED_FIELDS = ("order_id", "date", "items", "total")


def find_missing_fields(result):
    """추출 결과에서 비어 있는 필수 항목의 이름을 목록으로 돌려줍니다."""
    return [field for field in REQUIRED_FIELDS if not result.get(field)]


def is_complete(result):
    """필수 항목이 모두 채워져 있으면 True를 돌려줍니다."""
    return not find_missing_fields(result)


def describe_result(result):
    """추출 결과를 사람이 읽기 쉬운 여러 줄의 문자열로 정리합니다."""
    lines = [
        "주문 번호: {}".format(result.get("order_id") or "(없음)"),
        "날짜: {}".format(result.get("date") or "(없음)"),
        "품목 수: {}".format(len(result.get("items") or [])),
    ]
    for item in result.get("items") or []:
        lines.append("  - {}: {:,}원".format(item["name"], item["amount"]))
    total = result.get("total")
    lines.append("합계: {}".format("{:,}원".format(total) if total is not None else "(없음)"))
    missing = find_missing_fields(result)
    if missing:
        lines.append("비어 있는 항목: {}".format(", ".join(missing)))
    return "\n".join(lines)
