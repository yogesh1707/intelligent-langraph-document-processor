
from src.models import PurchaseOrder
from src.master_data import load_master_parts
from src.validation import (
    validate_purchase_order,
    determine_status
)

# Load approved master data
master_parts = load_master_parts(
    "data/master_parts.csv"
)


def run_test(test_name, part_number, width, thickness,
             length, material):

    po = PurchaseOrder(
        po_number="PO-TEST-001",
        customer="ABC Manufacturing",
        items=[{
            "part_number": part_number,
            "description": "Steel Sheet",
            "width_mm": width,
            "thickness_mm": thickness,
            "length_mm": length,
            "material": material,
            "quantity": 500
        }]
    )

    issues = validate_purchase_order(
        po,
        master_parts
    )

    status = determine_status(issues)

    print("\n" + "=" * 50)
    print("TEST:", test_name)
    print("STATUS:", status)
    print("ISSUES:", issues)


# Scenario 1: Exact master data match
run_test(
    "Exact Match",
    "PRT-10045",
    1200,
    2.5,
    2500,
    "CR Steel"
)

# Scenario 2: Width mismatch
run_test(
    "Dimension Mismatch",
    "PRT-10045",
    1250,
    2.5,
    2500,
    "CR Steel"
)

# Scenario 3: Unknown part number
run_test(
    "Unknown Part",
    "PRT-99999",
    1200,
    2.5,
    2500,
    "CR Steel"
)
