
from src.graph import po_graph

result = po_graph.invoke({
    "pdf_path": "C:\\Users\\chaud\\Downloads\\sample_manufacturing_purchase_order.pdf"
})

print("\n========== LANGGRAPH RESULT ==========")

print("STATUS:", result["status"])

print("\nVALIDATION ISSUES:")
print(result["validation_issues"])

print("\nFINAL OUTPUT:")
print(result["final_output"])
