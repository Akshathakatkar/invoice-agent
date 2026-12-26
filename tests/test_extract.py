from langgraph.types import Command

from invoice_agent.agent import build_agent

text = """Vendor: ChipWorks Semiconductors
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

agent = build_agent()
config = {"configurable": {"thread_id": "demo-1"}}
result = agent.invoke({"invoice_text": text, "step_log": []}, config)
print(result["step_log"])
print(result["final_message"])