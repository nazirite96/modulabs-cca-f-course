"""주문 정보를 조회하는 기능을 담은 모듈입니다."""

from src.api.store import load_orders
from src.common.dates import parse_date

# 상담 화면에 주문 날짜를 보여 줄 때 쓰는 형식입니다.
DISPLAY_DATE_FORMAT = "%Y.%m.%d"

# 데이터에 저장된 주문 상태 코드와 상담원이 읽는 한국어 이름의 대응입니다.
STATUS_LABELS = {
    "received": "주문 접수",
    "shipping": "배송 중",
    "delivered": "배송 완료",
    "cancelled": "주문 취소",
}


def get_order(key):
    """주문 정보를 찾아서 돌려줍니다.

    찾은 주문을 상담에 쓰기 좋은 형태로 정리해서 돌려줍니다.
    찾지 못하면 None을 돌려줍니다.
    """
    for order in load_orders():
        if order["order_id"] == key:
            return summarize_order(order)
    return None


def find_orders(key):
    """주문 정보를 찾아서 돌려줍니다.

    찾은 주문을 상담에 쓰기 좋은 형태로 정리해서 목록으로 돌려줍니다.
    찾지 못하면 빈 목록을 돌려줍니다.
    """
    return [
        summarize_order(order)
        for order in load_orders()
        if order["customer_id"] == key
    ]


def summarize_order(order):
    """주문 원본 데이터에서 상담에 필요한 항목만 골라서 정리합니다."""
    return {
        "order_id": order["order_id"],
        "customer_id": order["customer_id"],
        "status": order["status"],
        "status_label": STATUS_LABELS.get(order["status"], order["status"]),
        "order_date": to_display_date(order["order_date"]),
        "delivered_date": to_display_date(order.get("delivered_date")),
        "items": [summarize_item(item) for item in order["items"]],
        "total": order["total"],
    }


def summarize_item(item):
    """주문 품목 하나를 이름, 수량, 금액(단가 × 수량)으로 정리합니다."""
    return {
        "name": item["name"],
        "quantity": item["quantity"],
        "amount": item["unit_price"] * item["quantity"],
    }


def to_display_date(value):
    """날짜를 상담 화면에 보여 줄 형식으로 바꿉니다. 값이 없으면 None을 돌려줍니다."""
    if not value:
        return None
    return parse_date(value).strftime(DISPLAY_DATE_FORMAT)
