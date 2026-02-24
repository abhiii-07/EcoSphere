from fastapi import APIRouter
from pydantic import BaseModel
from services.carbon_calculator import analyze_carbon

router = APIRouter()

class CarbonInput(BaseModel):
    distance_km: float
    transport_factor: float
    electricity_kwh: float
    shopping_amount: float
    shopping_factor: float

@router.post("/analyze")
def analyze(data: CarbonInput):
    return analyze_carbon(data)