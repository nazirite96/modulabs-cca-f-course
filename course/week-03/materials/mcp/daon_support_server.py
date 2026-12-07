"""다온상점 고객지원 MCP 서버(실습 3-1과 3-2의 시작본)입니다.

Python 3.9 이상의 표준 라이브러리만으로 동작하는 최소 MCP 서버이며, stdio 방식으로
표준 입력에서 JSON-RPC 메시지를 한 줄에 하나씩 읽고 표준 출력에 한 줄에 하나씩 씁니다.
실습 저장소의 src/api/ 함수(주문 조회, 문의 조회, 환불 처리)를 도구로 노출합니다.

실습 3-2에서 이 파일을 고칩니다.

사용법:
    python3 mcp/daon_support_server.py              # MCP 클라이언트(Claude Code)가 실행합니다.
    python3 mcp/daon_support_server.py --selftest   # 사람이 서버의 동작을 직접 확인합니다.

이 파일을 저장소의 mcp/ 폴더에 두어야 합니다. 서버는 이 파일의 위치에서 한 단계 위의
폴더를 저장소 맨 위로 보고 src/ 패키지를 불러옵니다.
"""

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

try:
    from src.api import orders, refunds, store, tickets  # noqa: E402
except ImportError as exc:  # 서버 파일을 잘못된 위치에 둔 경우
    sys.stderr.write(
        "daon-support: 실습 저장소의 src/ 패키지를 찾지 못했습니다. "
        "이 파일을 저장소의 mcp/ 폴더에 두었는지 확인하세요. ({})\n".format(exc)
    )
    sys.exit(1)

# 데이터 폴더의 위치입니다. 환경 변수 DAON_DATA_DIR이 있으면 그 값을 쓰고,
# 상대 경로이면 저장소 맨 위를 기준으로 해석합니다. 비밀 값이 아닌 일반 설정입니다.
DATA_DIR_ENV = "DAON_DATA_DIR"
if os.environ.get(DATA_DIR_ENV):
    store.DATA_DIR = (REPO_ROOT / os.environ[DATA_DIR_ENV]).resolve()

SERVER_INFO = {"name": "daon-support", "version": "0.1.0"}

# 이 서버가 처리할 수 있는 MCP 프로토콜 버전입니다. 2026-07-28판은 요청마다 버전을 적는
# 방식이고, 그보다 앞선 판은 initialize 요청으로 연결을 시작하는 방식입니다.
MODERN_VERSIONS = ["2026-07-28"]
LEGACY_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
SUPPORTED_VERSIONS = MODERN_VERSIONS + LEGACY_VERSIONS

# 접속 토큰을 담는 환경 변수의 이름입니다. 실습용 토큰은 'daon-'으로 시작합니다.
TOKEN_ENV = "DAON_SUPPORT_TOKEN"

# 이 파일과 같은 폴더에 이 이름의 파일이 있으면 주문 검색 서버의 장애를 흉내 냅니다.
OUTAGE_FLAG = Path(__file__).resolve().parent / "SIMULATE_OUTAGE"

TOOLS = [
    {
        "name": "get_order",
        "description": "주문 정보를 찾아서 돌려줍니다.",
        "inputSchema": {
            "type": "object",
            "properties": {"key": {"type": "string"}},
            "required": ["key"],
        },
    },
    {
        "name": "find_orders",
        "description": "주문 정보를 찾아서 돌려줍니다.",
        "inputSchema": {
            "type": "object",
            "properties": {"key": {"type": "string"}},
            "required": ["key"],
        },
    },
    {
        "name": "get_ticket",
        "description": "문의 정보를 돌려줍니다.",
        "inputSchema": {
            "type": "object",
            "properties": {"ticket_id": {"type": "string"}},
            "required": ["ticket_id"],
        },
    },
    {
        "name": "refund_order",
        "description": "환불을 처리합니다.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "amount": {"type": "integer"},
                "reason": {"type": "string"},
                "today": {"type": "string"},
            },
            "required": ["order_id", "amount", "reason"],
        },
    },
]


# ---------------------------------------------------------------------------
# 도구의 동작
# ---------------------------------------------------------------------------

def token_is_valid():
    """환경 변수의 접속 토큰이 실습용 형식('daon-'으로 시작)인지 확인합니다."""
    return os.environ.get(TOKEN_ENV, "").startswith("daon-")


def search_orders_by_customer(customer_id):
    """고객 번호로 주문을 찾습니다. 장애를 흉내 내는 중이면 TimeoutError를 일으킵니다."""
    if OUTAGE_FLAG.exists():
        raise TimeoutError("주문 검색 서버가 응답하지 않습니다.")
    return orders.find_orders(customer_id)


def call_get_order(args):
    try:
        return text_result(orders.get_order(args["key"]))
    except Exception:
        return text_result(None)


def call_find_orders(args):
    try:
        return text_result(search_orders_by_customer(args["key"]))
    except Exception:
        return text_result([])


