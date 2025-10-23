#!/usr/bin/env python3
"""
Gradio Web App for Weather-Based Model Prediction
Uses cached weather data to predict the best model for tomorrow
"""

import gradio as gr
from gradio_model_integration import predict_best_model_for_tomorrow, show_feature_mapping
from data import main, load_cached_data, get_feature_vector
from datetime import datetime, timedelta
import json

def predict_for_date(date_input):
    """
    Predict best model for a specific date
    """
    try:
        if not date_input:
            # Use yesterday's data
            result, features, gradio_params = predict_best_model_for_tomorrow()
            date_used = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            # Use specified date
            date_str = date_input.strftime('%Y-%m-%d') if hasattr(date_input, 'strftime') else str(date_input)
            result, features, gradio_params = predict_best_model_for_tomorrow(date_str)
            date_used = date_str
        
        if result is None:
            return "❌ No cached data available for the selected date", "", ""
        
        # Format the response
        prediction_text = f"🎯 **Model Prediction**: {result}"
        
        # Show input parameters summary
        params_summary = f"""
📊 **Input Parameters Summary**:
- Date used: {date_used}
- Day of year: {gradio_params['day_of_year_today']}
- Temperature range: {gradio_params['param_8']:.1f}°C to {gradio_params['param_9']:.1f}°C
- Humidity range: {gradio_params['param_2']:.1f}% to {gradio_params['param_3']:.1f}%
- Rain range: {gradio_params['param_11']:.1f}mm to {gradio_params['param_12']:.1f}mm
- Wind speed range: {gradio_params['param_20']:.1f} to {gradio_params['param_21']:.1f} km/h
"""
        
        # Show all features used
        features_text = f"""
🌤️ **All Features Used** ({len(features)} total):
"""
        for key, value in features.items():
            if isinstance(value, float):
                features_text += f"- **{key}**: {value:.2f}\n"
            else:
                features_text += f"- **{key}**: {value}\n"
        
        return prediction_text, params_summary, features_text
        
    except Exception as e:
        return f"❌ Error: {str(e)}", "", ""

def get_available_dates():
    """
    Get list of available dates in cache
    """
    try:
        all_data = load_cached_data()
        if all_data:
            dates = sorted(all_data.keys())
            return f"📅 **Available cached dates**: {', '.join(dates)}"
        else:
            return "📅 No cached data available"
    except Exception as e:
        return f"❌ Error loading dates: {str(e)}"

def refresh_cache():
    """
    Refresh cache with latest data
    """
    try:
        features = main()
        if features:
            yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            return f"✅ Cache refreshed successfully! Data available for {yesterday}"
        else:
            return "❌ Failed to refresh cache"
    except Exception as e:
        return f"❌ Error refreshing cache: {str(e)}"

# Create Gradio interface
with gr.Blocks(title="Weather-Based Model Predictor") as app:
    gr.Markdown("""
    # 🌤️ Weather-Based Model Predictor
    
    This app uses cached weather data to predict the best model for tomorrow using a PPO-trained model.
    
    ## How it works:
    1. **Smart Caching**: Automatically fetches yesterday's weather data if not cached
    2. **Feature Engineering**: Converts 26 weather features into model inputs
    3. **PPO Model**: Uses Gradio client to call the trained model
    4. **Prediction**: Returns the best model recommendation
    """)
    
    with gr.Tab("🎯 Make Prediction"):
        with gr.Row():
            with gr.Column(scale=1):
                date_input = gr.Date(
                    label="Select Date (leave empty for yesterday's data)",
                    value=None
                )
                predict_btn = gr.Button("🔮 Predict Best Model", variant="primary", size="lg")
                
            with gr.Column(scale=2):
                prediction_output = gr.Markdown(label="Prediction Result")
        
        with gr.Row():
            with gr.Column():
                params_output = gr.Markdown(label="Parameters Summary")
            with gr.Column():
                features_output = gr.Markdown(label="Features Used")
    
    with gr.Tab("📊 Cache Management"):
        with gr.Row():
            refresh_btn = gr.Button("🔄 Refresh Cache", variant="secondary")
            show_dates_btn = gr.Button("📅 Show Available Dates", variant="secondary")
        
        cache_output = gr.Markdown(label="Cache Status")
        dates_output = gr.Markdown(label="Available Dates")
    
    with gr.Tab("📚 Documentation"):
        gr.Markdown("""
        ## 🔧 Technical Details
        
        ### Features Used (26 total):
        - **Temporal**: year, month, day, day_of_week, is_weekend
        - **Temperature**: mean, min, max (actual and apparent)
        - **Humidity**: mean, min, max
        - **Rain**: mean, min, max
        - **Wind**: speed and direction (mean, min, max)
        - **Cloud Cover**: mean, min, max
        
        ### Model Parameters:
        The PPO model expects 23 parameters mapped from our 26 features:
        - `day_of_year_today`: Calculated from date
        - `param_1` to `param_22`: Weather features in specific order
        
        ### Cache System:
        - Automatically checks if yesterday's data exists
        - Only fetches from API when needed
        - Stores in JSON format for fast access
        - Location: Manila, Philippines (14.6042°N, 120.9822°E)
        """)
    
    # Event handlers
    predict_btn.click(
        predict_for_date,
        inputs=[date_input],
        outputs=[prediction_output, params_output, features_output]
    )
    
    refresh_btn.click(
        refresh_cache,
        outputs=[cache_output]
    )
    
    show_dates_btn.click(
        get_available_dates,
        outputs=[dates_output]
    )

# Launch the app
if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        show_error=True
    )