#!/usr/bin/env python3
"""
Startup script for the Food Recommender application.
This script sets up the database and starts the server.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import requests
        import pandas
        import numpy
        import sklearn
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def setup_database():
    """Set up the database with sample data"""
    try:
        print("🗄️  Setting up database...")
        
        # Import and create tables
        from database import create_tables
        create_tables()
        print("✅ Database tables created")
        
        # Check if sample data exists
        from database import get_db
        from models import Restaurant, User
        
        db = next(get_db())
        restaurant_count = db.query(Restaurant).count()
        user_count = db.query(User).count()
        
        if restaurant_count == 0:
            print("📊 Adding sample data...")
            from sample_data import create_sample_data
            create_sample_data()
            print("✅ Sample data added")
        else:
            print(f"✅ Database already has {restaurant_count} restaurants and {user_count} users")
            
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False
    
    return True

def start_server():
    """Start the FastAPI server"""
    try:
        print("🚀 Starting Food Recommender server...")
        print("📍 Server will be available at: http://localhost:8000")
        print("📚 API documentation at: http://localhost:8000/docs")
        print("🔄 Press Ctrl+C to stop the server")
        print("-" * 50)
        
        # Start the server
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main startup function"""
    print("🍽️  Smart Food Recommender")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("main.py").exists():
        print("❌ Please run this script from the food_recommender directory")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        sys.exit(1)
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()