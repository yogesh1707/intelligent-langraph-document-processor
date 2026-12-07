
from src.models import PurchaseOrder

po = PurchaseOrder(
    po_number="PO-1001",
    customer="ABC Manufacturing",
    items=[
        {
            "part_number": "PRT-10045",
            "description": "Cold Rolled Steel Sheet",
            "width_mm": 1200,
            "thickness_mm": 2.5,
            "length_mm": 2500,
            "material": "CR Steel",
            "quantity": 500
        }
    ]
)

print(po.model_dump_json(indent=4))
