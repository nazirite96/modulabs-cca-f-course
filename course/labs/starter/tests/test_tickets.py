"""src/api/tickets.py의 문의 접수와 분류 기능을 확인하는 테스트입니다."""

import unittest

from src.api.tickets import (
    TicketError,
    classify_ticket,
    get_ticket,
    list_tickets,
    mask_phone,
    receive_ticket,
)


class ReceiveTicketTest(unittest.TestCase):
    """문의를 접수하는 기능을 확인합니다."""

    def test_receive_ticket_fills_fields(self):
        """필수 항목이 있는 문의를 접수하면 분류와 접수일이 채워집니다."""
        ticket = receive_ticket({
            "ticket_id": "T-900",
            "received_at": "2026-11-10 10:05",
            "customer_id": "C1001",
            "subject": "배송 문의",
            "body": "언제 도착하나요?",
        })
        self.assertEqual(ticket["category"], "shipping")
        self.assertEqual(ticket["received_date"], "2026-11-10")

    def test_receive_ticket_rejects_missing_field(self):
        """본문이 빠진 문의는 접수하지 않습니다."""
        with self.assertRaises(TicketError):
            receive_ticket({
                "ticket_id": "T-901",
                "received_at": "2026-11-10 10:05",
                "customer_id": "C1001",
                "subject": "문의",
            })

    def test_get_ticket_from_data(self):
        """샘플 데이터에서 문의 번호로 문의를 찾습니다."""
        ticket = get_ticket("T-001")
        self.assertEqual(ticket["customer_id"], "C1001")

    def test_all_sample_tickets_are_valid(self):
        """샘플 문의 20건이 모두 접수됩니다."""
        self.assertEqual(len(list_tickets()), 20)


class ClassifyTicketTest(unittest.TestCase):
    """문의 내용을 보고 분류하는 기능을 확인합니다."""

    def test_refund(self):
        """'환불'이 들어 있으면 환불로 분류합니다."""
        self.assertEqual(classify_ticket("환불해 주세요"), "refund")

    def test_exchange(self):
        """'교환'이 들어 있으면 교환으로 분류합니다."""
        self.assertEqual(classify_ticket("사이즈 교환 가능한가요"), "exchange")

    def test_general(self):
        """어느 분류의 단어도 없으면 일반으로 분류합니다."""
        self.assertEqual(classify_ticket("회원 정보를 바꾸고 싶어요"), "general")


class MaskPhoneTest(unittest.TestCase):
    """전화번호를 가리는 기능을 확인합니다."""

    def test_mask_phone(self):
        """가운데 자리를 가립니다."""
        self.assertEqual(mask_phone("010-0000-1001"), "010-****-1001")


if __name__ == "__main__":
    unittest.main()
