import sys
import argparse
from src.milestone1.ingestion.load_restaurants import load_and_parse_restaurants

def main():
    parser = argparse.ArgumentParser(description="Zomato MVP Data Ingestion CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # ingest-smoke command
    smoke_parser = subparsers.add_parser("ingest-smoke", help="Smoke test the data ingestion process")
    smoke_parser.add_argument("--limit", type=int, default=5, help="Number of records to process")
    # filter-smoke command
    filter_parser = subparsers.add_parser("filter-smoke", help="Smoke test the filtering and prompting logic")
    filter_parser.add_argument("--limit", type=int, default=1000, help="Number of records to load initially")
    filter_parser.add_argument("--location", type=str, default="Delhi", help="Location filter")
    filter_parser.add_argument("--budget", type=str, choices=["Low", "Medium", "High"], default="High", help="Budget band filter")
    filter_parser.add_argument("--cuisines", type=str, default="Italian", help="Comma-separated cuisines")
    filter_parser.add_argument("--min-rating", type=float, default=4.0, help="Minimum rating filter")
    
    args = parser.parse_args()
    
    if args.command == "ingest-smoke":
        print(f"Running ingest-smoke with limit={args.limit}...")
        try:
            restaurants = load_and_parse_restaurants(limit=args.limit)
            print(f"\nSuccessfully loaded and parsed {len(restaurants)} restaurants.")
            for i, r in enumerate(restaurants):
                print(f"\n[{i+1}] {r.name}")
                print(f"    Location: {r.location}")
                print(f"    Cuisines: {r.cuisines}")
                print(f"    Cost: {r.cost}")
                print(f"    Rating: {r.rating}")
        except Exception as e:
            print(f"Error during ingestion: {e}")
            sys.exit(1)
    elif args.command == "filter-smoke":
        print(f"Running filter-smoke with limit={args.limit}...")
        try:
            restaurants = load_and_parse_restaurants(limit=args.limit)
            
            from src.milestone1.preferences.models import UserPreferences, BudgetBand
            from src.milestone1.integration.filters import filter_restaurants
            from src.milestone1.integration.prompts import build_recommendation_prompt
            
            prefs = UserPreferences(
                location=args.location,
                budget_band=BudgetBand(args.budget) if args.budget else None,
                cuisines=[c.strip() for c in args.cuisines.split(",")] if args.cuisines else [],
                min_rating=args.min_rating
            )
            
            filtered = filter_restaurants(restaurants, prefs)
            prompt = build_recommendation_prompt(prefs, filtered)
            
            print(f"\nFound {len(filtered)} matches out of {len(restaurants)} loaded restaurants.")
            print("\n" + "="*60)
            print("GENERATED PROMPT:")
            print("="*60)
            print(prompt)
            print("="*60)
            
        except Exception as e:
            print(f"Error during filtering: {e}")
            sys.exit(1)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
