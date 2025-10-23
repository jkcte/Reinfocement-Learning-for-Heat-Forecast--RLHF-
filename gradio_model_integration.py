#!/usr/bin/env python3
"""
Gradio Model Integration with Cached Weather Data
Connects our smart caching system to the Gradio PPO model
"""

from gradio_client import Client
from data import main, get_feature_vector, load_cached_data
from datetime import datetime, timedelta
import calendar
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
import json
import os

def calculate_day_of_year(year, month, day):
    """Calculate day of year from year, month, day"""
    date_obj = datetime(year, month, day)
    return date_obj.timetuple().tm_yday

def clean_prediction_result(result):
    """
    Clean the prediction result by removing unwanted text
    
    Args:
        result (str): Raw prediction result from model
        
    Returns:
        str: Cleaned prediction result
    """
    if not result:
        return result
    
    # Convert to string if not already
    result_str = str(result)
    
    # Remove "apparent_temperature_mean_" prefix
    result_str = result_str.replace("apparent_temperature_mean_", "")
    
    # Remove "(Â°C)" suffix
    result_str = result_str.replace(" (Â°C)", "")
    
    # Clean up any extra spaces
    result_str = result_str.strip()
    
    return result_str

def map_features_to_gradio_params(features):
    """
    Map our cached features to Gradio model parameters
    
    Args:
        features (dict): Our cached weather features
        
    Returns:
        dict: Mapped parameters for Gradio model
    """
    if not features:
        raise ValueError("No features provided")
    
    # Calculate day of year
    day_of_year = calculate_day_of_year(
        features['year'], 
        features['month'], 
        features['day']
    )
    
    # Map features to Gradio parameters
    gradio_params = {
        'day_of_year_today': float(day_of_year),
        'param_1': float(features['relative_humidity_2m_mean']),
        'param_2': float(features['relative_humidity_2m_min']),
        'param_3': float(features['relative_humidity_2m_max']),
        'param_4': float(features['apparent_temperature_mean']),
        'param_5': float(features['apparent_temperature_min']),
        'param_6': float(features['apparent_temperature_max']),
        'param_7': float(features['temperature_2m_mean']),
        'param_8': float(features['temperature_2m_min']),
        'param_9': float(features['temperature_2m_max']),
        'param_10': float(features['rain_mean']),
        'param_11': float(features['rain_min']),
        'param_12': float(features['rain_max']),
        'param_13': float(features['cloud_cover_mean']),
        'param_14': float(features['cloud_cover_min']),
        'param_15': float(features['cloud_cover_max']),
        'param_16': float(features['wind_direction_100m_mean']),
        'param_17': float(features['wind_direction_100m_min']),
        'param_18': float(features['wind_direction_100m_max']),
        'param_19': float(features['wind_speed_100m_mean']),
        'param_20': float(features['wind_speed_100m_min']),
        'param_21': float(features['wind_speed_100m_max']),
        'param_22': float(features['year']),
    }
    
    return gradio_params

