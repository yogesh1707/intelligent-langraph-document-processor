
from typing import Optional, List
from pydantic import BaseModel, Field


class PurchaseOrderItem(BaseModel):
    """One manufacturing line item."""

    part_number: Optional[str] = None
    description: Optional[str] = None

    width_mm: Optional[float] = None
    thickness_mm: Optional[float] = None
    length_mm: Optional[float] = None

    material: Optional[str] = None
    quantity: Optional[int] = None

    delivery_date: Optional[str] = None

    unit_price: Optional[float] = None
    extended_amount: Optional[float] = None


class PurchaseOrder(BaseModel):
    """Structured manufacturing purchase order."""

    po_number: Optional[str] = None
    customer: Optional[str] = None

    items: List[PurchaseOrderItem] = Field(
        default_factory=list
    )

    freight: Optional[str] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None

    additional_notes: Optional[str] = None
