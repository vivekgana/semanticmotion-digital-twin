from typing import Any
from pydantic import BaseModel, Field

CATEGORIES = [
    "motion_actuation", "control_electronics", "robotics_compute",
    "sensors_manipulation", "power", "mechanical", "other"
]
CONDITIONS = ["new", "new_open_box", "used_tested", "refurbished", "parts_only", "untested"]

class ProductRecord(BaseModel):
    sku: str
    manufacturer: str = ""
    manufacturer_part_number: str = ""
    category: str
    description: str = ""
    specifications: dict[str, Any] = Field(default_factory=dict)
    protocols: list[str] = Field(default_factory=list)
    compatibility: list[str] = Field(default_factory=list)
    condition: str
    quantity: int = Field(ge=0)
    purchase_cost_usd: float = Field(ge=0)
    testing_status: str = "not_tested"
    test_evidence: list[str] = Field(default_factory=list)
    modification_history: list[str] = Field(default_factory=list)
    datasheet_url: str = ""
    photos: list[str] = Field(default_factory=list)
    target_resale_price_usd: float = Field(default=0, ge=0)
    estimated_fees_usd: float = Field(default=0, ge=0)
    shipping_cost_usd: float = Field(default=0, ge=0)
    listing_status: str = "draft"
    sales_region: str = "USA"

def validate_product_record(data):
    record = ProductRecord(**data)
    if record.category not in CATEGORIES:
        raise ValueError(f"category must be one of: {', '.join(CATEGORIES)}")
    if record.condition not in CONDITIONS:
        raise ValueError(f"condition must be one of: {', '.join(CONDITIONS)}")
    if record.sales_region != "USA":
        raise ValueError("Initial launch is restricted to USA.")
    return record

def example_record():
    return {
        "sku": "SMS-DEMO-0001",
        "manufacturer": "Example manufacturer",
        "manufacturer_part_number": "MODEL-TO-BE-VERIFIED",
        "category": "motion_actuation",
        "description": "Example record only; replace with verified product details.",
        "specifications": {"rated_voltage_v": None, "rated_torque_nm": None},
        "protocols": [],
        "compatibility": [],
        "condition": "used_tested",
        "quantity": 1,
        "purchase_cost_usd": 50.0,
        "testing_status": "pending",
        "test_evidence": [],
        "modification_history": [],
        "datasheet_url": "",
        "photos": [],
        "target_resale_price_usd": 95.0,
        "estimated_fees_usd": 12.0,
        "shipping_cost_usd": 9.0,
        "listing_status": "draft",
        "sales_region": "USA"
    }
