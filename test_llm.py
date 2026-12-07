
from src.pdf_reader import extract_pdf_text
from src.llm_extractor import extract_purchase_order

# 1. Extract text from PDF
pdf_path = "C:\\Users\\chaud\\Downloads\\sample_manufacturing_purchase_order.pdf"

print("Reading purchase order PDF...")

extracted_text = extract_pdf_text(pdf_path)

# 2. Send extracted text to GPT
print("Sending document to LLM...")

purchase_order = extract_purchase_order(
    extracted_text
)

# 3. Display structured output
print("\n========== STRUCTURED PURCHASE ORDER ==========")

print(
    purchase_order.model_dump_json(indent=4)
)

print("\n========== EXTRACTION COMPLETED ==========")
