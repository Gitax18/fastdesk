from pydantic import BaseModel, Field

from app.schemas.tool import ToolResult

DEMO_BALANCES = {"EMP-1001": {"annual": 12, "sick": 6}, "EMP-1002": {"annual": 3, "sick": 8}}


class LeaveBalanceArgs(BaseModel):
    employee_id: str = Field(pattern=r"^EMP-\d{4}$")


def get_demo_leave_balance(args: LeaveBalanceArgs) -> ToolResult:
    tool, employee_id = "get_demo_leave_balance", args.employee_id
    balance = DEMO_BALANCES.get(employee_id)
    if balance is None:
        message = f"[DEMO] No demo record for {employee_id}. Please check your balance with HR."
        return ToolResult(tool=tool, ok=False, message=message)
    return ToolResult(
        tool=tool,
        ok=True,
        message=f"[DEMO] {employee_id} has {balance['annual']} annual and {balance['sick']} "
        "sick days left. This is made-up data.",
        data={"employee_id": employee_id, **balance},
    )
