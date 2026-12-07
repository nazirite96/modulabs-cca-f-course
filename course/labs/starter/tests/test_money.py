"""src/common/money.py의 금액 처리 함수를 확인하는 테스트입니다."""

import unittest

from src.common.money import format_won, parse_amount, sum_amounts


class MoneyTest(unittest.TestCase):
    """금액 문자열과 정수를 서로 바꾸는 기능을 확인합니다."""

    def test_parse_amount_with_won(self):
        """'12,000원'을 12000으로 읽습니다."""
        self.assertEqual(parse_amount("12,000원"), 12000)

    def test_parse_amount_with_symbol(self):
        """'₩12,000'을 12000으로 읽습니다."""
        self.assertEqual(parse_amount("₩12,000"), 12000)

    def test_parse_negative_amount(self):
        """할인 금액 '-3,000원'을 -3000으로 읽습니다."""
        self.assertEqual(parse_amount("-3,000원"), -3000)

    def test_parse_amount_rejects_text(self):
        """숫자가 없는 문자열이면 ValueError를 일으킵니다."""
        with self.assertRaises(ValueError):
            parse_amount("금액 없음")

    def test_format_won(self):
        """정수 금액을 '1,234,000원' 형식으로 바꿉니다."""
        self.assertEqual(format_won(1234000), "1,234,000원")

    def test_sum_amounts_mixed(self):
        """정수와 문자열이 섞인 목록의 합계를 구합니다."""
        self.assertEqual(sum_amounts([1000, "2,500원", "-500원"]), 3000)


if __name__ == "__main__":
    unittest.main()
