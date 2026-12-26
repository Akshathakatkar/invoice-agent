from decimal import Decimal

import pytest

from invoice_agent.approval import ApprovalGate
from invoice_agent.models import Invoice, LineItem
from invoice_agent.validation import validate_invoice


def make_invoice(total="708000", line_total="500000", subtotal="600000",
                 tax_amount="108000"):
    return Invoice(
        vendor_name="ChipWorks Semiconductors",
        invoice_number="INV-501",
        currency="INR",
        items=[
            LineItem(description="AI accelerator chips", quantity=Decimal("10"),
                     unit_price=Decimal("50000"), line_total=Decimal(line_total)),
            LineItem(description="Memory modules", quantity=Decimal("5"),
                     unit_price=Decimal("20000"), line_total=Decimal("100000")),
        ],
        subtotal=Decimal(subtotal),
        tax_rate_percent=Decimal("18"),
        tax_amount=Decimal(tax_amount),
        discount_amount=Decimal("0"),
        total=Decimal(total),
    )


def test_correct_invoice_is_valid():
    result = validate_invoice(make_invoice())
    assert result.is_valid
    assert result.discrepancies == []
    assert result.expected_total == Decimal("708000.00")


def test_wrong_line_total_is_flagged():
    result = validate_invoice(make_invoice(
        line_total="550000", subtotal="650000",
        tax_amount="117000", total="767000"))
    assert not result.is_valid
    assert len(result.discrepancies) == 4


def test_rounding_within_one_paisa_passes():
    result = validate_invoice(make_invoice(total="708000.01"))
    assert result.is_valid


def test_approval_gate_blocks_unapproved_send():
    gate = ApprovalGate(draft="hello")
    with pytest.raises(PermissionError):
        gate.send()
    gate.approve()
    assert "approved" in gate.send()


def test_edit_resets_approval():
    gate = ApprovalGate(draft="hello")
    gate.approve()
    gate.edit("changed")
    with pytest.raises(PermissionError):
        gate.send()