from decimal import Decimal

from pydantic import BaseModel

from invoice_agent.models import Invoice
from langsmith import traceable

TOLERANCE = Decimal("0.01")


class Discrepancy(BaseModel):
    field: str
    expected: Decimal
    stated: Decimal
    difference: Decimal


class ValidationResult(BaseModel):
    is_valid: bool
    discrepancies: list[Discrepancy]
    expected_total: Decimal


def _check(discrepancies, field, expected, stated):
    difference = stated - expected
    if abs(difference) > TOLERANCE:
        discrepancies.append(Discrepancy(
            field=field, expected=expected, stated=stated, difference=difference,
        ))

@traceable(name="validate_invoice")
def validate_invoice(invoice: Invoice) -> ValidationResult:
    discrepancies: list[Discrepancy] = []

    expected_subtotal = Decimal("0")
    for item in invoice.items:
        expected_line = item.quantity * item.unit_price
        _check(discrepancies, f"line:{item.description}", expected_line, item.line_total)
        expected_subtotal += expected_line

    _check(discrepancies, "subtotal", expected_subtotal, invoice.subtotal)

    taxable = expected_subtotal - invoice.discount_amount
    expected_tax = invoice.tax_amount or Decimal("0")
    if invoice.tax_rate_percent is not None:
        expected_tax = (taxable * invoice.tax_rate_percent / Decimal("100")).quantize(Decimal("0.01"))
        if invoice.tax_amount is not None:
            _check(discrepancies, "tax_amount", expected_tax, invoice.tax_amount)

    expected_total = taxable + expected_tax
    _check(discrepancies, "total", expected_total, invoice.total)

    return ValidationResult(
        is_valid=len(discrepancies) == 0,
        discrepancies=discrepancies,
        expected_total=expected_total,
    )