#!/usr/bin/env python3
"""
Command Line Interface for Weather Model Prediction
Quick tool to test the Gradio model integration
"""

import argparse
from gradio_model_integration import (
    predict_best_model_for_tomorrow, 
    batch_predict_multiple_dates,
    show_feature_mapping,
    demo_workflow
)
from data import main, load_cached_data
from datetime import datetime, timedelta

def cli_predict(date_str=None):
    """CLI prediction function"""
    print("🌤️ Weather-Based Model Prediction CLI\n")
    
    if date_str:
        print(f"🎯 Predicting for date: {date_str}")
        result, features, gradio_params = predict_best_model_for_tomorrow(date_str)
    else:
        print("🎯 Predicting for yesterday's data")
        result, features, gradio_params = predict_best_model_for_tomorrow()
    
    if result:
        print(f"\n✅ SUCCESS!")
        print(f"📊 Prediction: {result}")
        print(f"📅 Day of year: {gradio_params['day_of_year_today']}")
        print(f"🌡️  Temperature range: {gradio_params['param_8']:.1f}°C to {gradio_params['param_9']:.1f}°C")
        print(f"💧 Humidity range: {gradio_params['param_2']:.1f}% to {gradio_params['param_3']:.1f}%")
        print(f"🌧️  Rain range: {gradio_params['param_11']:.1f}mm to {gradio_params['param_12']:.1f}mm")
    else:
        print("❌ Prediction failed")

def cli_show_cache():
    """Show cache status"""
    print("📋 Cache Status\n")
    
    all_data = load_cached_data()
    if all_data:
        print(f"📅 Available dates: {', '.join(sorted(all_data.keys()))}")
        print(f"📊 Total entries: {len(all_data)}")
        
        # Show latest entry details
        latest_date = max(all_data.keys())
        latest_data = all_data[latest_date]
        print(f"\n🕐 Latest entry: {latest_date}")
        print(f"   🌡️  Temperature: {latest_data['daily_features']['temperature_2m_mean']:.1f}°C")
        print(f"   💧 Humidity: {latest_data['daily_features']['relative_humidity_2m_mean']:.1f}%")
        print(f"   🌧️  Rain: {latest_data['hourly_aggregations']['rain_mean']}mm")
    else:
        print("❌ No cached data found")

def main():
    parser = argparse.ArgumentParser(description="Weather-Based Model Prediction CLI")
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Predict command
    predict_parser = subparsers.add_parser('predict', help='Make a prediction')
    predict_parser.add_argument('--date', type=str, help='Date to predict for (YYYY-MM-DD)')
    
    # Batch command
    batch_parser = subparsers.add_parser('batch', help='Run batch predictions for all cached dates')
    
    # Cache command
    cache_parser = subparsers.add_parser('cache', help='Show cache status')
    
    # Mapping command
    mapping_parser = subparsers.add_parser('mapping', help='Show feature mapping')
    
    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run full demo workflow')
    
    args = parser.parse_args()
    
    if args.command == 'predict':
        cli_predict(args.date)
    elif args.command == 'batch':
        batch_predict_multiple_dates()
    elif args.command == 'cache':
        cli_show_cache()
    elif args.command == 'mapping':
        show_feature_mapping()
    elif args.command == 'demo':
        demo_workflow()
    else:
        # Default: show help and run a quick prediction
        parser.print_help()
        print("\n" + "="*50)
        print("Running quick prediction with yesterday's data:")
        cli_predict()

if __name__ == "__main__":
    main()