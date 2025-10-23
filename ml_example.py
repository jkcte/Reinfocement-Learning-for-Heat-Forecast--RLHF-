#!/usr/bin/env python3
"""
Example: How to use the cached weather data for ML training
"""

import pandas as pd
from data import main, load_cached_data, get_feature_vector
from datetime import datetime, timedelta
import numpy as np

def prepare_ml_dataset():
    """Prepare dataset for machine learning from cached data"""
    print("=== Preparing ML Dataset from Cached Weather Data ===\n")
    
    # Ensure yesterday's data is available
    features = main()
    
    if not features:
        print("No data available for ML training")
        return None
    
    # Load all cached data
    all_data = load_cached_data()
    
    if not all_data:
        print("No cached data available")
        return None
    
    # Convert to DataFrame for ML
    feature_vectors = []
    dates = []
    
    for date_str, data in all_data.items():
        feature_vector = get_feature_vector(date_str)
        if feature_vector:
            feature_vectors.append(feature_vector)
            dates.append(date_str)
    
    if not feature_vectors:
        print("No valid feature vectors found")
        return None
    
    # Create DataFrame
    df = pd.DataFrame(feature_vectors, index=dates)
    
    print(f"Dataset shape: {df.shape}")
    print(f"Date range: {min(dates)} to {max(dates)}")
    print(f"\nFeature columns:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i:2d}. {col}")
    
    print(f"\nDataset preview:")
    print(df.head())
    
    print(f"\nDataset statistics:")
    print(df.describe())
    
    return df

def create_target_variable(df):
    """Example: Create a target variable for temperature prediction"""
    if df is None or df.empty:
        return None
    
    # Example: Predict next day's max temperature (shifted by 1 day)
    df_copy = df.copy()
    
    # Sort by date index
    df_copy.sort_index(inplace=True)
    
    # Create target: next day's max temperature
    if 'temperature_2m_max' in df_copy.columns:
        df_copy['target_next_temp_max'] = df_copy['temperature_2m_max'].shift(-1)
        
        # Remove last row (no target available)
        df_copy = df_copy[:-1]
        
        print(f"\n=== Target Variable Created ===")
        print(f"Target: Next day's maximum temperature")
        print(f"Training samples: {len(df_copy)}")
        print(f"Features: {len(df_copy.columns) - 1}")  # Exclude target
        
        return df_copy
    
    return df_copy

def export_for_ml(df, filename="weather_ml_dataset.csv"):
    """Export processed dataset for ML frameworks"""
    if df is not None:
        df.to_csv(filename)
        print(f"\nDataset exported to: {filename}")
        return filename
    return None

def demo_ml_workflow():
    """Complete ML workflow demonstration"""
    print("🌤️  Weather Data ML Workflow Demo\n")
    
    # Step 1: Prepare dataset
    df = prepare_ml_dataset()
    
    if df is None:
        return
    
    # Step 2: Create target variable
    df_with_target = create_target_variable(df)
    
    # Step 3: Export for ML
    if df_with_target is not None:
        export_for_ml(df_with_target)
        
        # Step 4: Show ML-ready data structure
        print(f"\n=== ML-Ready Dataset ===")
        feature_cols = [col for col in df_with_target.columns if col != 'target_next_temp_max']
        target_col = 'target_next_temp_max'
        
        print(f"Features (X): {len(feature_cols)} columns")
        print(f"Target (y): {target_col}")
        print(f"Sample count: {len(df_with_target)}")
        
        # Example: Split features and target
        X = df_with_target[feature_cols]
        y = df_with_target[target_col] if target_col in df_with_target.columns else None
        
        if y is not None:
            print(f"\nX shape: {X.shape}")
            print(f"y shape: {y.shape}")
            print(f"y range: {y.min():.2f} to {y.max():.2f}")

if __name__ == "__main__":
    demo_ml_workflow()