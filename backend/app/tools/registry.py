import logging

from langsmith import traceable
from pydantic import ValidationError

from app.schemas.tool import ToolCall, ToolResult
from app.tools import facilities, finance, hr, it

logger = logging.getLogger(__name__)

# The allow-list: tool name -> (argument model, function). Nothing else can run.
TOOLS = {
    "check_demo_service_status": (it.ServiceStatusArgs, it.check_demo_service_status),
    "get_demo_leave_balance": (hr.LeaveBalanceArgs, hr.get_demo_leave_balance),
    "get_demo_reimbursement_status": (
        finance.ReimbursementArgs,
        finance.get_demo_reimbursement_status,
    ),
    "create_demo_maintenance_request": (
        facilities.MaintenanceArgs,
        facilities.create_demo_maintenance_request,
    ),
}


@traceable(run_type="tool")
def execute_tool(call: ToolCall) -> ToolResult:
    def failed(message: str) -> ToolResult:
        return ToolResult(tool=call.name, ok=False, message=f"[DEMO] {message}")

    if call.name not in TOOLS:
        return failed("Unknown tool. Nothing was run.")
    args_model, run = TOOLS[call.name]
    try:
        args = args_model.model_validate(call.args)
    except ValidationError:
        return failed("Invalid tool arguments. Nothing was run.")
    try:
        return run(args)
    except Exception as exc:  # noqa: BLE001 - a broken demo tool must not fail the ticket
        logger.warning("Tool %s failed (%s)", call.name, type(exc).__name__)
        return failed("The demo tool failed.")
