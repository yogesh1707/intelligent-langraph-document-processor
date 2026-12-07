
import fitz


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from a PDF document.
    Supports text-based PDFs.
    """

    document = fitz.open(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(document):
        page_text = page.get_text("text")

        extracted_pages.append(
            f"\n--- PAGE {page_number + 1} ---\n"
            f"{page_text}"
        )

    document.close()

    extracted_text = "\n".join(extracted_pages)

    if not extracted_text.strip():
        raise ValueError(
            "No text extracted. PDF may require OCR."
        )

    return extracted_text