def predict_best_model_for_tomorrow(date_str=None):
    """
    Get prediction from Gradio PPO model using cached weather data
    
    Args:
        date_str (str, optional): Date to use for prediction (YYYY-MM-DD)
                                 If None, uses yesterday's data
    
    Returns:
        tuple: (prediction_result, input_features, gradio_params)
    """
    try:
        # Get features from cache
        if date_str:
            features = get_feature_vector(date_str)
            if not features:
                print(f"No cached data found for {date_str}")
                return None, None, None
        else:
            # Use yesterday's data (default behavior)
            features = main()
            if not features:
                print("No cached data available")
                return None, None, None
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            date_str = yesterday
        
        print(f"Using weather data from: {date_str}")
        
        # Map features to Gradio parameters
        gradio_params = map_features_to_gradio_params(features)
        
        print("Calling Gradio PPO model...")
        print(f"Day of year: {gradio_params['day_of_year_today']}")
        
        # Initialize Gradio client
        client = Client("haharvs/next_day_model_selector_PPO")
        
        # Make prediction
        result = client.predict(
            day_of_year_today=gradio_params['day_of_year_today'],
            param_1=gradio_params['param_1'],
            param_2=gradio_params['param_2'],
            param_3=gradio_params['param_3'],
            param_4=gradio_params['param_4'],
            param_5=gradio_params['param_5'],
            param_6=gradio_params['param_6'],
            param_7=gradio_params['param_7'],
            param_8=gradio_params['param_8'],
            param_9=gradio_params['param_9'],
            param_10=gradio_params['param_10'],
            param_11=gradio_params['param_11'],
            param_12=gradio_params['param_12'],
            param_13=gradio_params['param_13'],
            param_14=gradio_params['param_14'],
            param_15=gradio_params['param_15'],
            param_16=gradio_params['param_16'],
            param_17=gradio_params['param_17'],
            param_18=gradio_params['param_18'],
            param_19=gradio_params['param_19'],
            param_20=gradio_params['param_20'],
            param_21=gradio_params['param_21'],
            param_22=gradio_params['param_22'],
            api_name="/predict_best_model_for_tomorrow"
        )
        
        # Clean the prediction result
        cleaned_result = clean_prediction_result(result)
        
        print(f"Raw prediction result: {result}")
        print(f"Cleaned prediction result: {cleaned_result}")
        return cleaned_result, features, gradio_params
        
    except Exception as e:
        print(f"Error in prediction: {str(e)}")
        return None, None, None

def fetch_tomorrow_forecast(selected_model):
    """
    Fetch tomorrow's weather forecast using the selected model
    
    Args:
        selected_model (str): The model selected by the PPO agent (e.g., "dmi_seamless")
        
    Returns:
        dict: Tomorrow's forecast data
    """
    try:
        print(f"Fetching tomorrow's forecast using model: {selected_model}")
        
        # Setup the Open-Meteo API client with cache and retry on error
        cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
        retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
        openmeteo = openmeteo_requests.Client(session=retry_session)
        
        # Calculate tomorrow's date
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # Make sure all required weather variables are listed here
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": 14.6042,  # Manila coordinates
            "longitude": 120.9822,
            "daily": ["apparent_temperature_max", "apparent_temperature_mean"],
            "models": selected_model,
            "start_date": tomorrow,
            "end_date": tomorrow,
        }
        
        print(f"Fetching forecast for {tomorrow} using {selected_model}")
        responses = openmeteo.weather_api(url, params=params)
        
        # Process first location
        response = responses[0]
        print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
        print(f"Elevation: {response.Elevation()} m asl")
        print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")
        
        # Process daily data
        daily = response.Daily()
        daily_apparent_temperature_max = daily.Variables(0).ValuesAsNumpy()
        daily_apparent_temperature_mean = daily.Variables(1).ValuesAsNumpy()
        
        daily_data = {"date": pd.date_range(
            start=pd.to_datetime(daily.Time(), unit="s", utc=True),
            end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=daily.Interval()),
            inclusive="left"
        )}
        
        daily_data["apparent_temperature_max"] = daily_apparent_temperature_max
        daily_data["apparent_temperature_mean"] = daily_apparent_temperature_mean
        
        daily_dataframe = pd.DataFrame(data=daily_data)
        print(f"\nDaily forecast for {tomorrow}:\n", daily_dataframe)
        
        # Prepare forecast result
        forecast_result = {
            "date": tomorrow,
            "model_used": selected_model,
            "location": {
                "latitude": response.Latitude(),
                "longitude": response.Longitude(),
                "elevation": response.Elevation()
            },
            "apparent_temperature_mean": float(daily_apparent_temperature_mean[0]),
            "apparent_temperature_max": float(daily_apparent_temperature_max[0]),
            "generated_at": datetime.now().isoformat()
        }
        
        return forecast_result
        
    except Exception as e:
        print(f"Error fetching tomorrow's forecast: {str(e)}")
        return None

def save_forecast_to_json(forecast_data, filename="tomorrow_forecast.json"):
    """
    Save forecast data to JSON file
    
    Args:
        forecast_data (dict): Forecast data to save
        filename (str): JSON filename
    """
    try:
        with open(filename, 'w') as f:
            json.dump(forecast_data, f, indent=2, default=str)
        print(f"Forecast saved to {filename}")
        return filename
    except Exception as e:
        print(f"Error saving forecast: {str(e)}")
        return None

