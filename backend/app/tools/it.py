from typing import Literal

from pydantic import BaseModel

from app.schemas.tool import ToolResult

DEMO_STATUS = {
    "vpn": "operational",
    "email": "operational",
    "wifi": "degraded",
    "sso": "operational",
    "printer": "operational",
}

NAMES = {"vpn": "VPN", "wifi": "Wi-Fi", "sso": "SSO"}


class ServiceStatusArgs(BaseModel):
    service: Literal["vpn", "email", "wifi", "sso", "printer"]


def check_demo_service_status(args: ServiceStatusArgs) -> ToolResult:
    status = DEMO_STATUS[args.service]
    name = NAMES.get(args.service, args.service)
    return ToolResult(
        tool="check_demo_service_status",
        ok=True,
        message=f"[DEMO] The {name} service is {status}. This is not a real check.",
        data={"service": args.service, "status": status},
    )
