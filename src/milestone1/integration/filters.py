from typing import List
from src.milestone1.ingestion.models import Restaurant
from src.milestone1.preferences.models import UserPreferences, BudgetBand

def filter_restaurants(restaurants: List[Restaurant], preferences: UserPreferences, top_k: int = 15) -> List[Restaurant]:
    filtered = []
    for r in restaurants:
        # Location filter
        if preferences.location and r.location:
            if preferences.location.lower() not in r.location.lower():
                continue
        elif preferences.location and not r.location:
            continue
            
        # Rating filter
        if preferences.min_rating is not None:
            if r.rating is None or r.rating < preferences.min_rating:
                continue
                
        # Budget filter (Assuming cost is in INR for a typical Zomato dataset: Low < 500, Medium 500-1500, High > 1500)
        if preferences.budget_band and r.cost is not None:
            cost = r.cost
            band = preferences.budget_band
            if band == BudgetBand.LOW and cost >= 500:
                continue
            elif band == BudgetBand.MEDIUM and (cost < 500 or cost > 1500):
                continue
            elif band == BudgetBand.HIGH and cost <= 1500:
                continue
        elif preferences.budget_band and r.cost is None:
            continue
            
        # Cuisines filter
        if preferences.cuisines:
            pref_cuisines = [c.lower() for c in preferences.cuisines]
            rest_cuisines = [c.lower() for c in r.cuisines]
            
            matched = False
            for pc in pref_cuisines:
                for rc in rest_cuisines:
                    if pc in rc:
                        matched = True
                        break
                if matched:
                    break
            if not matched:
                continue
                
        filtered.append(r)
        
    # Sort by rating (descending)
    filtered.sort(key=lambda x: x.rating if x.rating is not None else 0.0, reverse=True)
    return filtered[:top_k]
