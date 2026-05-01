import os
import pandas as pd
from datasets import load_dataset
from typing import List, Optional
from src.milestone1.ingestion.models import Restaurant

# Setup a cache directory inside the data folder
CACHE_DIR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'cache')
DATASET_NAME = "ManikaSaini/zomato-restaurant-recommendation"

def load_and_parse_restaurants(limit: Optional[int] = None) -> List[Restaurant]:
    """
    Downloads and caches the Zomato dataset, normalizes the data,
    and returns a list of canonical Restaurant objects.
    """
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = os.path.join(CACHE_DIR, 'zomato_dataset.parquet')
    
    # Implement local caching
    if os.path.exists(cache_path):
        print("Loading dataset from local cache...")
        df = pd.read_parquet(cache_path)
    else:
        print(f"Downloading dataset '{DATASET_NAME}' from Hugging Face...")
        # load_dataset caches locally via datasets library as well, but we explicitly
        # save a parquet file to ensure we have a static tabular file we can load instantly.
        dataset = load_dataset(DATASET_NAME, split='train')
        df = dataset.to_pandas()
        
        print(f"Saving dataset to local cache at {cache_path}...")
        df.to_parquet(cache_path, index=False)
    
    if limit is not None:
        df = df.head(limit)
        
    restaurants = []
    
    # Parse into canonical schema
    for _, row in df.iterrows():
        try:
            # Flexible mapping to support varying column names in raw data
            rest_data = {
                'name': row.get('name') or row.get('Restaurant Name') or 'Unknown',
                'location': row.get('location') or row.get('Locality') or row.get('City'),
                'cuisines': row.get('cuisines') or row.get('Cuisines'),
                'cost': row.get('cost') or row.get('Average Cost for two') or row.get('approx_cost(for two people)'),
                'rating': row.get('rating') or row.get('Aggregate rating') or row.get('rate')
            }
            
            restaurant = Restaurant(**rest_data)
            restaurants.append(restaurant)
        except Exception as e:
            print(f"Error parsing row {row.get('Restaurant Name', 'Unknown')}: {e}")
            
    return restaurants
