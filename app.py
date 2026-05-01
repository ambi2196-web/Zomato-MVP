import os
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set page config early
st.set_page_config(page_title="Zomato AI Recommendations", page_icon="🍔", layout="wide")

from src.milestone1.ingestion.load_restaurants import load_and_parse_restaurants
from src.milestone1.preferences.models import UserPreferences, BudgetBand
from src.milestone1.integration.filters import filter_restaurants
from src.milestone1.integration.prompts import build_recommendation_prompt
from src.milestone1.llm.engine import generate_recommendations

def main():
    st.title("🍔 Zomato AI Restaurant Recommendations")
    st.markdown("Find the perfect restaurant based on your preferences, powered by AI!")

    # Sidebar for preferences
    st.sidebar.header("Your Preferences")
    
    with st.sidebar.form("preferences_form"):
        location = st.text_input("Location (e.g., Delhi)", value="Delhi")
        budget = st.selectbox("Budget", options=[b.value for b in BudgetBand], index=2) # Default to High
        cuisines_input = st.text_input("Cuisines (comma-separated, e.g., Italian, North Indian)", value="North Indian")
        min_rating = st.slider("Minimum Rating", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
        
        submit_button = st.form_submit_button("Find Restaurants")

    if submit_button:
        with st.spinner("Fetching data and generating recommendations..."):
            try:
                # 1. Ingestion / Load Data
                # Increased limit to get more likely matches, can be adjusted
                restaurants = load_and_parse_restaurants(limit=2000)
                
                # 2. Preferences
                cuisines = [c.strip() for c in cuisines_input.split(",")] if cuisines_input else []
                prefs = UserPreferences(
                    location=location,
                    budget_band=BudgetBand(budget),
                    cuisines=cuisines,
                    min_rating=min_rating
                )
                
                # 3. Filtering
                filtered = filter_restaurants(restaurants, prefs, top_k=5)
                
                if not filtered:
                    st.warning("No restaurants match your strict filters. Try relaxing them (e.g. lower rating, wider budget, or change cuisine)!")
                else:
                    # 4. Building Prompt
                    prompt = build_recommendation_prompt(prefs, filtered)
                    
                    # 5. LLM Engine
                    llm_recs = generate_recommendations(prompt)
                    
                    st.success(f"Found {len(filtered)} matches! Here are your AI-powered recommendations:")
                    
                    # Display results
                    for idx, rec in enumerate(llm_recs):
                        rest_name = rec.get("restaurant_name", "Unknown")
                        explanation = rec.get("explanation", "")
                        
                        # Find the matching restaurant object to get more details
                        matching_rest = next((r for r in filtered if r.name.lower() in rest_name.lower() or rest_name.lower() in r.name.lower()), None)
                        
                        with st.expander(f"{idx + 1}. {rest_name}", expanded=True):
                            st.write(explanation)
                            if matching_rest:
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Rating", f"{matching_rest.rating}/5.0" if matching_rest.rating else "N/A")
                                with col2:
                                    st.metric("Cost for Two", f"₹{matching_rest.cost}" if matching_rest.cost else "N/A")
                                with col3:
                                    st.metric("Location", matching_rest.location or "N/A")
                                st.caption(f"**Cuisines:** {', '.join(matching_rest.cuisines)}")
                            else:
                                st.caption("Extended details unavailable for this recommendation.")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
