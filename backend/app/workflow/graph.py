"""classify -> clarify, escalate or one department -> done"""

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.departments.registry import DEPARTMENTS
from app.triage.rules import Route, decide_route
from app.workflow import nodes
from app.workflow.state import Context, TicketState


def route_after_triage(state: TicketState) -> Route:
    return decide_route(state["triage"], f"{state['title']}\n{state['description']}")


def build_graph():
    graph = StateGraph(TicketState, context_schema=Context)
    graph.add_node("classify", nodes.classify)
    graph.add_node("clarify", nodes.clarify)
    graph.add_node("escalate", nodes.escalate)
    for department in DEPARTMENTS:
        graph.add_node(department, nodes.make_handler(department))

    endings = ["clarify", "escalate", *DEPARTMENTS]
    graph.add_edge(START, "classify")
    graph.add_conditional_edges("classify", route_after_triage, endings)
    for name in endings:
        graph.add_edge(name, END)
    return graph.compile(name="fastdesk-ticket")


GRAPH = build_graph()


def run_ticket(db: Session, title: str, description: str) -> TicketState:
    """Run one ticket through every step. This only reads from the database."""
    return GRAPH.invoke({"title": title, "description": description}, context=Context(db))
