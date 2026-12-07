
import csv
from pathlib import Path
from typing import Dict, Any


def load_master_parts(csv_path: str) -> Dict[str, Dict[str, Any]]:
    """
    Load approved manufacturing parts data.

    Returns a dictionary indexed by part number.
    """

    path = Path(csv_path)

    if not path.exists():
        raise FileNotFoundError(
            "Master parts file not found: {}".format(path)
        )

    master_parts = {}

    with path.open(
        mode="r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            part_number = row["part_number"].strip().upper()

            master_parts[part_number] = {
                "part_number": part_number,
                "description": row["description"],
                "width_mm": float(row["width_mm"]),
                "thickness_mm": float(row["thickness_mm"]),
                "length_mm": float(row["length_mm"]),
                "material": row["material"].strip(),
                "tolerance_mm": float(row["tolerance_mm"])
            }

    return master_parts
