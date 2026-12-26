# Invoice Checking Agent

An AI agent that reads an invoice PDF, checks whether the items add up to the stated total, and — if they do not match — drafts an email to the vendor and asks a human to approve it before anything is sent.

Built as a take-home assignment for an AI Agent Developer role.

## Architecture

PDF -> text (PyPDF)
    -> structured extraction (LangChain + LLM + Pydantic schema)
    -> deterministic validation (plain Python, Decimal maths)
    -> LangGraph conditional edge
         valid    -> done, no email needed
         mismatch -> draft vendor email -> human approval interrupt -> approve / reject

- **LangChain** handles the single LLM step: prompt, model, structured output.
- **LangGraph** orchestrates the multi-step flow: shared state, nodes, a conditional edge after validation, and an `interrupt()` that pauses the graph for human approval. A checkpointer persists state while paused, and the graph resumes with the human's decision.
- **The LLM extracts, Python calculates.** Amounts are copied exactly as stated on the invoice, even if the invoice maths is wrong. Validation then recomputes every line total, the subtotal, tax and grand total with `Decimal` arithmetic and a 0.01 tolerance. LLMs are unreliable at arithmetic, so money maths never goes through the model.
- **No RAG.** One invoice fits in the model's context; there is no corpus to search. Retrieval would matter for searching thousands of past invoices or vendor contracts, not for checking a single document.
- **Email drafting is a deterministic template**, not an LLM, so the figures in the vendor email cannot be hallucinated.
- **Human approval gate:** sending is blocked in code unless a human approves. Editing the draft resets approval to pending. Draft-only mode: nothing is actually sent.
- **LangSmith tracing is wired in**: with the LangSmith variables set in `.env` (see `.env.example`), every run is traced end to end — exact prompt, model response, token usage, latency, cost and the full LangGraph node tree. Deterministic Python steps (validation, email drafting) are included in the same trace via `@traceable`, so one trace shows the complete agent execution, not just the LLM call.
- 
## Evaluation

- **Golden set** (`eval/golden_set.py`): 6 sample invoices with known correct answers — correct, wrong total, discount, no tax, decimal quantity, and a small wrong total. Current result: 6/6, 100% discrepancy detection accuracy. Rerun after any prompt or model change as regression testing.
- **Unit tests** (`tests/`): 5 passing tests covering validation, rounding tolerance, and the approval gate blocking unapproved sends.
- I do not trust the LLM, I measure it: golden set before release, deterministic checks at runtime, human approval before anything irreversible.

During development, a missing prompt variable once made the extractor hallucinate an entire invoice. Comparing output against known truth caught it — that failure is
