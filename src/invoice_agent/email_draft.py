from invoice_agent.models import Invoice
from invoice_agent.validation import ValidationResult
from langsmith import traceable

@traceable(name = "draft_vendor_email")
def draft_vendor_email(invoice: Invoice, result: ValidationResult) -> str:
    lines = [
        f"Subject: Invoice {invoice.invoice_number} - amount discrepancy",
        "",
        f"Dear {invoice.vendor_name} team,",
        "",
        f"We reviewed invoice {invoice.invoice_number} and found the following "
        "discrepancies between the stated amounts and our recalculation:",
        "",
    ]
    for d in result.discrepancies:
        lines.append(
            f"- {d.field}: stated {invoice.currency} {d.stated}, "
            f"expected {invoice.currency} {d.expected} "
            f"(difference {invoice.currency} {d.difference})"
        )
    lines += [
        "",
        f"Our recalculated total is {invoice.currency} {result.expected_total}, "
        f"against the stated total of {invoice.currency} {invoice.total}.",
        "",
        "Please review and issue a corrected invoice.",
        "",
        "Regards,",
        "Accounts Team",
    ]
    return "\n".join(lines)