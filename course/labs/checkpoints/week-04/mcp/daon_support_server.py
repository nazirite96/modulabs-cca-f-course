"""다온상점 고객지원 MCP 서버(실습 3-2의 완성본)입니다.

Python 3.9 이상의 표준 라이브러리만으로 동작하는 최소 MCP 서버이며, stdio 방식으로
표준 입력에서 JSON-RPC 메시지를 한 줄에 하나씩 읽고 표준 출력에 한 줄에 하나씩 씁니다.
실습 저장소의 src/api/ 함수(주문 조회, 문의 조회, 환불 처리)를 도구로 노출합니다.

시작본(course/week-03/materials/mcp/daon_support_server.py)과 달라진 점은 다음과 같습니다.
- 주문 조회 도구 두 개의 이름, 설명, 입력을 입력의 종류가 드러나게 고쳤습니다.
- 도구가 실패하면 isError: true와 함께, 본문 텍스트에 오류 범주(errorCategory),
  재시도 가능 여부(isRetryable), 설명(message), 고객 안내 문장(customerMessage)을 JSON으로 담습니다.
  이 네 항목은 MCP 명세의 표준 항목이 아니라 이 서버가 정한 약속입니다.
- 조회에 성공했지만 결과가 0건이면 오류가 아니라 count: 0인 정상 결과를 돌려줍니다.

사용법:
    python3 mcp/daon_support_server.py              # MCP 클라이언트(Claude Code)가 실행합니다.
    python3 mcp/daon_support_server.py --selftest   # 사람이 서버의 동작을 직접 확인합니다.
"""

import json
import os
import re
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

SERVER_INFO = {"name": "daon-support", "version": "0.2.0"}

MODERN_VERSIONS = ["2026-07-28"]
LEGACY_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
SUPPORTED_VERSIONS = MODERN_VERSIONS + LEGACY_VERSIONS

TOKEN_ENV = "DAON_SUPPORT_TOKEN"
OUTAGE_FLAG = Path(__file__).resolve().parent / "SIMULATE_OUTAGE"

ORDER_ID_RE = re.compile(r"^DA-\d{8}-\d{4}$")
CUSTOMER_ID_RE = re.compile(r"^C\d{4}$")
TICKET_ID_RE = re.compile(r"^T-\d{3}$")
STATUSES = ["received", "shipping", "delivered", "cancelled"]

# 고객지원 상담원이 팀장 승인 없이 처리할 수 있는 환불 금액의 상한입니다.
# docs/policies/refund-policy.md 2절과 docs/policies/escalation.md의 E2를 따릅니다.
REFUND_APPROVAL_LIMIT = 300000

INSTRUCTIONS = (
    "다온상점 고객지원 도구입니다. 주문 번호(DA-YYYYMMDD-NNNN)를 알면 get_order_by_id, "
    "고객 번호(C로 시작하는 다섯 글자)만 알면 list_orders_by_customer를 씁니다. "
    "실패한 결과의 본문은 errorCategory와 isRetryable을 담은 JSON입니다."
)

TOOLS = [
    {
        "name": "get_order_by_id",
        "description": (
            "주문 번호 하나로 주문 한 건의 상세 정보를 조회합니다. "
            "입력 order_id는 DA-20261101-0003처럼 'DA-날짜8자리-번호4자리' 형식의 주문 번호입니다. "
            "주문 상태, 주문일, 배송 완료일, 품목별 금액, 결제 합계를 돌려주며 고객의 연락처는 돌려주지 않습니다. "
            "해당 번호의 주문이 없으면 오류가 아니라 found: false를 돌려줍니다. "
            "고객 번호(C로 시작)만 알거나 한 고객의 주문을 모두 봐야 할 때는 이 도구 대신 list_orders_by_customer를 사용합니다."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "pattern": ORDER_ID_RE.pattern,
                    "description": "주문 번호. 예: DA-20261105-0007",
                }
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "list_orders_by_customer",
        "description": (
            "고객 번호 하나로 그 고객의 주문 목록을 조회합니다. "
            "입력 customer_id는 C1004처럼 C와 숫자 네 자리로 된 고객 번호입니다. "
            "status를 주면 그 상태(received, shipping, delivered, cancelled)의 주문만 돌려줍니다. "
            "결과는 count와 orders 목록이며, 조회에 성공했고 해당 주문이 없으면 count: 0인 정상 결과입니다. "
            "주문 검색 서버에 접속하지 못하면 빈 목록이 아니라 errorCategory: transient 오류를 돌려줍니다. "
            "주문 번호(DA-로 시작)를 이미 알면 이 도구 대신 get_order_by_id를 사용합니다."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "pattern": CUSTOMER_ID_RE.pattern,
                    "description": "고객 번호. 예: C1004",
                },
                "status": {
                    "type": "string",
                    "enum": STATUSES,
                    "description": "이 상태의 주문만 원할 때 지정합니다. 생략하면 모든 상태를 돌려줍니다.",
                },
            },
            "required": ["customer_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_ticket",
        "description": (
            "문의 번호 하나로 고객 문의 한 건(고객 번호, 관련 주문 번호, 제목, 본문, 분류)을 조회합니다. "
            "입력 ticket_id는 T-012처럼 T-와 숫자 세 자리입니다. 해당 문의가 없으면 found: false를 돌려줍니다."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "string",
                    "pattern": TICKET_ID_RE.pattern,
                    "description": "문의 번호. 예: T-012",
                }
            },
            "required": ["ticket_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "refund_order",
        "description": (
            "주문 한 건의 환불을 처리하고 환불 기록을 돌려줍니다. 실제로 환불을 기록하는 도구이므로 "
            "조회만 필요할 때는 쓰지 않습니다. 배송 완료 후 14일 이내의 주문만 처리하며, "
            "300,000원을 넘는 금액은 팀장 승인이 필요해서 처리하지 않고 permission 오류를 돌려줍니다."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "pattern": ORDER_ID_RE.pattern,
                             "description": "주문 번호. 예: DA-20261101-0003"},
                "amount": {"type": "integer", "minimum": 1, "description": "환불 금액(원 단위 정수)"},
                "reason": {"type": "string", "description": "환불 사유"},
                "today": {"type": "string", "description": "환불 신청일(YYYY-MM-DD). 생략하면 2026-11-20"},
            },
            "required": ["order_id", "amount", "reason"],
            "additionalProperties": False,
        },
    },
]


