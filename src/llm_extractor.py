
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from src.models import PurchaseOrder

load_dotenv()


def extract_purchase_order(extracted_text: str) -> PurchaseOrder:
    """
    Extract structured purchase order information
    from unstructured PDF text using an LLM.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing from .env"
        )

    model_name = os.getenv(
        "OPENAI_MODEL",
        "gpt-4o-mini"
    )

    llm = ChatOpenAI(
        model=model_name,
        temperature=0,
        api_key=api_key
    )

    structured_llm = llm.with_structured_output(
        PurchaseOrder
    )

    prompt = f"""
You are an expert manufacturing purchase order
information extraction assistant.

Your task is to extract information from the
following unstructured purchase order text.

IMPORTANT INSTRUCTIONS:

1. Extract only information explicitly present.
2. Never invent missing values.
3. Preserve part numbers exactly.
4. Convert all dimensions to millimeters.
5. Convert inches to millimeters using 25.4.
6. Convert centimeters to millimeters using 10.
7. Extract material specifications.
8. Extract quantities as integers.
9. Extract unit price and extended amount when available.
10. Extract freight terms and total PO amount.
11. Extract additional manufacturing instructions.
12. Return null for missing or ambiguous fields.
13. Do not confuse unit price with extended amount.

PURCHASE ORDER DOCUMENT:

{extracted_text}
"""

    result = structured_llm.invoke(prompt)

    return result
