"""src/common/dates.py의 날짜 처리 함수를 확인하는 테스트입니다."""

import unittest
from datetime import date

from src.common.dates import days_between, format_date, is_within_days, parse_date


class ParseDateTest(unittest.TestCase):
    """여러 형식의 날짜 문자열을 읽을 수 있는지 확인합니다."""

    def test_reads_iso_format(self):
        """'2026-11-03' 형식을 읽습니다."""
        self.assertEqual(parse_date("2026-11-03"), date(2026, 11, 3))

    def test_reads_dotted_format(self):
        """'2026.11.03' 형식을 읽습니다."""
        self.assertEqual(parse_date("2026.11.03"), date(2026, 11, 3))

    def test_reads_us_format(self):
        """'11/03/2026' 형식을 월/일/연도 순서로 읽습니다."""
        self.assertEqual(parse_date("11/03/2026"), date(2026, 11, 3))

    def test_reads_korean_format(self):
        """'2026년 11월 3일' 형식을 읽습니다."""
        self.assertEqual(parse_date("2026년 11월 3일"), date(2026, 11, 3))

    def test_reads_date_with_time(self):
        """시각이 붙은 '2026-11-03 14:22' 형식에서 날짜만 읽습니다."""
        self.assertEqual(parse_date("2026-11-03 14:22"), date(2026, 11, 3))

    def test_rejects_unknown_format(self):
        """읽을 수 없는 형식이면 ValueError를 일으킵니다."""
        with self.assertRaises(ValueError):
            parse_date("다음 주 화요일")


class DateCalculationTest(unittest.TestCase):
    """날짜를 문자열로 바꾸고 두 날짜를 비교하는 기능을 확인합니다."""

    def test_format_date_returns_iso(self):
        """format_date는 'YYYY-MM-DD' 형식으로 돌려줍니다."""
        self.assertEqual(format_date("2026.11.03"), "2026-11-03")

    def test_days_between(self):
        """두 날짜 사이의 일수를 셉니다."""
        self.assertEqual(days_between("2026-11-06", "2026-11-16"), 10)

    def test_within_days_inside_period(self):
        """기간 안에 있는 날짜는 True입니다."""
        self.assertTrue(is_within_days("2026-11-06", "2026-11-10", 14))

    def test_within_days_after_period(self):
        """기간이 한참 지난 날짜는 False입니다."""
        self.assertFalse(is_within_days("2026-11-06", "2026-11-30", 14))

    def test_within_days_before_start(self):
        """시작일보다 앞선 날짜는 False입니다."""
        self.assertFalse(is_within_days("2026-11-06", "2026-11-01", 14))


if __name__ == "__main__":
    unittest.main()
