from pydantic import BaseModel, Field

from app.schemas.tool import ToolResult

DEMO_CLAIMS = {"RMB-1001": "submitted", "RMB-1002": "approved", "RMB-1003": "paid"}


class ReimbursementArgs(BaseModel):
    reference_id: str = Field(pattern=r"^RMB-\d{4,}$")


def get_demo_reimbursement_status(args: ReimbursementArgs) -> ToolResult:
    tool, reference_id = "get_demo_reimbursement_status", args.reference_id
    status = DEMO_CLAIMS.get(reference_id)
    if status is None:
        message = f"[DEMO] No demo record for {reference_id}. Please ask Finance for the status."
        return ToolResult(tool=tool, ok=False, message=message)
    return ToolResult(
        tool=tool,
        ok=True,
        message=f"[DEMO] Reimbursement {reference_id} is {status}. This is made-up data.",
        data={"reference_id": reference_id, "status": status},
    )
