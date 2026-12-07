
from typing import List, Dict, Any
from src.models import PurchaseOrder


DIMENSION_FIELDS = [
    "width_mm",
    "thickness_mm",
    "length_mm"
]


def validate_purchase_order(
    purchase_order: PurchaseOrder,
    master_parts: Dict[str, Dict[str, Any]]
) -> List[Dict[str, Any]]:

    issues = []

    for index, item in enumerate(purchase_order.items):

        part_number = item.part_number

        # Check mandatory part number
        if not part_number:
            issues.append({
                "severity": "REVIEW",
                "field": "items[{}].part_number".format(index),
                "message": "Part number is missing."
            })
            continue

        # Lookup approved master data
        master = master_parts.get(
            part_number.strip().upper()
        )

        # Unknown part number
        if master is None:
            issues.append({
                "severity": "FAIL",
                "field": "items[{}].part_number".format(index),
                "message": "Part number not found in approved master data.",
                "extracted_value": part_number
            })
            continue

        # Validate dimensions
        tolerance = master["tolerance_mm"]

        for field in DIMENSION_FIELDS:

            extracted_value = getattr(item, field)
            master_value = master[field]

            if extracted_value is None:
                issues.append({
                    "severity": "REVIEW",
                    "field": "items[{}].{}".format(index, field),
                    "message": "Mandatory dimension is missing.",
                    "master_value": master_value
                })

            elif abs(extracted_value - master_value) > tolerance:
                issues.append({
                    "severity": "REVIEW",
                    "field": "items[{}].{}".format(index, field),
                    "message": "Dimension differs from approved master data.",
                    "extracted_value": extracted_value,
                    "master_value": master_value,
                    "tolerance_mm": tolerance
                })

        # Validate material
        if not item.material:
            issues.append({
                "severity": "REVIEW",
                "field": "items[{}].material".format(index),
                "message": "Material specification is missing."
            })

        elif item.material.strip().casefold() != master["material"].strip().casefold():
            issues.append({
                "severity": "REVIEW",
                "field": "items[{}].material".format(index),
                "message": "Material does not match approved master data.",
                "extracted_value": item.material,
                "master_value": master["material"]
            })

        # Validate quantity
        if item.quantity is None or item.quantity <= 0:
            issues.append({
                "severity": "REVIEW",
                "field": "items[{}].quantity".format(index),
                "message": "Missing or invalid quantity."
            })

    return issues


def determine_status(issues: List[Dict[str, Any]]) -> str:

    if any(issue["severity"] == "FAIL" for issue in issues):
        return "REJECTED"

    if issues:
        return "NEEDS_REVIEW"

    return "APPROVED"
