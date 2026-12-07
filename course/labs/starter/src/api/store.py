"""data/ 디렉터리에 있는 JSON 파일을 읽어 오는 모듈입니다.

다른 모듈은 파일 경로를 직접 다루지 않고 이 모듈의 함수를 통해서 데이터를 읽습니다.
"""

import json
from pathlib import Path

# 저장소 최상위의 data/ 디렉터리 경로입니다.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def read_json(relative_path):
    """DATA_DIR 아래에 있는 JSON 파일을 읽어서 파이썬 객체로 돌려줍니다."""
    path = DATA_DIR / relative_path
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_orders():
    """주문 데이터 전체를 목록으로 돌려줍니다."""
    return read_json("orders.json")["orders"]


def load_customers():
    """고객 데이터 전체를 목록으로 돌려줍니다."""
    return read_json("customers.json")["customers"]


def load_tickets():
    """고객 문의 데이터 전체를 목록으로 돌려줍니다."""
    return read_json("tickets/tickets.json")["tickets"]


def find_customer(customer_id):
    """고객 번호로 고객 한 명의 정보를 찾습니다. 찾지 못하면 None을 돌려줍니다."""
    for customer in load_customers():
        if customer["customer_id"] == customer_id:
            return customer
    return None