def get_heat_index_category(temperature):
    """
    Categorize heat index based on temperature
    
    Args:
        temperature (float): Temperature in Celsius
        
    Returns:
        dict: Category information with level, description, and effects
    """
    if temperature < 27:
        return {
            "level": "Safe",
            "color": "green",
            "description": "Safe conditions",
            "effects": "Normal outdoor activity is safe."
        }
    elif 27 <= temperature <= 32:
        return {
            "level": "Caution", 
            "color": "yellow",
            "description": "Exercise caution",
            "effects": "Fatigue is possible with prolonged exposure."
        }
    elif 32 < temperature <= 41:
        return {
            "level": "Extreme Caution",
            "color": "orange", 
            "description": "Take extra precautions",
            "effects": "Heat cramps and heat exhaustion are possible. Continued activity could lead to heat stroke."
        }
    elif 41 < temperature <= 51:
        return {
            "level": "Danger",
            "color": "red",
            "description": "Dangerous conditions",
            "effects": "Heat cramps and heat exhaustion are more likely. Heat stroke is probable."
        }
    else:  # temperature > 51
        return {
            "level": "Extreme Danger",
            "color": "darkred",
            "description": "Extremely dangerous",
            "effects": "Heat stroke is imminent."
        }

def complete_forecast_workflow(date_str=None):
    """
    Complete workflow: Predict model -> Fetch forecast -> Save to JSON
    
    Args:
        date_str (str, optional): Date to use for model prediction
        
    Returns:
        dict: Complete forecast workflow result
    """
    print("🌤️ Starting Complete Forecast Workflow\n")
    
    # Step 1: Predict best model
    print("📊 Step 1: Predicting best model...")
    selected_model, features, gradio_params = predict_best_model_for_tomorrow(date_str)
    
    if not selected_model:
        print("❌ Failed to predict model")
        return None
    
    print(f"✅ Selected model: {selected_model}")
    
    # Step 2: Fetch tomorrow's forecast
    print(f"\n🔮 Step 2: Fetching tomorrow's forecast...")
    forecast_data = fetch_tomorrow_forecast(selected_model)
    
    if not forecast_data:
        print("❌ Failed to fetch forecast")
        return None
    
    # Step 3: Add heat index categories
    mean_category = get_heat_index_category(forecast_data["apparent_temperature_mean"])
    max_category = get_heat_index_category(forecast_data["apparent_temperature_max"])
    
    forecast_data["heat_index_categories"] = {
        "mean_temperature": mean_category,
        "max_temperature": max_category
    }
    
    # Step 4: Save to JSON
    print(f"\n💾 Step 3: Saving forecast...")
    filename = save_forecast_to_json(forecast_data)
    
    if filename:
        print(f"✅ Complete workflow successful!")
        print(f"📊 Model: {selected_model}")
        print(f"🌡️  Mean temp: {forecast_data['apparent_temperature_mean']:.1f}°C ({mean_category['level']})")
        print(f"🌡️  Max temp: {forecast_data['apparent_temperature_max']:.1f}°C ({max_category['level']})")
        print(f"📁 Saved to: {filename}")
        
        return forecast_data
    
    return None

def batch_predict_multiple_dates():
    """
    Run predictions for all dates in cache
    """
    print("=== Batch Prediction for All Cached Dates ===\n")
    
    all_data = load_cached_data()
    
    if not all_data:
        print("No cached data available for batch prediction")
        return []
    
    results = []
    
    for date_str in sorted(all_data.keys()):
        print(f"\n--- Predicting for {date_str} ---")
        
        result, features, gradio_params = predict_best_model_for_tomorrow(date_str)
        
        if result is not None:
            results.append({
                'date': date_str,
                'prediction': result,
                'day_of_year': gradio_params['day_of_year_today'],
                'features_used': len(features)
            })
            print(f"✅ Success: {result}")
        else:
            print(f"❌ Failed for {date_str}")
    
    print(f"\n=== Batch Results Summary ===")
    print(f"Total dates processed: {len(results)}")
    for r in results:
        print(f"  {r['date']}: {r['prediction']}")
    
    return results

