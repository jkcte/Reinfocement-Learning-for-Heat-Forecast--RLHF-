#!/usr/bin/env python3
"""
Flask Web App for Heat Index Forecast
Shows tomorrow's predicted heat index with safety recommendations
"""

from flask import Flask, render_template, jsonify
import json
import os
from datetime import datetime
from gradio_model_integration import complete_forecast_workflow

app = Flask(__name__)

def load_forecast_data():
    """Load forecast data from JSON file"""
    try:
        if os.path.exists("tomorrow_forecast.json"):
            with open("tomorrow_forecast.json", 'r') as f:
                return json.load(f)
        else:
            # Generate new forecast if file doesn't exist
            print("No forecast file found. Generating new forecast...")
            return complete_forecast_workflow()
    except Exception as e:
        print(f"Error loading forecast: {str(e)}")
        return None

def get_heat_index_recommendations(level):
    """Get detailed recommendations based on heat index level"""
    recommendations = {
        "Safe": [
            "Normal outdoor activities are safe",
            "Stay hydrated during physical activities",
            "Enjoy outdoor activities as usual"
        ],
        "Caution": [
            "Take breaks during prolonged outdoor exposure",
            "Drink water regularly, even if not thirsty",
            "Watch for signs of fatigue",
            "Wear light-colored, loose-fitting clothing"
        ],
        "Extreme Caution": [
            "Limit outdoor activities during peak hours (10 AM - 4 PM)",
            "Take frequent breaks in shade or air-conditioned areas",
            "Drink water every 15-20 minutes during activity",
            "Wear sun protection and loose, light-colored clothing",
            "Watch for heat cramps and heat exhaustion symptoms"
        ],
        "Danger": [
            "Avoid outdoor activities during peak hours",
            "Stay in air-conditioned areas when possible",
            "Drink water continuously",
            "Never leave anyone in a parked vehicle",
            "Seek immediate medical attention for heat-related symptoms",
            "Check on elderly neighbors and relatives"
        ],
        "Extreme Danger": [
            "Stay indoors in air-conditioned areas",
            "Avoid all outdoor activities",
            "Drink water constantly",
            "Seek immediate medical attention for any heat-related symptoms",
            "Heat stroke is life-threatening - call emergency services if needed",
            "Check on vulnerable community members"
        ]
    }
    return recommendations.get(level, [])

@app.route('/')
def index():
    """Main page showing heat index forecast"""
    forecast_data = load_forecast_data()
    
    if not forecast_data:
        return render_template('error.html', 
                             error="Unable to load forecast data. Please try again later.")
    
    # Prepare data for template
    template_data = {
        'date': forecast_data['date'],
        'model_used': forecast_data['model_used'],
        'mean_temp': round(forecast_data['apparent_temperature_mean'], 1),
        'max_temp': round(forecast_data['apparent_temperature_max'], 1),
        'mean_category': forecast_data['heat_index_categories']['mean_temperature'],
        'max_category': forecast_data['heat_index_categories']['max_temperature'],
        'generated_at': forecast_data['generated_at'],
        'location': forecast_data['location']
    }
    
    # Add recommendations
    template_data['mean_recommendations'] = get_heat_index_recommendations(
        template_data['mean_category']['level']
    )
    template_data['max_recommendations'] = get_heat_index_recommendations(
        template_data['max_category']['level']
    )
    
    return render_template('index.html', **template_data)

@app.route('/api/forecast')
def api_forecast():
    """API endpoint for forecast data"""
    forecast_data = load_forecast_data()
    if forecast_data:
        return jsonify(forecast_data)
    else:
        return jsonify({"error": "Unable to load forecast data"}), 500

@app.route('/refresh')
def refresh_forecast():
    """Refresh forecast data"""
    try:
        new_forecast = complete_forecast_workflow()
        if new_forecast:
            return jsonify({"status": "success", "message": "Forecast updated successfully"})
        else:
            return jsonify({"status": "error", "message": "Failed to update forecast"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)