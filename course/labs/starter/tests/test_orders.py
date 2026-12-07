"""src/api/orders.py의 주문 조회 기능을 확인하는 테스트입니다."""

import unittest

from src.api.orders import find_orders, get_order


class OrderLookupTest(unittest.TestCase):
    """주문 번호와 고객 번호로 주문을 조회하는 기능을 확인합니다."""

    def test_get_order_found(self):
        """있는 주문 번호로 조회하면 그 주문을 돌려줍니다."""
        order = get_order("DA-20261103-0012")
        self.assertIsNotNone(order)
        self.assertEqual(order["customer_id"], "C1003")
        self.assertEqual(order["total"], 101000)

    def test_get_order_missing(self):
        """없는 주문 번호로 조회하면 None을 돌려줍니다."""
        self.assertIsNone(get_order("DA-20260101-9999"))

    def test_item_amount_is_quantity_times_price(self):
        """품목 금액은 단가에 수량을 곱한 값입니다."""
        order = get_order("DA-20261114-0001")
        self.assertEqual(order["items"][0]["amount"], 63000)

    def test_find_orders_by_customer(self):
        """고객 번호로 조회하면 그 고객의 주문을 모두 돌려줍니다."""
        orders = find_orders("C1001")
        self.assertEqual(len(orders), 2)

    def test_find_orders_unknown_customer(self):
        """주문이 없는 고객이면 빈 목록을 돌려줍니다."""
        self.assertEqual(find_orders("C9999"), [])

    def test_order_without_delivery_has_no_delivered_date(self):
        """아직 배송되지 않은 주문은 배송 완료일이 없습니다."""
        order = get_order("DA-20261104-0020")
        self.assertIsNone(order["delivered_date"])


if __name__ == "__main__":
    unittest.main()
