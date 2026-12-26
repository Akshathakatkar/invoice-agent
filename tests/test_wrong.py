from langgraph.types import Command

from invoice_agent.agent import build_agent

text = """Vendor: ChipWorks Semiconductors
Invoice Number: INV-502
Currency: INR

Items:
1. Description: AI accelerator chips | Quantity: 10 | Unit Price: 50000 | Line Total: 550000
2. Description: Memory modules | Quantity: 5 | Unit Price: 20000 | Line Total: 100000

Subtotal: 650000
Tax Rate: 18%
Tax Amount: 117000
Discount: 0
Total: 767000"""

agent = build_agent()
config = {"configurable": {"thread_id": "demo-2"}}

result = agent.invoke({"invoice_text": text, "step_log": []}, config)
print("STEP LOG:", result["step_log"])
print("INTERRUPT:", result["__interrupt__"][0].value["question"])
print("DRAFT:\n", result["__interrupt__"][0].value["email_draft"])

resumed = agent.invoke(Command(resume="approved"), config)
print("FINAL LOG:", resumed["step_log"])
print("FINAL:", resumed["final_message"])