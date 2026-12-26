import io
import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pypdf import PdfReader

from invoice_agent.models import Invoice

load_dotenv()


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    if not text.strip():
        raise ValueError("No text found in PDF. It may be a scanned image needing OCR.")
    return text


EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You extract structured data from invoices. "
     "Copy vendor name and invoice number exactly as written, character by character. "
     "Extract every line item. For each item, quantity, unit price and line total "
     "must come from that item's own line. "
     "Only use values present in the invoice text. "
     "If a field is not present, leave it null. Never invent, guess or calculate values. "
     "Copy amounts exactly as stated, even if the invoice maths looks wrong."),
    ("human", "Extract the invoice fields from this text:\n\n{invoice_text}"),
])


def extract_invoice(invoice_text: str) -> Invoice:
    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
    )
    structured_llm = llm.with_structured_output(Invoice)
    chain = EXTRACTION_PROMPT | structured_llm
    return chain.invoke({"invoice_text": invoice_text})