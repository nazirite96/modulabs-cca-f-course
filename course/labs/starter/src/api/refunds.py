"""환불 요청이 조건에 맞는지 확인하고 환불을 처리하는 모듈입니다.

환불 조건은 docs/policies/refund-policy.md를 따릅니다.
"""

from src.api.orders import get_order
from src.common.dates import is_within_days, parse_date
from src.common.money import format_won

# 배송 완료일로부터 환불을 신청할 수 있는 기간(일)입니다.
REFUND_WINDOW_DAYS = 14

# 환불 처리 결과에 처리 날짜를 적을 때 쓰는 형식입니다.
PROCESSED_DATE_FORMAT = "%m/%d/%Y"

# 이번 실행에서 처리한 환불 기록입니다. 프로그램을 끝내면 사라집니다.
_refund_log = []


class RefundError(Exception):
    """환불을 처리할 수 없을 때 일으키는 예외입니다."""


def check_refund_eligibility(order, today):
    """주문이 환불을 받을 수 있는 상태인지 확인합니다.

    배송이 끝나지 않았거나 신청 기간이 지났으면 RefundError를 일으킵니다.
    """
    if order["status"] != "delivered":
        raise RefundError("배송이 완료된 주문만 환불할 수 있습니다.")
    if not is_within_days(order["delivered_date"], today, REFUND_WINDOW_DAYS):
        raise RefundError(
            "환불 신청 기간(배송 완료 후 {}일)이 지났습니다.".format(REFUND_WINDOW_DAYS)
        )


def validate_refund_amount(order, amount):
    """환불 금액이 0보다 크고 주문 합계를 넘지 않는지 확인합니다.

    조건에 맞지 않으면 RefundError를 일으킵니다.
    """
    if amount <= 0:
        raise RefundError("환불 금액은 0원보다 커야 합니다.")
    if amount > order["total"]:
        raise RefundError(
            "환불 금액이 주문 합계({})를 넘습니다.".format(format_won(order["total"]))
        )


def process_refund(order_id, amount, reason, today):
    """환불 요청 한 건을 처리하고 처리 결과를 돌려줍니다.

    today에는 환불을 신청한 날짜를 넣습니다. 주문을 찾지 못하거나 조건에 맞지 않으면
    RefundError를 일으킵니다.
    """
    order = get_order(order_id)
    if order is None:
        raise RefundError("주문을 찾을 수 없습니다: {}".format(order_id))
    check_refund_eligibility(order, today)
    validate_refund_amount(order, amount)
    return record_refund(order_id, amount, reason, today)


def record_refund(order_id, amount, reason, today):
    """처리한 환불을 기록에 추가하고, 추가한 기록을 돌려줍니다."""
    record = {
        "refund_id": "RF-{:04d}".format(len(_refund_log) + 1),
        "order_id": order_id,
        "amount": amount,
        "reason": reason,
        "status": "approved",
        "processed_at": parse_date(today).strftime(PROCESSED_DATE_FORMAT),
    }
    _refund_log.append(record)
    return record


def list_refunds():
    """이번 실행에서 처리한 환불 기록의 사본을 돌려줍니다."""
    return list(_refund_log)


def clear_refunds():
    """환불 기록을 모두 지웁니다. 테스트를 시작할 때 사용합니다."""
    _refund_log.clear()
