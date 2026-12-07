"""영수증이나 주문서 텍스트 파일 하나에서 필드를 뽑아 보는 스크립트입니다.

사용법:
    python3 scripts/extract_document.py data/documents/receipt-01.txt
    python3 scripts/extract_document.py data/documents/order-02.txt --json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.extraction.parser import extract_from_file  # noqa: E402
from src.extraction.validator import describe_result  # noqa: E402


def parse_args():
    """명령줄에서 받은 인자를 읽습니다."""
    parser = argparse.ArgumentParser(description="문서 한 건에서 필드를 뽑아 봅니다.")
    parser.add_argument("path", help="문서 파일 경로 (예: data/documents/receipt-01.txt)")
    parser.add_argument("--json", action="store_true", help="결과를 JSON 형식으로 출력합니다.")
    return parser.parse_args()


def main():
    """문서 파일 하나를 읽어서 추출 결과를 출력합니다."""
    args = parse_args()
    path = Path(args.path)
    if not path.exists():
        print("파일을 찾을 수 없습니다: {}".format(path))
        return 1
    result = extract_from_file(path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("[{}]".format(result["source"]))
        print(describe_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
