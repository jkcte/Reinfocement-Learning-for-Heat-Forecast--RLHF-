# 🌡️ AI-Powered Heat Index Forecast System

## 📋 Overview

A complete intelligent weather forecasting system that combines **reinforcement learning**, **smart caching**, and **web visualization** to predict tomorrow's heat index and provide safety recommendations. The system uses a PPO-trained AI agent to select the best weather model and delivers accurate heat index forecasts through an intuitive web interface.

## 🎯 Key Features

### ✅ **Intelligent Model Selection**
- **PPO Agent**: AI selects the best weather model from multiple sources
- **26 Features**: Uses comprehensive weather data analysis
- **Smart Learning**: Continuously improves model selection accuracy

### ✅ **Smart Caching System**
- **Efficient Data Management**: Only fetches data when needed (day ≠ day-1)
- **Instant Startup**: Loads cached data for immediate predictions
- **JSON Storage**: Human-readable cache format

### ✅ **Heat Index Safety System**
- **5 Risk Levels**: From Safe to Extreme Danger
- **Color-Coded Warnings**: Visual safety indicators
- **Detailed Recommendations**: Specific advice for each risk level

### ✅ **Multiple Access Methods**
- **Web Application**: Beautiful, responsive dashboard
- **Command Line**: Quick predictions and system management
- **Python API**: Programmatic access for integration
- **JSON Export**: Data export for external use

## 🚀 Quick Start Guide

### 1. Installation

```bash
# Install required packages
pip install pandas numpy openmeteo-requests requests-cache retry-requests gradio gradio-client flask

# Clone or download the project files
cd Reinfocement-Learning-for-Heat-Forecast--RLHF-
```

### 2. Generate Your First Forecast

```bash
# Run complete forecast workflow
python heat_index_system.py forecast
```

**Expected Output:**
```
🌤️ Starting Complete Forecast Workflow

📊 Step 1: Predicting best model...
✅ Selected model: dmi_seamless

🔮 Step 2: Fetching tomorrow's forecast...
✅ Complete workflow successful!
📊 Model: dmi_seamless
🌡️  Mean temp: 32.5°C (Extreme Caution)
🌡️  Max temp: 37.4°C (Extreme Caution)
📁 Saved to: tomorrow_forecast.json
```

### 3. Launch Web Interface

```bash
# Start web app with automatic browser opening
python heat_index_system.py web --browser
```

**Web app will open at:** `http://localhost:5000`

## 🌐 Web Interface Features

### Dashboard Display
- **Real-time Heat Index**: Mean and maximum temperature forecasts
- **Color-coded Risk Levels**: Visual safety warnings
- **Manila Location**: Configured for Philippines coordinates
- **Responsive Design**: Works on desktop and mobile

### Safety Recommendations
- **Activity Guidelines**: What to do at each heat level
- **Health Precautions**: Specific safety measures
- **Emergency Information**: When to seek help

### Technical Details
- **Weather Model Used**: AI-selected optimal model
- **Generation Time**: When forecast was created
- **Location Info**: Coordinates and elevation
- **Refresh Function**: Update forecast with latest data

## 📊 Heat Index Risk Levels

| Temperature | Level | Color | Description | Action Required |
|-------------|-------|-------|-------------|-----------------|
| **< 27°C** | 🟢 Safe | Green | Normal conditions | Regular activities safe |
| **27-32°C** | 🟡 Caution | Yellow | Fatigue possible | Stay hydrated, take breaks |
| **32-41°C** | 🟠 Extreme Caution | Orange | Heat exhaustion risk | Limit outdoor activities |
| **41-51°C** | 🔴 Danger | Red | Heat stroke probable | Avoid outdoor exposure |
| **> 51°C** | 🟣 Extreme Danger | Purple | Heat stroke imminent | Emergency precautions |

## 🔧 System Architecture

### Data Flow
```
Yesterday's Weather Data → AI Model Selection → Tomorrow's Forecast → Heat Index Analysis → Web Display
```

### Core Components

1. **`data.py`** - Smart weather data caching system
2. **`gradio_model_integration.py`** - AI model integration and forecast generation
3. **`flask_app.py`** - Web application server
4. **`heat_index_system.py`** - Main command-line interface

## 💻 Command Line Usage

### Basic Commands

```bash
# Generate forecast
python heat_index_system.py forecast

# Start web server
python heat_index_system.py web

# Open web app in browser automatically
python heat_index_system.py web --browser

# Check system status
python heat_index_system.py status

# Run demonstration
python heat_index_system.py demo
```

### Advanced Commands

```bash
# Quick prediction using CLI
python cli_predict.py predict

# Test specific date prediction
python cli_predict.py predict --date 2025-10-22

# Show feature mapping
python cli_predict.py mapping

# View cached data
python cli_predict.py cache

# Run batch predictions
python cli_predict.py batch
```

### Direct API Usage

```python
from gradio_model_integration import complete_forecast_workflow

# Generate complete forecast
forecast = complete_forecast_workflow()

if forecast:
    print(f"Tomorrow: {forecast['apparent_temperature_mean']:.1f}°C")
    print(f"Risk: {forecast['heat_index_categories']['mean_temperature']['level']}")
```

## 📁 File Structure

