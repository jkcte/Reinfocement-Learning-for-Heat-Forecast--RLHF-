import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
import json
import os
from datetime import datetime, timedelta
import numpy as np

# Configuration
CACHE_FILE = "weather_cache.json"
LOCATION = {"latitude": 14.6042, "longitude": 120.9822}

def load_cache():
    """Load existing cache or create empty cache structure"""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            pass
    
    return {
        "metadata": {
            "last_updated": None,
            "location": LOCATION
        },
        "daily_data": {}
    }

def save_cache(cache_data):
    """Save cache data to JSON file"""
    cache_data["metadata"]["last_updated"] = datetime.now().isoformat()
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache_data, f, indent=2, default=str)

def should_fetch_data():
    """Check if yesterday's data is missing from cache"""
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    cache = load_cache()
    return yesterday not in cache.get("daily_data", {})

def calculate_hourly_aggregations(hourly_dataframe):
    """Calculate mean, max, min for hourly data"""
    aggregations = {}
    
    # Group by date and calculate aggregations
    hourly_dataframe['date_only'] = hourly_dataframe['date'].dt.date
    grouped = hourly_dataframe.groupby('date_only')
    
    for column in ['rain', 'wind_speed_100m', 'wind_direction_100m']:
        if column in hourly_dataframe.columns:
            agg_data = grouped[column].agg(['mean', 'max', 'min'])
            for stat in ['mean', 'max', 'min']:
                aggregations[f"{column}_{stat}"] = agg_data[stat].iloc[0] if not agg_data.empty else 0
    
    return aggregations

def extract_time_features(date_str):
    """Extract temporal features from date string"""
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    return {
        "year": date_obj.year,
        "month": date_obj.month,
        "day": date_obj.day,
        "day_of_week": date_obj.weekday(),
        "is_weekend": date_obj.weekday() >= 5
    }

def setup_api_client():
    """Setup the Open-Meteo API client with cache and retry on error"""
    cache_session = requests_cache.CachedSession('.cache', expire_after = -1)
    retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
    return openmeteo_requests.Client(session = retry_session)

def fetch_weather_data(target_date):
    """Fetch weather data for a specific date"""
    openmeteo = setup_api_client()
    
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": LOCATION["latitude"],
        "longitude": LOCATION["longitude"],
        "start_date": target_date,
        "end_date": target_date,
        "daily": ["temperature_2m_max", "temperature_2m_min", "temperature_2m_mean", 
                 "apparent_temperature_mean", "apparent_temperature_max", "apparent_temperature_min", 
                 "relative_humidity_2m_mean", "relative_humidity_2m_max", "relative_humidity_2m_min", 
                 "cloud_cover_mean", "cloud_cover_max", "cloud_cover_min"],
        "hourly": ["rain", "wind_speed_100m", "wind_direction_100m"],
    }
    
    responses = openmeteo.weather_api(url, params=params)
    
    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    print(f"Elevation: {response.Elevation()} m asl")
    print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process hourly data. The order of variables needs to be the same as requested.
    hourly = response.Hourly()
    hourly_rain = hourly.Variables(0).ValuesAsNumpy()
    hourly_wind_speed_100m = hourly.Variables(1).ValuesAsNumpy()
    hourly_wind_direction_100m = hourly.Variables(2).ValuesAsNumpy()

    hourly_data = {"date": pd.date_range(
        start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
        end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
        freq = pd.Timedelta(seconds = hourly.Interval()),
        inclusive = "left"
    )}

    hourly_data["rain"] = hourly_rain
    hourly_data["wind_speed_100m"] = hourly_wind_speed_100m
    hourly_data["wind_direction_100m"] = hourly_wind_direction_100m

    hourly_dataframe = pd.DataFrame(data = hourly_data)
    print(f"\nHourly data for {target_date}\n", hourly_dataframe)

    # Process daily data. The order of variables needs to be the same as requested.
    daily = response.Daily()
    daily_temperature_2m_max = daily.Variables(0).ValuesAsNumpy()
    daily_temperature_2m_min = daily.Variables(1).ValuesAsNumpy()
    daily_temperature_2m_mean = daily.Variables(2).ValuesAsNumpy()
    daily_apparent_temperature_mean = daily.Variables(3).ValuesAsNumpy()
    daily_apparent_temperature_max = daily.Variables(4).ValuesAsNumpy()
    daily_apparent_temperature_min = daily.Variables(5).ValuesAsNumpy()
    daily_relative_humidity_2m_mean = daily.Variables(6).ValuesAsNumpy()
    daily_relative_humidity_2m_max = daily.Variables(7).ValuesAsNumpy()
    daily_relative_humidity_2m_min = daily.Variables(8).ValuesAsNumpy()
    daily_cloud_cover_mean = daily.Variables(9).ValuesAsNumpy()
    daily_cloud_cover_max = daily.Variables(10).ValuesAsNumpy()
    daily_cloud_cover_min = daily.Variables(11).ValuesAsNumpy()

    daily_data = {"date": pd.date_range(
        start = pd.to_datetime(daily.Time(), unit = "s", utc = True),
        end = pd.to_datetime(daily.TimeEnd(), unit = "s", utc = True),
        freq = pd.Timedelta(seconds = daily.Interval()),
        inclusive = "left"
    )}

    daily_data["temperature_2m_max"] = daily_temperature_2m_max
    daily_data["temperature_2m_min"] = daily_temperature_2m_min
    daily_data["temperature_2m_mean"] = daily_temperature_2m_mean
    daily_data["apparent_temperature_mean"] = daily_apparent_temperature_mean
    daily_data["apparent_temperature_max"] = daily_apparent_temperature_max
    daily_data["apparent_temperature_min"] = daily_apparent_temperature_min
    daily_data["relative_humidity_2m_mean"] = daily_relative_humidity_2m_mean
    daily_data["relative_humidity_2m_max"] = daily_relative_humidity_2m_max
    daily_data["relative_humidity_2m_min"] = daily_relative_humidity_2m_min
    daily_data["cloud_cover_mean"] = daily_cloud_cover_mean
    daily_data["cloud_cover_max"] = daily_cloud_cover_max
    daily_data["cloud_cover_min"] = daily_cloud_cover_min

    daily_dataframe = pd.DataFrame(data = daily_data)
    print(f"\nDaily data for {target_date}\n", daily_dataframe)
    
    return hourly_dataframe, daily_dataframe

