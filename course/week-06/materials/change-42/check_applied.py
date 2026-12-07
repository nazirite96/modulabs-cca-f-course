"""변경 묶음 PR-42가 작업 폴더에 그대로 적용되었는지 확인하는 도구입니다.

작업 폴더의 맨 위에서 아래처럼 실행합니다. 파일을 읽기만 하고 고치지 않습니다.

    python3 materials/change-42/check_applied.py

파일 네 개를 변경 묶음의 적용 전 내용, 적용 후 내용과 비교해서 파일마다 한 줄씩
'적용됨', '적용 전 그대로', '다름'을 출력합니다. 줄 끝 문자(CRLF와 LF)의 차이는 무시합니다.
"""

import hashlib
import sys
from pathlib import Path

# 파일마다 (적용 전 내용의 SHA-256, 적용 후 내용의 SHA-256)입니다.
EXPECTED = {
    "src/common/dates.py": (
        "d7865aec53f4721c82ef33fa8d4595b93ec9df5c13504b0415d4a0e99c9ff2ca",
        "50f2f12121598b5a2c2b56538bd68346a166a7af462309143adc695576dbeb26",
    ),
    "src/api/orders.py": (
        "7810e6685f4f46ee5b362eaf78fd56144e130db203441cfc408372c405afa8b3",
        "8e78282fc5a71cfe9d87794cb9be6beeca311a7d9aee10dfbf4b78bfc57d9d86",
    ),
    "src/api/refunds.py": (
        "54d329f33a0fdf072251df944ce39f6849e5a1da7f854e7da27076c2584aaf2b",
        "ebf0334d673413e4aa49acc5942555d8efb13f5eede37c1abe99eb0b4721039e",
    ),
    "tests/test_refunds.py": (
        "b4db04311a226aac2cc9aa425c7434049bb5e78614be04b0eb0ec2c0ebafb7bd",
        "da63cb842e5345812a4589691bae16aca2d26200f00c04c6e7357094c4c6bff7",
    ),
}


def digest(path):
    """파일 내용의 SHA-256을 줄 끝 문자를 LF로 맞춘 뒤 계산합니다."""
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def main():
    """파일마다 상태를 출력하고, 네 파일이 모두 적용되었으면 0을 돌려줍니다."""
    root = Path.cwd()
    applied = 0
    for name, (before, after) in EXPECTED.items():
        path = root / name
        if not path.exists():
            print("{}: 파일이 없습니다. 작업 폴더의 맨 위에서 실행했는지 확인합니다.".format(name))
            continue
        value = digest(path)
        if value == after:
            print("{}: 적용됨".format(name))
            applied += 1
        elif value == before:
            print("{}: 적용 전 그대로".format(name))
        else:
            print("{}: 다름(변경 묶음에 없는 수정이 있거나 일부만 적용되었습니다)".format(name))
    if applied == len(EXPECTED):
        print("결과: 네 파일 모두 PR-42와 같습니다.")
        return 0
    print("결과: {}개 파일만 PR-42와 같습니다.".format(applied))
    return 1


if __name__ == "__main__":
    sys.exit(main())
