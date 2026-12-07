"""영수증과 주문서 텍스트에서 주문 번호, 날짜, 품목, 합계를 뽑아내는 모듈입니다."""

from pathlib import Path

from src.common.money import parse_amount
from src.extraction import patterns


def extract_fields(text):
    """문서 텍스트 하나에서 필드를 뽑아서 딕셔너리로 돌려줍니다.

    돌려주는 항목은 order_id, date, items, total입니다.
    찾지 못한 항목은 None(품목은 빈 목록)으로 둡니다.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return {
        "order_id": find_order_id(text),
        "date": find_date(text),
        "items": find_items(lines),
        "total": find_total(lines),
    }


def extract_from_file(path):
    """파일 경로를 받아서 그 파일의 텍스트에서 필드를 뽑습니다."""
    text = Path(path).read_text(encoding="utf-8")
    result = extract_fields(text)
    result["source"] = Path(path).name
    return result


def find_order_id(text):
    """텍스트에서 처음 나오는 주문 번호를 돌려줍니다. 없으면 None을 돌려줍니다."""
    match = patterns.ORDER_ID.search(text)
    return match.group(0) if match else None


def find_date(text):
    """텍스트에서 처음 나오는 날짜를 문서에 적힌 그대로 돌려줍니다. 없으면 None을 돌려줍니다."""
    for pattern in patterns.DATE_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(0)
    return None


def is_total_line(line):
    """이 줄이 합계를 적은 줄인지 확인합니다."""
    compact = line.replace(" ", "")
    return any(label in compact for label in patterns.TOTAL_LABELS)


def find_items(lines):
    """금액이 적힌 줄 가운데 합계 줄이 아닌 줄을 품목으로 보고 목록을 만듭니다.

    품목마다 name(이름)과 amount(금액)를 담습니다. 한 줄에 금액이 여러 개 있으면
    마지막 금액을 그 품목의 금액으로 봅니다.
    """
    items = []
    for line in lines:
        amounts = patterns.AMOUNT.findall(line)
        if not amounts or is_total_line(line):
            continue
        items.append({"name": clean_item_name(line), "amount": parse_amount(amounts[-1])})
    return items


def find_total(lines):
    """합계 줄에 적힌 금액을 돌려줍니다. 합계 줄이 여러 개면 마지막 줄을 씁니다."""
    total = None
    for line in lines:
        amounts = patterns.AMOUNT.findall(line)
        if amounts and is_total_line(line):
            total = parse_amount(amounts[-1])
    return total


def clean_item_name(line):
    """품목 줄에서 금액과 수량 표기를 지우고 품목 이름만 남깁니다.

    표 형식('|'로 칸을 나눈 줄)이면 첫 번째 칸을 이름으로 봅니다.
    """
    if "|" in line:
        cells = [cell.strip() for cell in line.split("|") if cell.strip()]
        return cells[0] if cells else ""
    name = patterns.AMOUNT.sub("", line)
    name = name.split("(사은품)")[0]
    name = patterns.QUANTITY.sub("", name.rstrip())
    return name.strip(patterns.NAME_STRIP_CHARS)