def process_and_cache_data(target_date):
    """Fetch, process and cache weather data for target date"""
    print(f"Fetching weather data for {target_date}...")
    
    # Fetch raw data
    hourly_df, daily_df = fetch_weather_data(target_date)
    
    # Calculate hourly aggregations
    hourly_aggs = calculate_hourly_aggregations(hourly_df)
    
    # Extract temporal features
    time_features = extract_time_features(target_date)
    
    # Process daily features
    daily_features = {}
    for column in daily_df.columns:
        if column != 'date' and len(daily_df[column]) > 0:
            daily_features[column] = float(daily_df[column].iloc[0])
    
    # Combine all features
    processed_data = {
        **time_features,
        "hourly_aggregations": hourly_aggs,
        "daily_features": daily_features
    }
    
    # Load cache and add new data
    cache = load_cache()
    cache["daily_data"][target_date] = processed_data
    
    # Save updated cache
    save_cache(cache)
    print(f"Data for {target_date} cached successfully!")
    
    return processed_data

def load_cached_data(date_str=None):
    """Load cached data for a specific date or all data"""
    cache = load_cache()
    
    if date_str:
        return cache["daily_data"].get(date_str)
    else:
        return cache["daily_data"]

def get_feature_vector(date_str):
    """Get complete feature vector for ML from cached data"""
    data = load_cached_data(date_str)
    if not data:
        return None
    
    features = {}
    
    # Add temporal features
    features.update({
        "year": data["year"],
        "month": data["month"], 
        "day": data["day"],
        "day_of_week": data["day_of_week"],
        "is_weekend": int(data["is_weekend"])
    })
    
    # Add hourly aggregations
    features.update(data["hourly_aggregations"])
    
    # Add daily features
    features.update(data["daily_features"])
    
    return features

def main():
    """Main function - smart caching logic"""
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    if should_fetch_data():
        print(f"Yesterday's data ({yesterday}) missing. Fetching from API...")
        process_and_cache_data(yesterday)
    else:
        print(f"Yesterday's data ({yesterday}) already cached. Loading from file...")
    
    # Load yesterday's features for ML
    features = get_feature_vector(yesterday)
    
    if features:
        print(f"\nFeature vector for {yesterday}:")
        print(f"Total features: {len(features)}")
        for key, value in features.items():
            print(f"  {key}: {value}")
        return features
    else:
        print(f"No data available for {yesterday}")
        return None

if __name__ == "__main__":
    main()