# ---------------------------------------------------------------------------
# 결과와 오류의 형식
# ---------------------------------------------------------------------------

class ToolFailure(Exception):
    """도구 실행 오류입니다. isError: true인 결과로 바뀝니다."""

    def __init__(self, category, retryable, message, customer_message):
        super().__init__(message)
        self.body = {
            "errorCategory": category,
            "isRetryable": retryable,
            "message": message,
            "customerMessage": customer_message,
        }


def text_result(value, is_error=False):
    """도구 결과를 MCP의 text content 하나로 감쌉니다."""
    text = json.dumps(value, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def require(args, name, pattern, example):
    """입력값이 있고 형식에 맞는지 확인합니다. 아니면 입력 오류(validation)를 일으킵니다."""
    value = args.get(name)
    if not isinstance(value, str) or not pattern.match(value):
        raise ToolFailure(
            "validation", False,
            "{}의 형식이 맞지 않습니다(받은 값: {!r}). 예: {}".format(name, value, example),
            "입력하신 번호의 형식을 다시 확인해 주세요.",
        )
    return value


# ---------------------------------------------------------------------------
# 도구의 동작
# ---------------------------------------------------------------------------

def token_is_valid():
    return os.environ.get(TOKEN_ENV, "").startswith("daon-")


def call_get_order_by_id(args):
    order_id = require(args, "order_id", ORDER_ID_RE, "DA-20261105-0007")
    order = orders.get_order(order_id)
    if order is None:
        return {"found": False, "order_id": order_id,
                "message": "조회에 성공했고, 이 번호의 주문은 없습니다."}
    return {"found": True, "order": order}


def call_list_orders_by_customer(args):
    customer_id = require(args, "customer_id", CUSTOMER_ID_RE, "C1004")
    status = args.get("status")
    if status is not None and status not in STATUSES:
        raise ToolFailure("validation", False,
                          "status는 {} 가운데 하나여야 합니다(받은 값: {!r}).".format(", ".join(STATUSES), status),
                          "조회 조건을 다시 확인해 주세요.")
    if OUTAGE_FLAG.exists():
        raise ToolFailure(
            "transient", True,
            "주문 검색 서버가 응답하지 않아 고객 {}의 주문을 조회하지 못했습니다. "
            "주문이 없다는 뜻이 아니므로, 잠시 뒤 같은 입력으로 다시 시도합니다.".format(customer_id),
            "지금 주문 내역을 불러오지 못했습니다. 잠시 후 다시 확인해 드리겠습니다.",
        )
    found = orders.find_orders(customer_id)
    if status is not None:
        found = [order for order in found if order["status"] == status]
    return {"customer_id": customer_id, "status_filter": status, "count": len(found), "orders": found}


def call_get_ticket(args):
    ticket_id = require(args, "ticket_id", TICKET_ID_RE, "T-012")
    ticket = tickets.get_ticket(ticket_id)
    if ticket is None:
        return {"found": False, "ticket_id": ticket_id,
                "message": "조회에 성공했고, 이 번호의 문의는 없습니다."}
    return {"found": True, "ticket": ticket}


def call_refund_order(args):
    order_id = require(args, "order_id", ORDER_ID_RE, "DA-20261101-0003")
    amount = args.get("amount")
    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        raise ToolFailure("validation", False,
                          "amount는 1 이상의 원 단위 정수여야 합니다(받은 값: {!r}).".format(amount),
                          "환불 금액을 다시 확인해 주세요.")
    if amount > REFUND_APPROVAL_LIMIT:
        raise ToolFailure(
            "permission", False,
            "{:,}원은 상담원 처리 한도(300,000원)를 넘습니다. 환불 정책 2절에 따라 "
            "고객지원 팀장의 승인이 필요하므로 처리하지 않았습니다(에스컬레이션 E2).".format(amount),
            "환불 금액이 커서 담당 팀장의 확인 후 처리됩니다. 결과를 다시 안내해 드리겠습니다.",
        )
    if orders.get_order(order_id) is None:
        raise ToolFailure("validation", False,
                          "주문 {}을 찾을 수 없어 환불하지 않았습니다. 주문 번호를 확인합니다.".format(order_id),
                          "주문 번호를 다시 확인해 주세요.")
    try:
        record = refunds.process_refund(order_id, amount, args.get("reason") or "",
                                        args.get("today") or "2026-11-20")
    except refunds.RefundError as exc:
        raise ToolFailure("business_rule", False, str(exc),
                          "죄송합니다. 이 주문은 환불 정책의 조건에 맞지 않아 환불할 수 없습니다. 사유: {}".format(exc))
    return {"refunded": True, "record": record}


HANDLERS = {
    "get_order_by_id": call_get_order_by_id,
    "list_orders_by_customer": call_list_orders_by_customer,
    "get_ticket": call_get_ticket,
    "refund_order": call_refund_order,
}


def call_tool(name, args):
    """도구 하나를 실행하고 MCP 도구 결과를 돌려줍니다."""
    try:
        if not token_is_valid():
            raise ToolFailure(
                "permission", False,
                "접속 토큰({})이 없거나 형식이 맞지 않습니다. 같은 요청을 다시 보내도 결과는 같습니다. "
                "사용자에게 환경 변수를 설정한 뒤 Claude Code를 다시 시작하라고 안내합니다.".format(TOKEN_ENV),
                "시스템 설정 문제로 지금은 조회할 수 없습니다.",
            )
        return text_result(HANDLERS[name](args))
    except ToolFailure as failure:
        return text_result(failure.body, is_error=True)
    except Exception as exc:  # 예상하지 못한 오류도 숨기지 않고 알립니다.
        failure = ToolFailure("transient", True,
                              "서버 내부 오류로 처리하지 못했습니다({}: {}).".format(type(exc).__name__, exc),
                              "일시적인 문제로 처리하지 못했습니다. 잠시 후 다시 확인해 드리겠습니다.")
        return text_result(failure.body, is_error=True)


# ---------------------------------------------------------------------------
# MCP 프로토콜 처리(시작본과 같습니다)
# ---------------------------------------------------------------------------

class ProtocolError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


def check_request_version(params):
    meta = params.get("_meta") or {}
    version = meta.get("io.modelcontextprotocol/protocolVersion")
    if version is not None and version not in SUPPORTED_VERSIONS:
        raise ProtocolError(-32022, "Unsupported protocol version",
                            {"supported": SUPPORTED_VERSIONS, "requested": version})


def handle_request(method, params):
    if method == "initialize":
        requested = params.get("protocolVersion")
        version = requested if requested in LEGACY_VERSIONS else LEGACY_VERSIONS[0]
        return {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
            "instructions": INSTRUCTIONS,
        }
    check_request_version(params)
    if method == "server/discover":
        return {
            "supportedVersions": SUPPORTED_VERSIONS,
            "capabilities": {"tools": {}},
            "_meta": {"io.modelcontextprotocol/serverInfo": SERVER_INFO},
            "instructions": INSTRUCTIONS,
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name")
        if name not in HANDLERS:
            raise ProtocolError(-32602, "Unknown tool: {}".format(name))
        return call_tool(name, params.get("arguments") or {})
    raise ProtocolError(-32601, "Method not found: {}".format(method))


def handle_message(message):
    if not isinstance(message, dict) or "method" not in message or "id" not in message:
        return None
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
    print("daon-support 서버 점검(완성본)")
    print("- Python 버전: {}".format(sys.version.split()[0]))
    print("- 데이터 폴더: {}".format(store.DATA_DIR))
    print("- 접속 토큰({}): {}".format(TOKEN_ENV, "설정됨" if token_is_valid() else "없음 또는 형식이 다름"))
    print("- 주문 검색 장애 흉내: {}".format("켜짐" if OUTAGE_FLAG.exists() else "꺼짐"))
    print("- 도구 {}개: {}".format(len(TOOLS), ", ".join(tool["name"] for tool in TOOLS)))
    cases = [
        ("list_orders_by_customer", {"customer_id": "C1008", "status": "delivered"}),
        ("list_orders_by_customer", {"customer_id": "C1004"}),
        ("get_order_by_id", {"order_id": "C1001"}),
        ("refund_order", {"order_id": "DA-20261101-0003", "amount": 18000, "reason": "파손"}),
        ("refund_order", {"order_id": "DA-20261105-0007", "amount": 389000, "reason": "고장"}),
    ]
    for name, args in cases:
        result = call_tool(name, args)
        body = json.loads(result["content"][0]["text"])
        if "errorCategory" in body:
            summary = "{}, isRetryable={}".format(body["errorCategory"], body["isRetryable"])
        else:
            summary = "count={}".format(body.get("count", body.get("found")))
        print("- {}({}): isError={}, {}".format(name, json.dumps(args, ensure_ascii=False),
                                                result["isError"], summary))
    print("점검을 마쳤습니다.")


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        selftest()
    else:
        serve()
