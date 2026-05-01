from typing import List
from src.milestone1.ingestion.models import Restaurant
from src.milestone1.preferences.models import UserPreferences

def build_recommendation_prompt(preferences: UserPreferences, restaurants: List[Restaurant]) -> str:
    prompt = "You are a helpful restaurant recommendation assistant.\n"
    prompt += "Based on the following user preferences, please recommend the top restaurants from the provided list.\n"
    prompt += "CRITICAL INSTRUCTION: You MUST ONLY recommend restaurants from the provided list below. Do not make up any restaurants.\n\n"
    
    prompt += "User Preferences:\n"
    if preferences.location:
        prompt += f"- Location: {preferences.location}\n"
    if preferences.budget_band:
        prompt += f"- Budget: {preferences.budget_band.value}\n"
    if preferences.min_rating is not None:
        prompt += f"- Minimum Rating: {preferences.min_rating}\n"
    if preferences.cuisines:
        prompt += f"- Cuisines: {', '.join(preferences.cuisines)}\n"
        
    prompt += "\nAvailable Restaurants:\n"
    if not restaurants:
        prompt += "No restaurants match the given filters.\n"
    else:
        for i, r in enumerate(restaurants):
            cost_str = f"₹{r.cost}" if r.cost is not None else "Unknown"
            rating_str = f"{r.rating}/5.0" if r.rating is not None else "Unrated"
            cuisines_str = ", ".join(r.cuisines) if r.cuisines else "Unknown"
            location_str = r.location if r.location else "Unknown"
            
            prompt += f"[{i+1}] {r.name}\n"
            prompt += f"    Location: {location_str}\n"
            prompt += f"    Cuisines: {cuisines_str}\n"
            prompt += f"    Cost for two: {cost_str}\n"
            prompt += f"    Rating: {rating_str}\n\n"
            
    prompt += "Please provide a brief, engaging recommendation summarizing why the user might like these specific options from the list above."
    
    return prompt
