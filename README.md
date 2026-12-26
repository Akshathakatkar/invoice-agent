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

## Evaluation

- **Golden set** (`eval/golden_set.py`): 6 sample invoices with known correct answers — correct, wrong total, discount, no tax, decimal quantity, and a small wrong total. Current result: 6/6, 100% discrepancy detection accuracy. Rerun after any prompt or model change as regression testing.
- **Unit tests** (`tests/test_validation.py`): 5 passing tests covering validation, rounding tolerance, and the approval gate blocking unapproved sends.
- I do not trust the LLM, I measure it: golden set before release, deterministic checks at runtime, human approval before anything irreversible.

During development, a missing prompt variable once made the extractor hallucinate an entire invoice. Comparing output against known truth caught it — that failure is why the golden set exists.

## Observability

- Every run gets a trace ID; each step (extract, validate, draft, approval) is logged to console and `logs/agent.log`.
- **LangSmith tracing is wired in**: with the LangSmith variables set in `.env` (see `.env.example`), every run is traced end to end — exact prompt, model response, token usage, latency, cost and the full LangGraph node tree. Deterministic Python steps (validation, email drafting) are included in the same trace via `@traceable`, so one trace shows the complete agent execution, not just the LLM call.

## Edge cases

Handled: missing tax, discount or vendor email stay `None` and are never invented; rounding within one paisa passes; decimal quantities; discount applied before tax; scanned PDFs with no text layer raise a clear error instead of hallucinating.

Known limitations: tax is assumed added on subtotal minus discount (not tax-inclusive pricing); if an invoice states a tax amount but no tax rate, the stated tax is trusted; no OCR for scanned invoices; no duplicate-invoice detection; single currency per invoice; in-memory checkpointer, so approval state does not survive a restart.

Production would add a database checkpointer and audit records, real email sending with vendor address validation, OCR or vision fallback for scanned invoices, retries with backoff and rate-limit handling, upload file type and size validation, prompt-injection defence for untrusted invoice text, PII handling in traces, secrets management beyond `.env`, and Docker, CI, health checks and monitoring. Model calls could also be routed through an LLM gateway for spend caps, PII redaction and provider fallback.

## Run it

Requires Python and [uv](https://docs.astral.sh/uv/).

    uv sync
    cp .env.example .env
    # add your OPENAI_API_KEY to .env; LangSmith variables are optional
    uv run streamlit run app.py

Tests and evaluation:

    uv run pytest -q
    uv run python eval/golden_set.py

Sample invoices are in `samples/` — one correct, one with a wrong total. The Streamlit UI also has one-click correct and wrong samples. Sample data only; no real invoices, no real emails sent.