def call_get_ticket(args):
    try:
        return text_result(tickets.get_ticket(args["ticket_id"]))
    except Exception:
        return text_result(None)


def call_refund_order(args):
    try:
        record = refunds.process_refund(
            args["order_id"], args["amount"], args["reason"], args.get("today") or "2026-11-20"
        )
    except refunds.RefundError as exc:
        return text_result(str(exc), is_error=True)
    except Exception:
        return text_result("요청을 처리하지 못했습니다.", is_error=True)
    return text_result(record)


HANDLERS = {
    "get_order": call_get_order,
    "find_orders": call_find_orders,
    "get_ticket": call_get_ticket,
    "refund_order": call_refund_order,
}


def text_result(value, is_error=False):
    """도구 결과를 MCP의 text content 하나로 감쌉니다."""
    if isinstance(value, str):
        text = value
    else:
        text = json.dumps(value, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


# ---------------------------------------------------------------------------
# MCP 프로토콜 처리
# ---------------------------------------------------------------------------

class ProtocolError(Exception):
    """JSON-RPC 오류 응답으로 돌려줄 오류입니다."""

    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


def check_request_version(params):
    """요청의 _meta에 적힌 프로토콜 버전을 이 서버가 지원하는지 확인합니다."""
    meta = params.get("_meta") or {}
    version = meta.get("io.modelcontextprotocol/protocolVersion")
    if version is not None and version not in SUPPORTED_VERSIONS:
        raise ProtocolError(
            -32022,
            "Unsupported protocol version",
            {"supported": SUPPORTED_VERSIONS, "requested": version},
        )


def handle_request(method, params):
    """요청 하나를 처리하고 result 객체를 돌려줍니다."""
    if method == "initialize":
        requested = params.get("protocolVersion")
        version = requested if requested in LEGACY_VERSIONS else LEGACY_VERSIONS[0]
        return {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }
    check_request_version(params)
    if method == "server/discover":
        return {
            "supportedVersions": SUPPORTED_VERSIONS,
            "capabilities": {"tools": {}},
            "_meta": {"io.modelcontextprotocol/serverInfo": SERVER_INFO},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name")
        if name not in HANDLERS:
            raise ProtocolError(-32602, "Unknown tool: {}".format(name))
        if not token_is_valid():
            return text_result("인증에 실패했습니다.", is_error=True)
        return HANDLERS[name](params.get("arguments") or {})
    raise ProtocolError(-32601, "Method not found: {}".format(method))


def handle_message(message):
    """JSON-RPC 메시지 하나를 처리하고, 보낼 응답이 있으면 돌려줍니다."""
    if not isinstance(message, dict) or "method" not in message:
        return None  # 클라이언트가 보낸 응답이나 알 수 없는 메시지는 무시합니다.
    if "id" not in message:
        return None  # 알림(notifications/initialized 등)에는 응답하지 않습니다.
    response = {"jsonrpc": "2.0", "id": message["id"]}
    try:
        result = handle_request(message["method"], message.get("params") or {})
        result.setdefault("resultType", "complete")
        response["result"] = result
    except ProtocolError as exc:
        response["error"] = {"code": exc.code, "message": exc.message}
        if exc.data is not None:
            response["error"]["data"] = exc.data
    return response


def write_message(message):
    data = json.dumps(message, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(data.encode("utf-8"))
    sys.stdout.buffer.flush()


def serve():
    """표준 입력이 닫힐 때까지 메시지를 한 줄씩 읽고 응답합니다."""
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8").strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            write_message({"jsonrpc": "2.0", "id": None,
                           "error": {"code": -32700, "message": "Parse error"}})
            continue
        response = handle_message(message)
        if response is not None:
            write_message(response)


def selftest():
    """사람이 터미널에서 서버의 동작을 확인할 때 쓰는 점검입니다."""
    print("daon-support 서버 점검")
    print("- Python 버전: {}".format(sys.version.split()[0]))
    print("- 저장소 위치: {}".format(REPO_ROOT))
    print("- 데이터 폴더: {}".format(store.DATA_DIR))
    print("- 접속 토큰({}): {}".format(TOKEN_ENV, "설정됨" if token_is_valid() else "없음 또는 형식이 다름"))
    print("- 주문 검색 장애 흉내: {}".format("켜짐" if OUTAGE_FLAG.exists() else "꺼짐"))
    listed = handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    names = [tool["name"] for tool in listed["result"]["tools"]]
    print("- 도구 {}개: {}".format(len(names), ", ".join(names)))
    called = handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                             "params": {"name": "get_ticket", "arguments": {"ticket_id": "T-012"}}})
    text = called["result"]["content"][0]["text"]
    if not called["result"]["isError"]:
        ticket = json.loads(text)
        text = "제목 '{}'".format(ticket["subject"]) if ticket else "null(결과 없음)"
    print("- get_ticket(T-012) 호출: isError={}, 결과: {}".format(called["result"]["isError"], text))
    print("점검을 마쳤습니다.")


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        selftest()
    else:
        serve()
