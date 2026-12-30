import pytest

from app.schemas.tool import ToolCall
from app.tools import registry
from app.tools.registry import execute_tool

GOOD_CALLS = [
    ("check_demo_service_status", {"service": "wifi"}),
    ("get_demo_leave_balance", {"employee_id": "EMP-1001"}),
    ("get_demo_reimbursement_status", {"reference_id": "RMB-1002"}),
    ("create_demo_maintenance_request", {"location": "Room 4B", "issue": "Light broken"}),
]


@pytest.mark.parametrize("name, args", GOOD_CALLS)
def test_every_tool_returns_simulated_data(name, args):
    result = execute_tool(ToolCall(name=name, args=args))
    assert result.ok and result.simulated and result.data
    assert result.tool == name
    assert result.message.startswith("[DEMO]")


@pytest.mark.parametrize(
    "name, args",
    [
        ("get_demo_leave_balance", {"employee_id": "EMP-9999"}),
        ("get_demo_reimbursement_status", {"reference_id": "RMB-9999"}),
    ],
)
def test_unknown_ids_are_not_ok(name, args):
    result = execute_tool(ToolCall(name=name, args=args))
    assert not result.ok and result.simulated
    assert "No demo record" in result.message


@pytest.mark.parametrize(
    "name, args",
    [
        ("delete_all_users", {}),
        ("get_demo_leave_balance", {"employee_id": "1; DROP TABLE tickets"}),
        ("check_demo_service_status", {"service": "payroll"}),
        ("create_demo_maintenance_request", {}),
    ],
)
def test_unlisted_tools_and_bad_arguments_do_not_run(name, args):
    result = execute_tool(ToolCall(name=name, args=args))
    assert not result.ok
    assert "Nothing was run" in result.message


def test_a_crashing_tool_is_reported(monkeypatch):
    def crash(args):
        raise RuntimeError("boom")

    name, args = GOOD_CALLS[0]
    args_model = registry.TOOLS[name][0]
    monkeypatch.setitem(registry.TOOLS, name, (args_model, crash))
    result = execute_tool(ToolCall(name=name, args=args))
    assert not result.ok and "failed" in result.message
