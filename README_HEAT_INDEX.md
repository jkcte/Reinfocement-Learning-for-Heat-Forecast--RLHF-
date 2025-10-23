# 🌡️ Heat Index Forecast System

## Overview
Complete AI-powered heat index forecast system that predicts tomorrow's heat levels and provides safety recommendations. Uses reinforcement learning to select the best weather model and displays results through an intuitive web interface.

## 🎯 Features

### ✅ Smart Model Selection
- Uses PPO-trained AI to select the best weather model
- Analyzes 26 weather features from yesterday's data
- Automatically chooses from multiple weather models (e.g., dmi_seamless, gfs, etc.)

### ✅ Heat Index Categories
- **Safe** (< 27°C): Normal outdoor activity
- **Caution** (27-32°C): Fatigue possible with prolonged exposure
- **Extreme Caution** (32-41°C): Heat cramps and exhaustion possible
- **Danger** (41-51°C): Heat stroke probable
- **Extreme Danger** (> 51°C): Heat stroke imminent

### ✅ Web Interface
- Beautiful, responsive design
- Real-time heat index display
- Detailed safety recommendations
- Mobile-friendly interface

### ✅ Multiple Access Methods
- Command Line Interface (CLI)
- Web Application
- Python API
- JSON data export

## 🚀 Quick Start

### 1. Generate Tomorrow's Forecast
```bash
python heat_index_system.py forecast
```

### 2. Launch Web App
```bash
python heat_index_system.py web --browser
```

### 3. Check System Status
```bash
python heat_index_system.py status
```

## 📊 System Workflow

```mermaid
graph TD
    A[Load Yesterday's Weather Data] --> B[26 Features Extracted]
    B --> C[PPO Model Predicts Best Weather Model]
    C --> D[Fetch Tomorrow's Forecast]
    D --> E[Calculate Heat Index Categories]
    E --> F[Generate Safety Recommendations]
    F --> G[Save to JSON & Display in Web App]
```

## 🔧 Technical Components

### 1. Data Pipeline (`data.py`)
- Smart caching system
- 26 engineered features
- Automatic API calls only when needed

### 2. Model Integration (`gradio_model_integration.py`)
- PPO model client integration
- Feature mapping (26 → 23 parameters)
- Forecast fetching and processing

### 3. Web Application (`flask_app.py`)
- Flask-based web server
- JSON API endpoints
- Real-time forecast display

### 4. Command Line Interface (`heat_index_system.py`)
- Multiple commands for different use cases
- Status monitoring
- Browser automation

## 📁 File Structure

```
├── data.py                      # Weather data caching system
├── gradio_model_integration.py  # AI model integration
├── flask_app.py                # Web application
├── heat_index_system.py        # Main CLI interface
├── templates/
│   ├── index.html              # Main web page
│   └── error.html              # Error page
├── weather_cache.json          # Cached historical data
└── tomorrow_forecast.json      # Generated forecast
```

## 🌐 Web Interface Features

### Dashboard
- **Mean Heat Index**: Average expected temperature
- **Maximum Heat Index**: Peak temperature expected
- **Color-coded Warning Levels**: Visual safety indicators
- **Real-time Updates**: Refresh forecast functionality

### Safety Recommendations
- Detailed advice for each heat index level
- Activity recommendations
- Health precautions
- Emergency guidelines

### Technical Details
- Weather model information
- Location coordinates
- Generation timestamp
- Data accuracy metrics

## 📱 API Endpoints

### GET `/`
Main dashboard displaying forecast

### GET `/api/forecast`
JSON API returning complete forecast data
```json
{
  "date": "2025-10-24",
  "model_used": "dmi_seamless",
  "apparent_temperature_mean": 32.47,
  "apparent_temperature_max": 37.35,
  "heat_index_categories": {
    "mean_temperature": {
      "level": "Extreme Caution",
      "color": "orange",
      "effects": "Heat cramps and exhaustion possible"
    }
  }
}
```

### GET `/refresh`
Regenerate forecast with latest data

## 🎮 Command Line Usage

### Basic Commands
```bash
# Generate forecast
python heat_index_system.py forecast

# Start web server
python heat_index_system.py web

# Open in browser automatically
python heat_index_system.py web --browser

# Check system status
python heat_index_system.py status

# Run full demo
python heat_index_system.py demo
```

### Advanced Usage
```bash
# Direct model integration
python gradio_model_integration.py

# Test caching system
python cli_predict.py predict

# Run Gradio web app
python gradio_app.py
```

## 🔄 Automated Workflow

The system automatically:
1. **Checks cache** for yesterday's weather data
2. **Fetches missing data** only when needed
3. **Predicts best model** using AI
4. **Generates forecast** for tomorrow
5. **Categorizes heat risk** levels
6. **Provides recommendations** for safety
7. **Updates web interface** with latest data

## 🌍 Location Configuration

Currently configured for **Manila, Philippines**:
- Latitude: 14.6042°N
- Longitude: 120.9822°E

To change location, update coordinates in:
- `data.py` (line 11: LOCATION variable)
- `gradio_model_integration.py` (fetch_tomorrow_forecast function)

## 🔧 Dependencies

```bash
pip install pandas numpy openmeteo-requests requests-cache retry-requests gradio gradio-client flask
```

## 📊 Heat Index Scale Reference

| Range | Level | Color | Description |
|-------|-------|-------|-------------|
| < 27°C | Safe | 🟢 Green | Normal activity safe |
| 27-32°C | Caution | 🟡 Yellow | Fatigue possible |
| 32-41°C | Extreme Caution | 🟠 Orange | Heat exhaustion possible |
| 41-51°C | Danger | 🔴 Red | Heat stroke probable |
| > 51°C | Extreme Danger | 🟣 Purple | Heat stroke imminent |

## 🚨 Safety Guidelines

### For All Users
- Monitor heat index levels daily
- Stay hydrated throughout the day
- Plan outdoor activities during cooler hours
- Watch for heat-related symptoms

### Emergency Situations
- **Heat Exhaustion**: Move to cool area, drink water, seek medical help
- **Heat Stroke**: Call emergency services immediately
- **High-Risk Groups**: Extra caution for elderly, children, and those with medical conditions

## 🔮 Future Enhancements

- [ ] Multiple location support
- [ ] Historical trend analysis
- [ ] Push notifications for extreme conditions
- [ ] Integration with wearable devices
- [ ] Personalized recommendations based on user profile
- [ ] Multi-day forecasts
- [ ] Weather alerts and warnings

## 📞 Support & Troubleshooting

### Common Issues
1. **No forecast data**: Run `python heat_index_system.py forecast`
2. **Web app not loading**: Check if port 5000 is available
3. **API errors**: Verify internet connection and API limits

### System Status Check
```bash
python heat_index_system.py status
```

This comprehensive system provides accurate, AI-powered heat index forecasts with actionable safety recommendations, making it easier to plan activities and stay safe in hot weather conditions.