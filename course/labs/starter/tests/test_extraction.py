"""src/extraction/의 문서 추출 기능을 확인하는 테스트입니다."""

import unittest
from pathlib import Path

from src.extraction.parser import extract_fields, extract_from_file
from src.extraction.validator import find_missing_fields, is_complete

DOCUMENTS_DIR = Path(__file__).resolve().parents[1] / "data" / "documents"


class ExtractFieldsTest(unittest.TestCase):
    """문서 형식별로 필드를 뽑는 기능을 확인합니다."""

    def test_receipt(self):
        """영수증 형식에서 주문 번호, 품목, 합계를 뽑습니다."""
        result = extract_from_file(DOCUMENTS_DIR / "receipt-01.txt")
        self.assertEqual(result["order_id"], "DA-20261101-0003")
        self.assertEqual(len(result["items"]), 2)
        self.assertEqual(result["total"], 57000)

    def test_order_form_table(self):
        """표 형식의 주문서에서 품목 이름을 첫 번째 칸에서 뽑습니다."""
        result = extract_from_file(DOCUMENTS_DIR / "order-02.txt")
        self.assertEqual(result["items"][0]["name"], "공기청정기")
        self.assertEqual(result["total"], 459000)

    def test_email_style(self):
        """이메일 형식에서 수량 표기를 지운 품목 이름을 뽑습니다."""
        result = extract_from_file(DOCUMENTS_DIR / "email-03.txt")
        names = [item["name"] for item in result["items"]]
        self.assertEqual(names, ["무선 이어폰", "이어폰 케이스"])
        self.assertEqual(result["total"], 101000)

    def test_discount_line_is_negative(self):
        """할인 줄의 금액은 음수로 뽑습니다."""
        result = extract_from_file(DOCUMENTS_DIR / "receipt-06.txt")
        self.assertEqual(result["items"][-1]["amount"], -3000)

    def test_every_document_has_order_id(self):
        """샘플 문서마다 주문 번호를 찾습니다."""
        for path in sorted(DOCUMENTS_DIR.glob("*.txt")):
            with self.subTest(document=path.name):
                self.assertIsNotNone(extract_from_file(path)["order_id"])


class ValidatorTest(unittest.TestCase):
    """추출 결과의 필수 항목을 확인하는 기능을 확인합니다."""

    def test_missing_fields(self):
        """주문 번호와 합계가 없는 텍스트는 두 항목이 비어 있다고 알려 줍니다."""
        result = extract_fields("날짜 2026-11-01\n머그컵 18,000원")
        self.assertEqual(find_missing_fields(result), ["order_id", "total"])

    def test_complete_result(self):
        """필수 항목이 모두 있으면 완전한 결과로 봅니다."""
        result = extract_from_file(DOCUMENTS_DIR / "order-11.txt")
        self.assertTrue(is_complete(result))


if __name__ == "__main__":
    unittest.main()