```
├── 📄 Core System Files
│   ├── data.py                      # Weather data caching system
│   ├── gradio_model_integration.py  # AI model integration
│   ├── flask_app.py                # Web application
│   └── heat_index_system.py        # Main CLI interface
│
├── 🎨 Web Interface
│   └── templates/
│       ├── index.html              # Main dashboard
│       └── error.html              # Error page
│
├── 🔧 Utilities
│   ├── cli_predict.py              # Command line tools
│   ├── test_cache.py               # System testing
│   └── ml_example.py               # ML integration demo
│
├── 💾 Data Files
│   ├── weather_cache.json          # Cached weather data
│   └── tomorrow_forecast.json      # Generated forecasts
│
└── 📚 Documentation
    ├── README.md                   # This file
    ├── README_GRADIO.md            # Gradio integration guide
    └── README_HEAT_INDEX.md        # Detailed system documentation
```

## 🔄 How It Works

### Step 1: Data Collection
- System checks if yesterday's weather data exists in cache
- If missing, automatically fetches from Open-Meteo API
- Processes 26 weather features (temperature, humidity, wind, etc.)

### Step 2: AI Model Selection
- PPO-trained agent analyzes yesterday's weather patterns
- Selects optimal weather model from available options (dmi_seamless, gfs, etc.)
- Uses reinforcement learning for continuous improvement

### Step 3: Forecast Generation
- Fetches tomorrow's forecast using selected model
- Calculates apparent temperature (heat index)
- Determines risk categories and safety recommendations

### Step 4: Display & Storage
- Saves forecast data to JSON file
- Updates web interface with latest predictions
- Provides multiple access methods for users

## 🌍 Location Configuration

**Current Setup:** Manila, Philippines
- **Latitude:** 14.6042°N
- **Longitude:** 120.9822°E

### To Change Location:
1. Edit `data.py` (line 11): Update `LOCATION` variable
2. Edit `gradio_model_integration.py`: Update coordinates in `fetch_tomorrow_forecast()`

## 📱 API Endpoints

### Web API Routes

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard |
| `/api/forecast` | GET | JSON forecast data |
| `/refresh` | GET | Regenerate forecast |

### Example API Response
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
  },
  "location": {
    "latitude": 14.6042,
    "longitude": 120.9822,
    "elevation": 9.0
  }
}
```

## 🚨 Safety Guidelines

### For All Heat Levels
- **Stay Hydrated**: Drink water regularly
- **Monitor Symptoms**: Watch for heat-related illness
- **Plan Activities**: Schedule during cooler hours
- **Check Updates**: Monitor daily forecasts

### Emergency Situations
- **Heat Exhaustion**: Move to cool area, drink fluids, rest
- **Heat Stroke**: Call emergency services immediately
- **High-Risk Groups**: Extra caution for elderly, children, pregnant women

## 🔮 Sample Usage Scenarios

### Daily Planning
```bash
# Morning routine: Check today's heat forecast
python heat_index_system.py forecast

# View detailed recommendations
python heat_index_system.py web --browser
```

### Event Planning
```bash
# Check multiple days
python cli_predict.py batch

# View cached historical data
python cli_predict.py cache
```

### System Integration
```python
# Integrate with other applications
from gradio_model_integration import complete_forecast_workflow

forecast = complete_forecast_workflow()
if forecast['heat_index_categories']['max_temperature']['level'] == 'Danger':
    send_alert_notification()
```

## 🛠️ Troubleshooting

### Common Issues

1. **"No cached data"**
   ```bash
   python heat_index_system.py forecast
   ```

2. **Web app not loading**
   - Check if port 5000 is available
   - Try different port: `flask_app.py` (edit port number)

3. **API connection errors**
   - Verify internet connection
   - Check Open-Meteo API status

4. **Gradio model errors**
   - Ensure model "haharvs/next_day_model_selector_PPO" is accessible
   - Check gradio-client version

### System Health Check
```bash
python heat_index_system.py status
```

**Expected Output:**
```
✅ Forecast Data Available
   📅 Date: 2025-10-24
   🤖 Model: dmi_seamless
   🌡️  Mean: 32.5°C
   ⏰ Generated: 2025-10-23T19:10:02

✅ Weather Cache Available
   📊 Cached dates: 1
   📅 Latest: 2025-10-22
```

## 🎯 Getting Started Checklist

- [ ] Install Python packages
- [ ] Run first forecast: `python heat_index_system.py forecast`
- [ ] Launch web interface: `python heat_index_system.py web --browser`
- [ ] Check system status: `python heat_index_system.py status`
- [ ] Bookmark web interface: `http://localhost:5000`
- [ ] Set up daily forecast routine

## 🔧 Advanced Configuration

### Customize Heat Index Thresholds
Edit `get_heat_index_category()` in `gradio_model_integration.py`

### Add New Weather Parameters
Modify `fetch_tomorrow_forecast()` to include additional variables

### Change Caching Behavior
Update cache settings in `data.py`

### Customize Web Interface
Edit templates in `templates/` directory

## 📞 Support

### System Requirements
- Python 3.7+
- Internet connection for weather data
- 100MB disk space for cache

### Performance
- Initial forecast: ~10-15 seconds
- Cached forecasts: <1 second
- Web interface: Real-time updates

## 🎉 You're Ready!

Your AI-powered heat index forecast system is now ready to use. Start with:

```bash
python heat_index_system.py web --browser
```

Stay safe and informed with intelligent weather forecasting! 🌤️