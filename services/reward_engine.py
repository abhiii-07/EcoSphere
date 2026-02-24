from config import BASELINE_DAILY

def calculate_rewards(total_emission):
    carbon_saved = BASELINE_DAILY - total_emission
    
    if carbon_saved < 0:
        carbon_saved = 0
    
    points = carbon_saved * 100
    
    return {
        "carbon_saved": round(carbon_saved, 2),
        "green_points": int(points)
    }