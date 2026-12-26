import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from invoice_agent.approval import ApprovalGate
from invoice_agent.email_draft import draft_vendor_email
from invoice_agent.extraction import extract_invoice
from invoice_agent.models import Invoice
from invoice_agent.validation import ValidationResult, validate_invoice
from invoice_agent.observability import log_step

class AgentState(TypedDict, total=False):
    invoice_text: str
    invoice: Invoice
    validation: ValidationResult
    email_draft: str
    approval_status: str
    final_message: str
    step_log: Annotated[list[str], operator.add]
    trace_id: str

def extract_node(state: AgentState) -> AgentState:
    invoice = extract_invoice(state["invoice_text"])
    log_step(state.get("trace_id","no-trace"),"extract",
              f"{invoice.invoice_number} from {invoice.vendor_name},{len(invoice.items)} items")
    return {"invoice": invoice, "step_log": [f"Extracted invoice {invoice.invoice_number} from {invoice.vendor_name}"]}


def validate_node(state: AgentState) -> AgentState:
    result = validate_invoice(state["invoice"])
    log_step(state.get("trace_id", "no-trace"), "validate",
             f"valid={result.is_valid}, discrepancies={len(result.discrepancies)}, expected_total={result.expected_total}")
    status = "valid" if result.is_valid else f"{len(result.discrepancies)} discrepancies found"
    return {"validation": result, "step_log": [f"Validation: {status}"]}


def route_after_validation(state: AgentState) -> str:
    return "done_valid" if state["validation"].is_valid else "draft_email"


def done_valid_node(state: AgentState) -> AgentState:
    return {
        "final_message": "Invoice is correct. No email needed.",
        "step_log": ["Invoice correct, finished"],
    }


def draft_node(state: AgentState) -> AgentState:
    draft = draft_vendor_email(state["invoice"], state["validation"])
    log_step(state.get("trace_id", "no-trace"), "draft", "vendor email drafted")
    return {"email_draft": draft, "step_log": ["Vendor email drafted"]}


def human_approval_node(state: AgentState) -> AgentState:
    decision = interrupt({"email_draft": state["email_draft"], "question": "Approve sending this email?"})
    gate = ApprovalGate(draft=state["email_draft"])
    if decision == "approved":
        gate.approve()
        message = gate.send()
    else:
        gate.reject()
        message = "Human rejected the email. Nothing sent."
    log_step(state.get("trace_id", "no-trace"), "approval", f"human decision: {gate.status}")
    return {
        "approval_status": gate.status,
        "final_message": message,
        "step_log": [f"Human decision: {gate.status}"],
    }


def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("extract", extract_node)
    graph.add_node("validate", validate_node)
    graph.add_node("done_valid", done_valid_node)
    graph.add_node("draft_email", draft_node)
    graph.add_node("human_approval", human_approval_node)

    graph.add_edge(START, "extract")
    graph.add_edge("extract", "validate")
    graph.add_conditional_edges("validate", route_after_validation, {
        "done_valid": "done_valid",
        "draft_email": "draft_email",
    })
    graph.add_edge("draft_email", "human_approval")
    graph.add_edge("done_valid", END)
    graph.add_edge("human_approval", END)

    serde = JsonPlusSerializer(allowed_msgpack_modules=[
        ("invoice_agent.models", "Invoice"),
        ("invoice_agent.models", "LineItem"),
        ("invoice_agent.validation", "ValidationResult"),
        ("invoice_agent.validation", "Discrepancy"),
    ])
    return graph.compile(checkpointer=MemorySaver(serde=serde))