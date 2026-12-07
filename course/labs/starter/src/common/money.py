"""금액 문자열을 숫자로 바꾸고, 숫자를 금액 문자열로 바꾸는 함수를 모아 둔 모듈입니다."""

import re

# 숫자와 마이너스 기호를 뺀 나머지 글자(쉼표, '원', '₩', 공백 등)를 찾습니다.
_NON_NUMERIC = re.compile(r"[^\d-]")


def parse_amount(value):
    """'12,000원', '₩12,000', '-3,000원' 같은 금액 표기를 정수로 바꿉니다.

    정수를 넣으면 그대로 돌려줍니다. 숫자가 하나도 없으면 ValueError를 일으킵니다.
    """
    if isinstance(value, int):
        return value
    cleaned = _NON_NUMERIC.sub("", str(value))
    digits = cleaned.replace("-", "")
    if not digits:
        raise ValueError("금액을 읽을 수 없습니다: {}".format(value))
    amount = int(digits)
    return -amount if cleaned.startswith("-") else amount


def format_won(amount):
    """정수 금액을 '12,000원' 형식의 문자열로 바꿉니다."""
    return "{:,}원".format(amount)


def sum_amounts(amounts):
    """금액 목록의 합계를 정수로 돌려줍니다.

    목록에는 정수와 '12,000원' 같은 문자열을 섞어서 넣을 수 있습니다.
    """
    return sum(parse_amount(amount) for amount in amounts)
