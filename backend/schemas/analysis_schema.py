
from pydantic import BaseModel


class ResidueInput(BaseModel):
    crop: str
    residue_type: str
    quantity_kg: float
    moisture: float
    location: str
    disposal_method: str = "Not Specified"
    storage_available: str
    transport_available: str
    equipment_available: str
    budget_inr: float
    distance_km: float
