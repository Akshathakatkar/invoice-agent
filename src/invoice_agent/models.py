from decimal import Decimal
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(description="Item name as written on the invoice")
    quantity: Decimal = Field(description="Quantity purchased, can be decimal")
    unit_price: Decimal = Field(description="Price per single unit")
    line_total: Decimal = Field(description="Total for this line as stated")


class Invoice(BaseModel):
    vendor_name: str = Field(description="Company that issued the invoice")
    vendor_email: str | None = Field(default=None, description="Vendor email if present")
    invoice_number: str = Field(description="Invoice number or ID")
    invoice_date: str | None = Field(default=None, description="Invoice date as written")
    currency: str = Field(default="INR", description="Currency code, e.g. INR, USD")
    items: list[LineItem] = Field(description="All line items on the invoice")
    subtotal: Decimal = Field(description="Subtotal before tax and discount, as stated")
    tax_rate_percent: Decimal | None = Field(default=None, description="Tax rate like 18 for 18% GST")
    tax_amount: Decimal | None = Field(default=None, description="Tax amount as stated")
    discount_amount: Decimal = Field(default=Decimal("0"), description="Discount, 0 if none")
    total: Decimal = Field(description="Grand total as stated on the invoice")