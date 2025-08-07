#!/usr/bin/env python3
"""
Test script for the Food Recommender application.
This script tests the main functionality and API endpoints.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_EMAIL = "test.user@example.com"

def test_api_endpoints():
    """Test the main API endpoints"""
    
    print("🧪 Testing Food Recommender API...")
    print("=" * 50)
    
    # Test 1: Create a test user
    print("\n1. Creating test user...")
    user_data = {
        "name": "Test User",
        "email": TEST_USER_EMAIL,
        "latitude": 12.9716,
        "longitude": 77.5946,
        "budget_min": 100.0,
        "budget_max": 500.0
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 200:
            user = response.json()
            user_id = user["id"]
            print(f"✅ User created successfully! ID: {user_id}")
        else:
            print(f"❌ Failed to create user: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the server. Make sure the app is running on localhost:8000")
        return
    
    # Test 2: Get user details
    print("\n2. Getting user details...")
    try:
        response = requests.get(f"{BASE_URL}/users/{user_id}")
        if response.status_code == 200:
            user_details = response.json()
            print(f"✅ User details retrieved: {user_details['name']} ({user_details['email']})")
        else:
            print(f"❌ Failed to get user details: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting user details: {e}")
    
    # Test 3: Get restaurants
    print("\n3. Getting restaurants...")
    try:
        response = requests.get(f"{BASE_URL}/restaurants/")
        if response.status_code == 200:
            restaurants = response.json()
            print(f"✅ Found {len(restaurants)} restaurants")
            if restaurants:
                print(f"   Sample: {restaurants[0]['name']} ({restaurants[0]['cuisine_type']})")
        else:
            print(f"❌ Failed to get restaurants: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting restaurants: {e}")
    
    # Test 4: Get nearby restaurants
    print("\n4. Getting nearby restaurants...")
    try:
        params = {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "radius": 5.0
        }
        response = requests.get(f"{BASE_URL}/restaurants/nearby/", params=params)
        if response.status_code == 200:
            nearby_restaurants = response.json()
            print(f"✅ Found {len(nearby_restaurants)} nearby restaurants")
        else:
            print(f"❌ Failed to get nearby restaurants: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting nearby restaurants: {e}")
    
    # Test 5: Get recommendations
    print("\n5. Getting recommendations...")
    try:
        recommendation_data = {
            "user_id": user_id,
            "meal_type": "lunch",
            "cuisine_preference": None,
            "mood": None
        }
        response = requests.post(f"{BASE_URL}/recommendations/", json=recommendation_data)
        if response.status_code == 200:
            recommendations = response.json()
            print(f"✅ Got {len(recommendations['restaurants'])} recommendations")
            print(f"   Confidence score: {recommendations['confidence_score']:.2%}")
            print(f"   Alternative suggestions: {len(recommendations['alternative_suggestions'])}")
            
            if recommendations['restaurants']:
                top_restaurant = recommendations['restaurants'][0]
                print(f"   Top recommendation: {top_restaurant['name']} ({top_restaurant['cuisine_type']})")
        else:
            print(f"❌ Failed to get recommendations: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error getting recommendations: {e}")
    
    # Test 6: Add eating history
    print("\n6. Adding eating history...")
    try:
        # Get a restaurant first
        response = requests.get(f"{BASE_URL}/restaurants/")
        if response.status_code == 200:
            restaurants = response.json()
            if restaurants:
                restaurant_id = restaurants[0]["id"]
                
                history_data = {
                    "restaurant_id": restaurant_id,
                    "dish_name": "Test Dish",
                    "cuisine_type": "Test Cuisine",
                    "price": 250.0,
                    "rating": 4.0,
                    "meal_type": "lunch",
                    "weather": "sunny",
                    "mood": "happy",
                    "was_satisfied": True
                }
                
                response = requests.post(f"{BASE_URL}/eating-history/", json=history_data)
                if response.status_code == 200:
                    print("✅ Eating history added successfully")
                else:
                    print(f"❌ Failed to add eating history: {response.status_code}")
        else:
            print("❌ No restaurants available for history test")
    except Exception as e:
        print(f"❌ Error adding eating history: {e}")
    
    # Test 7: Get user analytics
    print("\n7. Getting user analytics...")
    try:
        response = requests.get(f"{BASE_URL}/analytics/user/{user_id}")
        if response.status_code == 200:
            analytics = response.json()
            print("✅ User analytics retrieved:")
            print(f"   Preferred cuisines: {analytics['eating_patterns']['preferred_cuisines']}")
            print(f"   Average rating: {analytics['eating_patterns']['average_rating']:.1f}")
            print(f"   Budget preference: {analytics['eating_patterns']['budget_preference']}")
            print(f"   Recent history entries: {len(analytics['recent_history'])}")
        else:
            print(f"❌ Failed to get analytics: {response.status_code}")
    except Exception as e:
        print(f"❌ Error getting analytics: {e}")
    
    # Test 8: Submit feedback
    print("\n8. Submitting feedback...")
    try:
        # Get recommendations first
        recommendation_data = {
            "user_id": user_id,
            "meal_type": "dinner"
        }
        response = requests.post(f"{BASE_URL}/recommendations/", json=recommendation_data)
        if response.status_code == 200:
            recommendations = response.json()
            if recommendations['restaurants']:
                restaurant_id = recommendations['restaurants'][0]['id']
                
                feedback_params = {
                    "user_id": user_id,
                    "restaurant_id": restaurant_id,
                    "rating": 4.5,
                    "feedback": "accepted"
                }
                
                response = requests.post(f"{BASE_URL}/recommendations/feedback/", params=feedback_params)
                if response.status_code == 200:
                    print("✅ Feedback submitted successfully")
                else:
                    print(f"❌ Failed to submit feedback: {response.status_code}")
            else:
                print("❌ No recommendations available for feedback test")
        else:
            print("❌ Could not get recommendations for feedback test")
    except Exception as e:
        print(f"❌ Error submitting feedback: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API testing completed!")
    print(f"📊 Test user ID: {user_id}")
    print("💡 You can now use this user ID to test the web interface")

def test_web_interface():
    """Test the web interface"""
    print("\n🌐 Testing web interface...")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Web interface is accessible")
            print(f"   URL: {BASE_URL}")
            print("   Open this URL in your browser to use the app")
        else:
            print(f"❌ Web interface not accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing web interface: {e}")

if __name__ == "__main__":
    print("🚀 Food Recommender Test Suite")
    print("Make sure the application is running on localhost:8000")
    print("Run: python main.py")
    print()
    
    # Wait a moment for user to start the app
    input("Press Enter when the app is running...")
    
    test_api_endpoints()
    test_web_interface()
    
    print("\n📋 Test Summary:")
    print("- API endpoints tested")
    print("- Web interface verified")
    print("- Sample data should be available")
    print("\n🎯 Next steps:")
    print("1. Open http://localhost:8000 in your browser")
    print("2. Create a new user profile or use the test user")
    print("3. Try getting recommendations")
    print("4. Rate restaurants and see how the system learns")