"""
Streamlit App Runner
Quick script to test and run the Streamlit application
"""

import subprocess
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from assistant_tools.api_client import APIClient

def check_api_connection():
    """Check if FastAPI server is running"""
    try:
        with APIClient() as client:
            health = client.health_check()
            return health.get("success", False)
    except Exception:
        return False

def main():
    """Run the Streamlit app with checks"""
    print("🚀 Starting Data Insights Agent - Streamlit UI")
    print("=" * 50)
    
    # Check API connection
    print("🔍 Checking FastAPI server connection...")
    if check_api_connection():
        print("✅ FastAPI server is running")
    else:
        print("⚠️  FastAPI server not detected")
        print("   Please start it with: python -m app.main")
        print("   The UI will still launch but some features may not work")
    
    print("\n🎯 Starting Streamlit UI...")
    print("   Access the app at: http://localhost:8501")
    print("   Press Ctrl+C to stop")
    
    # Start Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Streamlit app stopped")

if __name__ == "__main__":
    main()