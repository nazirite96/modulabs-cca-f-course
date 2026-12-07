"""주문 한 건에 대해 환불을 처리해 보는 스크립트입니다.

처리 결과는 화면에만 출력하고 파일에는 저장하지 않습니다.

사용법:
    python3 scripts/refund_order.py DA-20261101-0003 18000 --reason "상품 파손" --today 2026-11-10
    python3 scripts/refund_order.py DA-20261113-0010 329000
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api.refunds import RefundError, process_refund  # noqa: E402

# 실습에서 '오늘'로 삼는 기준 날짜입니다. 샘플 데이터가 2026년 11월에 맞춰져 있습니다.
DEFAULT_TODAY = "2026-11-20"


def parse_args():
    """명령줄에서 받은 인자를 읽습니다."""
    parser = argparse.ArgumentParser(description="주문 한 건의 환불을 처리해 봅니다.")
    parser.add_argument("order_id", help="주문 번호 (예: DA-20261101-0003)")
    parser.add_argument("amount", type=int, help="환불 금액 (원, 쉼표 없이 숫자만)")
    parser.add_argument("--reason", default="고객 요청", help="환불 사유")
    parser.add_argument("--today", default=DEFAULT_TODAY, help="신청 날짜 (기본값: 2026-11-20)")
    return parser.parse_args()


def main():
    """환불을 처리하고 결과를 출력합니다."""
    args = parse_args()
    try:
        record = process_refund(args.order_id, args.amount, args.reason, args.today)
    except RefundError as error:
        print("환불을 처리하지 못했습니다: {}".format(error))
        return 1
    print("환불을 처리했습니다.")
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
