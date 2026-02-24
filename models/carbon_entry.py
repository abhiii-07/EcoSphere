from pydantic import BaseModel

class CarbonInput(BaseModel):
    distance_km: float
    transport_factor: float
    electricity_kwh: float
    shopping_amount: float
    shopping_factor: float