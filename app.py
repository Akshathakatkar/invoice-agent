import uuid

import streamlit as st
from langgraph.types import Command
from dotenv import load_dotenv
load_dotenv()

from invoice_agent.agent import build_agent
from invoice_agent.extraction import extract_text_from_pdf
from invoice_agent.observability import new_trace_id


CORRECT_SAMPLE = """Vendor: ChipWorks Semiconductors
Invoice Number: INV-501
Currency: INR

Items:
1. Description: AI accelerator chips | Quantity: 10 | Unit Price: 50000 | Line Total: 500000
2. Description: Memory modules | Quantity: 5 | Unit Price: 20000 | Line Total: 100000

Subtotal: 600000
Tax Rate: 18%
Tax Amount: 108000
Discount: 0
Total: 708000"""

WRONG_SAMPLE = CORRECT_SAMPLE.replace("INV-501", "INV-502").replace(
    "Line Total: 500000", "Line Total: 550000").replace(
    "Subtotal: 600000", "Subtotal: 650000").replace(
    "Tax Amount: 108000", "Tax Amount: 117000").replace(
    "Total: 708000", "Total: 767000")

st.set_page_config(page_title="Invoice Checking Agent", layout="centered")
st.title("Invoice Checking Agent")
st.caption("Reads an invoice, checks the maths, drafts a vendor email on mismatch, "
           "and asks a human before sending anything. Sample invoices only.")

if "agent" not in st.session_state:
    st.session_state.agent = build_agent()
if "result" not in st.session_state:
    st.session_state.result = None
if "config" not in st.session_state:
    st.session_state.config = None


def run_agent(invoice_text: str) -> None:
    thread_id = uuid.uuid4().hex
    st.session_state.config = {"configurable": {"thread_id": thread_id}}
    with st.spinner("Agent is reading and checking the invoice..."):
        st.session_state.result = st.session_state.agent.invoke(
            {"invoice_text": invoice_text, "step_log": [], "trace_id": new_trace_id()},
            st.session_state.config,
        )


uploaded = st.file_uploader("Upload an invoice PDF", type=["pdf"])
col1, col2 = st.columns(2)
if col1.button("Use correct sample invoice"):
    run_agent(CORRECT_SAMPLE)
if col2.button("Use wrong sample invoice"):
    run_agent(WRONG_SAMPLE)
if uploaded is not None and st.button("Check uploaded invoice"):
    try:
        run_agent(extract_text_from_pdf(uploaded.read()))
    except ValueError as exc:
        st.error(str(exc))

result = st.session_state.result
if result:
    st.subheader("Agent steps")
    for step in result.get("step_log", []):
        st.write(f"- {step}")

    invoice = result.get("invoice")
    if invoice:
        st.subheader("Extracted invoice")
        st.json(invoice.model_dump(mode="json"))

    validation = result.get("validation")
    if validation:
        st.subheader("Validation")
        if validation.is_valid:
            st.success(f"Invoice is correct. Expected total: {validation.expected_total}")
        else:
            st.error(f"{len(validation.discrepancies)} discrepancies found. "
                     f"Expected total: {validation.expected_total}")
            st.table([d.model_dump(mode="json") for d in validation.discrepancies])

    interrupts = result.get("__interrupt__")
    if interrupts:
        draft = interrupts[0].value["email_draft"]
        st.subheader("Human approval required")
        st.text_area("Draft email to vendor", value=draft, height=320)
        approve_col, reject_col = st.columns(2)
        if approve_col.button("Approve and send"):
            st.session_state.result = st.session_state.agent.invoke(
                Command(resume="approved"), st.session_state.config)
            st.rerun()
        if reject_col.button("Reject"):
            st.session_state.result = st.session_state.agent.invoke(
                Command(resume="rejected"), st.session_state.config)
            st.rerun()
    elif result.get("final_message"):
        st.info(result["final_message"])