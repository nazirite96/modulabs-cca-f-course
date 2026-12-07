"""날짜를 읽고, 문자열로 바꾸고, 두 날짜를 비교하는 함수를 모아 둔 모듈입니다."""

from datetime import date, datetime

# 이 도구가 읽을 수 있는 날짜 형식의 목록입니다. 위에서부터 차례로 시도합니다.
INPUT_FORMATS = (
    "%Y-%m-%d",
    "%Y-%m-%d %H:%M",
    "%Y.%m.%d",
    "%m/%d/%Y",
    "%Y년 %m월 %d일",
)


def parse_date(value):
    """날짜 문자열이나 date 객체를 받아서 date 객체로 바꿉니다.

    INPUT_FORMATS에 적힌 형식을 차례로 시도합니다. 어느 형식에도 맞지 않으면
    ValueError를 일으킵니다.
    """
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    cleaned = " ".join(str(value).split())
    for fmt in INPUT_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError("날짜 형식을 읽을 수 없습니다: {}".format(value))


def format_date(value):
    """날짜를 'YYYY-MM-DD' 형식의 문자열로 바꿉니다."""
    return parse_date(value).strftime("%Y-%m-%d")


def days_between(start, end):
    """start부터 end까지 며칠이 지났는지 정수로 돌려줍니다.

    end가 start보다 앞서면 음수를 돌려줍니다.
    """
    return (parse_date(end) - parse_date(start)).days


def is_within_days(start, end, limit):
    """end가 start로부터 limit일 이내인지 확인합니다.

    이내이면 True를, 기간을 벗어났거나 end가 start보다 앞서면 False를 돌려줍니다.
    """
    return 0 <= days_between(start, end) < limit
