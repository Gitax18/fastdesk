import itertools

from pydantic import BaseModel, Field

from app.schemas.tool import ToolResult

next_id = itertools.count(1001)


class MaintenanceArgs(BaseModel):
    location: str = Field(min_length=1, max_length=100)
    issue: str = Field(min_length=3, max_length=300)


def create_demo_maintenance_request(args: MaintenanceArgs) -> ToolResult:
    request_id = f"DEMO-MR-{next(next_id)}"
    return ToolResult(
        tool="create_demo_maintenance_request",
        ok=True,
        message=f"[DEMO] Made a pretend request, {request_id} (location: {args.location}). "
        "No real request was sent.",
        data={"request_id": request_id, "location": args.location, "issue": args.issue},
    )
