
from src.pdf_reader import extract_pdf_text

pdf_path = "C:\\Users\\chaud\\Downloads\\sample_manufacturing_purchase_order.pdf"

text = extract_pdf_text(pdf_path)

print("========== EXTRACTED PDF TEXT ==========")
print(text)
