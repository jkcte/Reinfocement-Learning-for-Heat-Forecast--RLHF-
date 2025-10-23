#!/usr/bin/env python3
"""
Test script to demonstrate the smart caching system
"""

from data import main, load_cached_data, get_feature_vector, should_fetch_data
from datetime import datetime, timedelta
import json

def test_caching_system():
    """Test the caching functionality"""
    print("=== Weather Data Smart Caching System Test ===\n")
    
    # Test 1: Check cache status
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    print(f"Target date (yesterday): {yesterday}")
    print(f"Need to fetch data: {should_fetch_data()}")
    
    # Test 2: Run main function (will cache if needed)
    print("\n--- Running main function ---")
    features = main()
    
    # Test 3: Show cached data
    if features:
        print(f"\n--- Feature Analysis ---")
        temporal_features = ["year", "month", "day", "day_of_week", "is_weekend"]
        hourly_features = [k for k in features.keys() if any(x in k for x in ["rain", "wind_speed", "wind_direction"])]
        daily_features = [k for k in features.keys() if k not in temporal_features and k not in hourly_features]
        
        print(f"Temporal features ({len(temporal_features)}): {temporal_features}")
        print(f"Hourly aggregations ({len(hourly_features)}): {hourly_features}")
        print(f"Daily weather features ({len(daily_features)}): {daily_features}")
        print(f"Total feature count: {len(features)}")
    
    # Test 4: Load all cached data
    print(f"\n--- All Cached Data ---")
    all_data = load_cached_data()
    print(f"Dates in cache: {list(all_data.keys())}")
    
    # Test 5: Show cache file structure
    try:
        with open("weather_cache.json", "r") as f:
            cache_structure = json.load(f)
        print(f"\n--- Cache File Structure ---")
        print(f"Metadata: {cache_structure['metadata']}")
        print(f"Daily data keys: {list(cache_structure['daily_data'].keys())}")
    except FileNotFoundError:
        print("Cache file not found")

if __name__ == "__main__":
    test_caching_system()