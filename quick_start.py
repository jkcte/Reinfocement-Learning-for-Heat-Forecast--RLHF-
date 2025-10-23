#!/usr/bin/env python3
"""
Quick Start Script for Heat Index Forecast System
One-command setup and launch
"""

import subprocess
import sys
import os
import time
import webbrowser

def run_command(command, description):
    """Run a command with description"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed")
            return True
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} error: {str(e)}")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'pandas', 'numpy', 'openmeteo_requests', 
        'requests_cache', 'retry_requests', 
        'gradio', 'gradio_client', 'flask'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies"""
    missing = check_dependencies()
    
    if missing:
        print(f"📦 Installing missing packages: {', '.join(missing)}")
        
        # Map package names to pip install names
        pip_names = {
            'openmeteo_requests': 'openmeteo-requests',
            'requests_cache': 'requests-cache', 
            'retry_requests': 'retry-requests',
            'gradio_client': 'gradio-client'
        }
        
        install_list = []
        for pkg in missing:
            install_list.append(pip_names.get(pkg, pkg))
        
        command = f"{sys.executable} -m pip install {' '.join(install_list)}"
        return run_command(command, "Installing dependencies")
    else:
        print("✅ All dependencies are already installed")
        return True

def generate_first_forecast():
    """Generate the first forecast"""
    print("🌤️ Generating your first heat index forecast...")
    
    # Import and run the forecast workflow
    try:
        from gradio_model_integration import complete_forecast_workflow
        result = complete_forecast_workflow()
        
        if result:
            print("✅ Forecast generated successfully!")
            print(f"📅 Tomorrow ({result['date']}): {result['apparent_temperature_mean']:.1f}°C")
            print(f"⚠️  Risk Level: {result['heat_index_categories']['mean_temperature']['level']}")
            return True
        else:
            print("❌ Failed to generate forecast")
            return False
            
    except Exception as e:
        print(f"❌ Forecast generation error: {str(e)}")
        return False

def launch_web_app():
    """Launch the web application"""
    print("🌐 Starting web application...")
    
    try:
        import threading
        from flask_app import app
        
        def start_server():
            app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)
        
        # Start server in background
        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        
        # Wait for server to start
        time.sleep(3)
        
        # Open browser
        print("🌐 Opening web browser...")
        webbrowser.open('http://localhost:5000')
        
        print("✅ Web application launched!")
        print("📱 Access at: http://localhost:5000")
        print("🔄 Press Ctrl+C to stop")
        
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Application stopped")
            
        return True
        
    except Exception as e:
        print(f"❌ Web app launch error: {str(e)}")
        return False

def quick_start():
    """Complete quick start process"""
    print("🌡️ Heat Index Forecast System - Quick Start\n")
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Dependency installation failed. Please install manually:")
        print("pip install pandas numpy openmeteo-requests requests-cache retry-requests gradio gradio-client flask")
        return False
    
    print()
    
    # Step 2: Generate forecast
    if not generate_first_forecast():
        print("❌ Forecast generation failed. Check internet connection and try again.")
        return False
    
    print()
    
    # Step 3: Launch web app
    print("🚀 Launching web application...")
    launch_web_app()

if __name__ == "__main__":
    quick_start()