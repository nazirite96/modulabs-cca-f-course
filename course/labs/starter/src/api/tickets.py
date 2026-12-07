"""고객 문의를 접수하고, 문의 내용을 보고 분류하는 모듈입니다."""

from src.api.store import load_tickets
from src.common.dates import format_date

# 문의 한 건에 반드시 있어야 하는 항목입니다.
REQUIRED_FIELDS = ("ticket_id", "received_at", "customer_id", "subject", "body")

# 분류 이름과, 그 분류로 판단하는 단어의 목록입니다. 위에서부터 차례로 검사합니다.
CATEGORY_KEYWORDS = (
    ("refund", ("환불", "반품", "돌려")),
    ("exchange", ("교환",)),
    ("shipping", ("배송", "도착", "발송", "택배")),
)

# 분류 이름과 상담원이 읽는 한국어 이름의 대응입니다.
CATEGORY_LABELS = {
    "refund": "환불",
    "exchange": "교환",
    "shipping": "배송",
    "general": "일반",
}


class TicketError(Exception):
    """문의를 접수할 수 없을 때 일으키는 예외입니다."""


def receive_ticket(raw):
    """문의 원본을 검사하고, 상담에 쓰기 좋은 형태로 정리해서 돌려줍니다.

    필수 항목이 빠져 있으면 TicketError를 일으킵니다.
    """
    missing = [field for field in REQUIRED_FIELDS if not raw.get(field)]
    if missing:
        raise TicketError("필수 항목이 없습니다: {}".format(", ".join(missing)))
    return {
        "ticket_id": raw["ticket_id"],
        "customer_id": raw["customer_id"],
        "order_id": raw.get("order_id"),
        "channel": raw.get("channel", "웹"),
        "received_date": format_date(raw["received_at"]),
        "subject": raw["subject"],
        "body": raw["body"],
        "category": classify_ticket(raw["subject"] + " " + raw["body"]),
    }


def classify_ticket(text):
    """문의 내용에 들어 있는 단어를 보고 분류 이름 하나를 돌려줍니다.

    어느 분류의 단어도 없으면 'general'을 돌려줍니다.
    """
    for category, keywords in CATEGORY_KEYWORDS:
        if any(keyword in text for keyword in keywords):
            return category
    return "general"


def get_ticket(ticket_id):
    """문의 번호로 문의 한 건을 찾아서 접수 형태로 돌려줍니다. 찾지 못하면 None을 돌려줍니다."""
    for raw in load_tickets():
        if raw["ticket_id"] == ticket_id:
            return receive_ticket(raw)
    return None


def list_tickets():
    """모든 문의를 접수 형태로 정리해서 목록으로 돌려줍니다."""
    return [receive_ticket(raw) for raw in load_tickets()]


def mask_phone(phone):
    """전화번호의 가운데 자리를 '****'로 가립니다. 예: 010-0000-1001 → 010-****-1001"""
    parts = phone.split("-")
    if len(parts) != 3:
        return "***"
    return "{}-****-{}".format(parts[0], parts[2])


def summarize_ticket(ticket, customer=None):
    """문의 한 건을 상담원이 읽기 쉬운 여러 줄의 문자열로 정리합니다."""
    lines = [
        "[{}] {}".format(ticket["ticket_id"], ticket["subject"]),
        "접수일: {} / 채널: {}".format(ticket["received_date"], ticket["channel"]),
        "분류: {}".format(CATEGORY_LABELS[ticket["category"]]),
        "관련 주문: {}".format(ticket["order_id"] or "없음"),
    ]
    if customer:
        lines.append(
            "고객: {} ({})".format(customer["name"], mask_phone(customer["phone"]))
        )
    lines.append("내용: {}".format(ticket["body"]))
    return "\n".join(lines)
