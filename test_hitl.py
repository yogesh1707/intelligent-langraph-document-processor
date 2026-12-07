
from uuid import uuid4

from src.graph import (
    process_purchase_order,
    resume_purchase_order
)

# Unique ID identifies this workflow execution.
thread_id = "PO-HITL-" + str(uuid4())

# 1. Process PO using the isolated test master data.
result = process_purchase_order(
    pdf_path="C:\\Users\\chaud\\Downloads\\sample_manufacturing_purchase_order.pdf",
    thread_id=thread_id,
    master_data_path="data/master_parts.csv"
)

# For this test, the graph's initial state needs
# master_data_path. See the small adjustment below.

print("\n========== INITIAL RESULT ==========")
print("STATUS:", result.get("status"))

print("\nINTERRUPT INFORMATION:")
print(result.get("__interrupt__"))

if result.get("__interrupt__"):

    print("\nHuman review is required.")

    # 2. Simulate a human operator's decision.
    result = resume_purchase_order(
        thread_id=thread_id,
        action="approve_exception",
        comment=(
            "Reviewed the dimensional discrepancy. "
            "Approved as a documented exception for this demo."
        ),
        reviewer_id="procurement_reviewer_01"
    )

    print("\n========== AFTER HUMAN REVIEW ==========")
    print("STATUS:", result.get("status"))
    print("DECISION:", result.get("review_decision"))
    print("REVIEWER:", result.get("reviewer_id"))
    print("COMMENT:", result.get("reviewer_comment"))

else:
    print("No human review was triggered.")
