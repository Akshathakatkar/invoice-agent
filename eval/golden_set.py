from invoice_agent.extraction import extract_invoice
from invoice_agent.validation import validate_invoice

CASES = [
    {"name": "correct", "expect_valid": True, "text": """Vendor: ChipWorks Semiconductors
Invoice Number: INV-501
Currency: INR
Items:
1. Description: AI accelerator chips | Quantity: 10 | Unit Price: 50000 | Line Total: 500000
2. Description: Memory modules | Quantity: 5 | Unit Price: 20000 | Line Total: 100000
Subtotal: 600000
Tax Rate: 18%
Tax Amount: 108000
Discount: 0
Total: 708000"""},
    {"name": "wrong_total", "expect_valid": False, "text": """Vendor: ChipWorks Semiconductors
Invoice Number: INV-502
Currency: INR
Items:
1. Description: AI accelerator chips | Quantity: 10 | Unit Price: 50000 | Line Total: 550000
2. Description: Memory modules | Quantity: 5 | Unit Price: 20000 | Line Total: 100000
Subtotal: 650000
Tax Rate: 18%
Tax Amount: 117000
Discount: 0
Total: 767000"""},
    {"name": "with_discount", "expect_valid": True, "text": """Vendor: PixelParts Ltd
Invoice Number: INV-601
Currency: INR
Items:
1. Description: Laptop stands | Quantity: 4 | Unit Price: 2500 | Line Total: 10000
Subtotal: 10000
Tax Rate: 18%
Tax Amount: 1620
Discount: 1000
Total: 10620"""},
    {"name": "no_tax", "expect_valid": True, "text": """Vendor: Freelance Studio
Invoice Number: INV-701
Currency: INR
Items:
1. Description: Logo design | Quantity: 1 | Unit Price: 15000 | Line Total: 15000
Subtotal: 15000
Discount: 0
Total: 15000"""},
    {"name": "decimal_quantity", "expect_valid": True, "text": """Vendor: CableCo
Invoice Number: INV-801
Currency: INR
Items:
1. Description: Copper wire kg | Quantity: 2.5 | Unit Price: 800 | Line Total: 2000
Subtotal: 2000
Tax Rate: 18%
Tax Amount: 360
Discount: 0
Total: 2360"""},
    {"name": "small_wrong", "expect_valid": False, "text": """Vendor: PixelParts Ltd
Invoice Number: INV-602
Currency: INR
Items:
1. Description: Keyboards | Quantity: 3 | Unit Price: 3000 | Line Total: 9000
Subtotal: 9000
Tax Rate: 18%
Tax Amount: 1620
Discount: 0
Total: 10720"""},
]


def main() -> None:
    passed = 0
    for case in CASES:
        invoice = extract_invoice(case["text"])
        result = validate_invoice(invoice)
        ok = result.is_valid == case["expect_valid"]
        passed += ok
        print(f"{case['name']}: extracted vendor={invoice.vendor_name} "
              f"total={invoice.total} valid={result.is_valid} "
              f"expected_valid={case['expect_valid']} -> {'PASS' if ok else 'FAIL'}")
    print(f"\nGolden set: {passed}/{len(CASES)} passed "
          f"({passed / len(CASES) * 100:.0f}% discrepancy detection accuracy)")


if __name__ == "__main__":
    main()