def show_feature_mapping():
    """
    Display the feature mapping for debugging
    """
    print("=== Feature Mapping Reference ===\n")
    
    mapping = [
        ("day_of_year_today", "Calculated from year/month/day", "Day Of Year"),
        ("param_1", "relative_humidity_2m_mean", "Relative Humidity 2M Mean"),
        ("param_2", "relative_humidity_2m_min", "Relative Humidity 2M Min"),
        ("param_3", "relative_humidity_2m_max", "Relative Humidity 2M Max"),
        ("param_4", "apparent_temperature_mean", "Apparent Temperature Mean"),
        ("param_5", "apparent_temperature_min", "Apparent Temperature Min"),
        ("param_6", "apparent_temperature_max", "Apparent Temperature Max"),
        ("param_7", "temperature_2m_mean", "Temperature 2M Mean"),
        ("param_8", "temperature_2m_min", "Temperature 2M Min"),
        ("param_9", "temperature_2m_max", "Temperature 2M Max"),
        ("param_10", "rain_mean", "Rain Mean"),
        ("param_11", "rain_min", "Rain Min"),
        ("param_12", "rain_max", "Rain Max"),
        ("param_13", "cloud_cover_mean", "Cloud Cover Mean"),
        ("param_14", "cloud_cover_min", "Cloud Cover Min"),
        ("param_15", "cloud_cover_max", "Cloud Cover Max"),
        ("param_16", "wind_direction_100m_mean", "Wind Direction 100M Mean"),
        ("param_17", "wind_direction_100m_min", "Wind Direction 100M Min"),
        ("param_18", "wind_direction_100m_max", "Wind Direction 100M Max"),
        ("param_19", "wind_speed_100m_mean", "Wind Speed 100M Mean"),
        ("param_20", "wind_speed_100m_min", "Wind Speed 100M Min"),
        ("param_21", "wind_speed_100m_max", "Wind Speed 100M Max"),
        ("param_22", "year", "Year Min"),
    ]
    
    print(f"{'Gradio Param':<20} {'Our Feature':<30} {'Description'}")
    print("-" * 80)
    for gradio_param, our_feature, description in mapping:
        print(f"{gradio_param:<20} {our_feature:<30} {description}")

def demo_workflow():
    """
    Complete demo of the integration workflow
    """
    print("🌤️ Gradio Model Integration Demo\n")
    
    # Show feature mapping
    show_feature_mapping()
    
    print(f"\n" + "="*60)
    
    # Single prediction using yesterday's data
    print("\n🎯 Single Prediction (Yesterday's Data)")
    result, features, gradio_params = predict_best_model_for_tomorrow()
    
    if result:
        print(f"\n📊 Prediction Summary:")
        print(f"  Date used: {(datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')}")
        print(f"  Day of year: {gradio_params['day_of_year_today']}")
        print(f"  Model prediction: {result}")
        print(f"  Features used: {len(features)}")
        
        # Run complete forecast workflow
        print(f"\n" + "="*60)
        print("\n🔮 Complete Forecast Workflow")
        forecast_result = complete_forecast_workflow()
        
        if forecast_result:
            print(f"\n🎯 Tomorrow's Heat Index Forecast:")
            print(f"  📅 Date: {forecast_result['date']}")
            print(f"  🤖 Model: {forecast_result['model_used']}")
            print(f"  🌡️  Mean: {forecast_result['apparent_temperature_mean']:.1f}°C")
            print(f"  🌡️  Max: {forecast_result['apparent_temperature_max']:.1f}°C")
            
            mean_cat = forecast_result['heat_index_categories']['mean_temperature']
            max_cat = forecast_result['heat_index_categories']['max_temperature']
            print(f"  ⚠️  Mean level: {mean_cat['level']}")
            print(f"  ⚠️  Max level: {max_cat['level']}")

if __name__ == "__main__":
    demo_workflow()