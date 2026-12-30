from langgraph.runtime import Runtime

from app.departments.base import run_handler
from app.departments.registry import DEPARTMENTS
from app.schemas.triage import Department
from app.triage import classifier
from app.workflow.state import Context, TicketState

ESCALATE_MESSAGE = (
    "This ticket looks sensitive, so it needs a person to review it. "
    "Please contact your security or HR team directly if it is urgent."
)
CLARIFY_MESSAGE = "Could you tell us a bit more about what you need and which team it is for?"


def classify(state: TicketState) -> TicketState:
    triage, source = classifier.classify(state["title"], state["description"])
    return {"triage": triage, "triage_source": source}


def clarify(state: TicketState) -> TicketState:
    question = state["triage"].clarification_question or CLARIFY_MESSAGE
    return {"status": "needs_human", "response": question}


def escalate(state: TicketState) -> TicketState:
    triage = state["triage"].model_copy(update={"priority": "high"})
    return {"triage": triage, "status": "needs_human", "response": ESCALATE_MESSAGE}


def make_handler(department: Department):
    def handle(state: TicketState, runtime: Runtime[Context]) -> TicketState:
        result = run_handler(
            runtime.context.db,
            DEPARTMENTS[department],
            state["title"],
            state["description"],
            state["triage"],
        )
        return {
            "status": result.status,
            "response": result.response,
            "chunks": result.chunks,
            "sources": result.sources,
            "tool_result": result.tool_result,
        }

    return handle
