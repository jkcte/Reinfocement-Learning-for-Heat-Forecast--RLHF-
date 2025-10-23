#!/usr/bin/env python3
"""
Heat Index Forecast System - Main CLI
Complete system for predicting and displaying heat index forecasts
"""

import argparse
import webbrowser
import time
from gradio_model_integration import complete_forecast_workflow, demo_workflow
from flask_app import app
import threading

def run_forecast_workflow():
    """Run the complete forecast workflow"""
    print("🌤️ Heat Index Forecast System\n")
    print("Running complete forecast workflow...")
    
    result = complete_forecast_workflow()
    
    if result:
        print(f"\n✅ Forecast Generated Successfully!")
        print(f"📅 Date: {result['date']}")
        print(f"🤖 Model: {result['model_used']}")
        print(f"🌡️  Mean: {result['apparent_temperature_mean']:.1f}°C ({result['heat_index_categories']['mean_temperature']['level']})")
        print(f"🌡️  Max: {result['apparent_temperature_max']:.1f}°C ({result['heat_index_categories']['max_temperature']['level']})")
        return True
    else:
        print("❌ Failed to generate forecast")
        return False

def run_web_app():
    """Run the Flask web application"""
    print("🌐 Starting web application...")
    print("📱 Web app will be available at: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    
    try:
        app.run(debug=False, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Web server stopped")

def run_web_with_browser():
    """Run web app and open browser automatically"""
    def start_server():
        app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)
    
    # Start server in a separate thread
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait a moment for server to start
    time.sleep(2)
    
    # Open browser
    print("🌐 Opening web browser...")
    webbrowser.open('http://localhost:5000')
    
    print("📱 Web app opened in browser!")
    print("🔄 Press Ctrl+C to stop")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Application stopped")

def show_system_status():
    """Show system status and information"""
    print("🌤️ Heat Index Forecast System Status\n")
    
    import os
    import json
    from datetime import datetime
    
    # Check if forecast file exists
    if os.path.exists("tomorrow_forecast.json"):
        try:
            with open("tomorrow_forecast.json", 'r') as f:
                forecast = json.load(f)
            
            print("✅ Forecast Data Available")
            print(f"   📅 Date: {forecast['date']}")
            print(f"   🤖 Model: {forecast['model_used']}")
            print(f"   🌡️  Mean: {forecast['apparent_temperature_mean']:.1f}°C")
            print(f"   🌡️  Max: {forecast['apparent_temperature_max']:.1f}°C")
            print(f"   ⏰ Generated: {forecast['generated_at']}")
        except Exception as e:
            print(f"❌ Error reading forecast: {e}")
    else:
        print("❌ No forecast data found")
    
    # Check cache file
    if os.path.exists("weather_cache.json"):
        try:
            with open("weather_cache.json", 'r') as f:
                cache = json.load(f)
            
            dates = list(cache.get("daily_data", {}).keys())
            if dates:
                print(f"\n✅ Weather Cache Available")
                print(f"   📊 Cached dates: {len(dates)}")
                print(f"   📅 Latest: {max(dates)}")
            else:
                print(f"\n❌ Weather cache empty")
        except Exception as e:
            print(f"\n❌ Error reading cache: {e}")
    else:
        print(f"\n❌ No weather cache found")

def main():
    parser = argparse.ArgumentParser(description="Heat Index Forecast System")
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Forecast command
    forecast_parser = subparsers.add_parser('forecast', help='Generate forecast')
    
    # Web command
    web_parser = subparsers.add_parser('web', help='Start web application')
    web_parser.add_argument('--browser', action='store_true', help='Open browser automatically')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show system status')
    
    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run demo workflow')
    
    args = parser.parse_args()
    
    if args.command == 'forecast':
        run_forecast_workflow()
    elif args.command == 'web':
        if args.browser:
            run_web_with_browser()
        else:
            run_web_app()
    elif args.command == 'status':
        show_system_status()
    elif args.command == 'demo':
        demo_workflow()
    else:
        # Default: show help and run forecast
        parser.print_help()
        print("\n" + "="*50)
        print("Running default forecast generation:")
        if run_forecast_workflow():
            print(f"\n🌐 To view in web browser, run:")
            print(f"   python heat_index_system.py web --browser")

if __name__ == "__main__":
    main()