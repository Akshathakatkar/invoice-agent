from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

CORRECT = [
    "Vendor: ChipWorks Semiconductors",
    "Invoice Number: INV-501",
    "Currency: INR",
    "",
    "Items:",
    "1. Description: AI accelerator chips | Quantity: 10 | Unit Price: 50000 | Line Total: 500000",
    "2. Description: Memory modules | Quantity: 5 | Unit Price: 20000 | Line Total: 100000",
    "",
    "Subtotal: 600000",
    "Tax Rate: 18%",
    "Tax Amount: 108000",
    "Discount: 0",
    "Total: 708000",
]

WRONG = [line.replace("INV-501", "INV-502")
             .replace("Line Total: 500000", "Line Total: 550000")
             .replace("Subtotal: 600000", "Subtotal: 650000")
             .replace("Tax Amount: 108000", "Tax Amount: 117000")
             .replace("Total: 708000", "Total: 767000") for line in CORRECT]


def write_pdf(path: Path, lines: list[str]) -> None:
    pdf = canvas.Canvas(str(path), pagesize=A4)
    pdf.setFont("Helvetica", 11)
    y = 800
    for line in lines:
        pdf.drawString(40, y, line)
        y -= 20
    pdf.save()


if __name__ == "__main__":
    here = Path(__file__).parent
    write_pdf(here / "correct_invoice.pdf", CORRECT)
    write_pdf(here / "wrong_invoice.pdf", WRONG)
    print("Sample PDFs created")