"""src/api/refunds.py의 환불 처리 기능을 확인하는 테스트입니다.

환불 조건은 docs/policies/refund-policy.md에 적혀 있습니다.
"""

import unittest

from src.api.refunds import RefundError, clear_refunds, list_refunds, process_refund


class RefundTest(unittest.TestCase):
    """환불 요청을 승인하거나 거절하는 기능을 확인합니다."""

    def setUp(self):
        """테스트마다 환불 기록을 비우고 시작합니다."""
        clear_refunds()

    def test_refund_approved(self):
        """배송 완료 후 기간 안에 신청한 환불은 승인됩니다."""
        record = process_refund("DA-20261101-0003", 18000, "상품 파손", "2026-11-10")
        self.assertEqual(record["status"], "approved")
        self.assertEqual(record["amount"], 18000)

    def test_refund_is_recorded(self):
        """승인된 환불은 환불 기록에 남습니다."""
        process_refund("DA-20261106-0015", 29000, "색상 상이", "2026-11-14")
        self.assertEqual(len(list_refunds()), 1)

    def test_refund_rejected_for_unknown_order(self):
        """없는 주문은 환불할 수 없습니다."""
        with self.assertRaises(RefundError):
            process_refund("DA-20260101-9999", 1000, "테스트", "2026-11-10")

    def test_refund_rejected_before_delivery(self):
        """배송 중인 주문은 환불할 수 없습니다."""
        with self.assertRaises(RefundError):
            process_refund("DA-20261104-0020", 34000, "단순 변심", "2026-11-10")

    def test_refund_rejected_over_order_total(self):
        """주문 합계보다 많은 금액은 환불할 수 없습니다."""
        with self.assertRaises(RefundError):
            process_refund("DA-20261101-0003", 60000, "상품 파손", "2026-11-10")

    def test_refund_rejected_after_window(self):
        """배송 완료 후 14일이 지나면 환불할 수 없습니다."""
        with self.assertRaises(RefundError):
            process_refund("DA-20261103-0012", 101000, "단순 변심", "2026-11-25")

    def test_refund_allowed_on_last_day(self):
        """배송 완료일로부터 14일째 되는 날에 신청한 환불은 승인됩니다.

        11월 6일에 받은 주문은 정책에 따라 11월 20일까지 환불을 신청할 수 있습니다.
        """
        try:
            record = process_refund("DA-20261103-0012", 101000, "제품 불량", "2026-11-20")
        except RefundError as error:
            self.fail("14일째 되는 날의 환불 신청이 거절되었습니다: {}".format(error))
        self.assertEqual(record["status"], "approved")


if __name__ == "__main__":
    unittest.main()
