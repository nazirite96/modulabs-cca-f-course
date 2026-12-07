"""고객 문의 한 건을 불러와서 요약, 분류, 관련 주문, 환불 가능 여부를 보여 주는 스크립트입니다.

사용법:
    python3 scripts/process_ticket.py T-001
    python3 scripts/process_ticket.py --all
    python3 scripts/process_ticket.py T-003 --today 2026-11-25
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api.orders import get_order  # noqa: E402
from src.api.refunds import RefundError, check_refund_eligibility  # noqa: E402
from src.api.store import find_customer  # noqa: E402
from src.api.tickets import (  # noqa: E402
    CATEGORY_LABELS,
    get_ticket,
    list_tickets,
    summarize_ticket,
)
from src.common.money import format_won  # noqa: E402


def parse_args():
    """명령줄에서 받은 인자를 읽습니다."""
    parser = argparse.ArgumentParser(description="고객 문의 한 건을 처리해 봅니다.")
    parser.add_argument("ticket_id", nargs="?", help="문의 번호 (예: T-001)")
    parser.add_argument("--all", action="store_true", help="모든 문의를 한 줄씩 보여 줍니다.")
    parser.add_argument("--today", help="환불 조건을 확인할 기준 날짜 (기본값: 문의 접수일)")
    return parser.parse_args()


def print_all_tickets():
    """모든 문의의 번호, 분류, 제목을 한 줄씩 출력합니다."""
    for ticket in list_tickets():
        label = CATEGORY_LABELS[ticket["category"]]
        print("{}  [{}]  {}".format(ticket["ticket_id"], label, ticket["subject"]))


def print_order(order):
    """주문 정보를 출력합니다."""
    print("\n관련 주문 정보")
    print("  주문 번호: {}".format(order["order_id"]))
    print("  주문일: {}".format(order["order_date"]))
    print("  상태: {}".format(order["status_label"]))
    print("  배송 완료일: {}".format(order["delivered_date"] or "-"))
    for item in order["items"]:
        print("  - {} × {}: {}".format(item["name"], item["quantity"], format_won(item["amount"])))
    print("  합계: {}".format(format_won(order["total"])))


def print_refund_check(order, today):
    """주문이 환불 조건에 맞는지 확인한 결과를 출력합니다."""
    try:
        check_refund_eligibility(order, today)
        print("\n환불 조건 확인({} 기준): 환불 가능".format(today))
    except RefundError as error:
        print("\n환불 조건 확인({} 기준): 환불 불가 - {}".format(today, error))


def main():
    """문의 한 건을 불러와서 처리 결과를 출력합니다."""
    args = parse_args()
    if args.all:
        print_all_tickets()
        return 0
    if not args.ticket_id:
        print("문의 번호를 입력해 주세요. 예: python3 scripts/process_ticket.py T-001")
        return 1
    ticket = get_ticket(args.ticket_id)
    if ticket is None:
        print("문의를 찾을 수 없습니다: {}".format(args.ticket_id))
        return 1
    print(summarize_ticket(ticket, find_customer(ticket["customer_id"])))
    order = get_order(ticket["order_id"]) if ticket["order_id"] else None
    if order:
        print_order(order)
        if ticket["category"] == "refund":
            print_refund_check(order, args.today or ticket["received_date"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
