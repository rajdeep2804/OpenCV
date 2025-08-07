#!/usr/bin/env python3
"""
Sample data population script for the Food Recommender app.
Run this script to add sample restaurants and users for testing.
"""

from database import get_db, create_tables
from models import User, Restaurant, EatingHistory
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample data for testing the application"""
    
    # Create database tables
    create_tables()
    
    # Get database session
    db = next(get_db())
    
    print("🌱 Creating sample data...")
    
    # Sample restaurants data
    sample_restaurants = [
        {
            "name": "Pizza Palace",
            "cuisine_type": "Italian",
            "address": "MG Road, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "rating": 4.2,
            "price_range": "$$",
            "delivery_time": 30,
            "source": "swiggy"
        },
        {
            "name": "Spice Garden",
            "cuisine_type": "Indian",
            "address": "Indiranagar, Bangalore",
            "latitude": 12.9789,
            "longitude": 77.5917,
            "rating": 4.5,
            "price_range": "$$",
            "delivery_time": 25,
            "source": "zomato"
        },
        {
            "name": "Sushi Bar",
            "cuisine_type": "Japanese",
            "address": "Koramangala, Bangalore",
            "latitude": 12.9352,
            "longitude": 77.6245,
            "rating": 4.0,
            "price_range": "$$$",
            "delivery_time": 35,
            "source": "swiggy"
        },
        {
            "name": "Burger House",
            "cuisine_type": "American",
            "address": "HSR Layout, Bangalore",
            "latitude": 12.9141,
            "longitude": 77.6413,
            "rating": 3.8,
            "price_range": "$",
            "delivery_time": 20,
            "source": "zomato"
        },
        {
            "name": "Dragon Wok",
            "cuisine_type": "Chinese",
            "address": "Whitefield, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.7500,
            "rating": 4.3,
            "price_range": "$$",
            "delivery_time": 28,
            "source": "swiggy"
        },
        {
            "name": "Taco Fiesta",
            "cuisine_type": "Mexican",
            "address": "JP Nagar, Bangalore",
            "latitude": 12.9349,
            "longitude": 77.6057,
            "rating": 4.1,
            "price_range": "$$",
            "delivery_time": 32,
            "source": "zomato"
        },
        {
            "name": "Thai Delight",
            "cuisine_type": "Thai",
            "address": "Bannerghatta Road, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "rating": 4.4,
            "price_range": "$$",
            "delivery_time": 30,
            "source": "swiggy"
        },
        {
            "name": "Fine Dining",
            "cuisine_type": "International",
            "address": "Lavelle Road, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "rating": 4.7,
            "price_range": "$$$$",
            "delivery_time": 45,
            "source": "zomato"
        },
        {
            "name": "Street Food Corner",
            "cuisine_type": "Street Food",
            "address": "Commercial Street, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "rating": 3.9,
            "price_range": "$",
            "delivery_time": 15,
            "source": "swiggy"
        },
        {
            "name": "Healthy Bites",
            "cuisine_type": "Healthy",
            "address": "Bellandur, Bangalore",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "rating": 4.0,
            "price_range": "$$",
            "delivery_time": 25,
            "source": "zomato"
        }
    ]
    
    # Add restaurants to database
    restaurants = []
    for rest_data in sample_restaurants:
        restaurant = Restaurant(**rest_data)
        db.add(restaurant)
        restaurants.append(restaurant)
    
    db.commit()
    print(f"✅ Added {len(restaurants)} restaurants")
    
    # Create sample user
    user = User(
        name="John Doe",
        email="john.doe@example.com",
        latitude=12.9716,
        longitude=77.5946,
        budget_min=100.0,
        budget_max=800.0,
        dietary_restrictions="",
        cuisine_preferences=""
    )
    db.add(user)
    db.commit()
    print(f"✅ Created sample user: {user.name}")
    
    # Create sample eating history
    sample_dishes = [
        ("Margherita Pizza", "Italian", 350.0),
        ("Butter Chicken", "Indian", 280.0),
        ("California Roll", "Japanese", 450.0),
        ("Chicken Burger", "American", 200.0),
        ("Kung Pao Chicken", "Chinese", 320.0),
        ("Tacos", "Mexican", 180.0),
        ("Pad Thai", "Thai", 300.0),
        ("Pasta Carbonara", "Italian", 380.0),
        ("Biryani", "Indian", 250.0),
        ("Sushi Platter", "Japanese", 600.0)
    ]
    
    # Generate eating history for the past 30 days
    eating_history = []
    for i in range(30):
        # Random date within last 30 days
        date = datetime.now() - timedelta(days=random.randint(0, 30))
        
        # Random meal type
        meal_types = ["breakfast", "lunch", "dinner", "snack"]
        meal_type = random.choice(meal_types)
        
        # Random restaurant and dish
        restaurant = random.choice(restaurants)
        dish_name, cuisine_type, price = random.choice(sample_dishes)
        
        # Random rating (biased towards positive)
        rating = random.choices([3, 4, 5], weights=[0.2, 0.5, 0.3])[0]
        
        # Random weather conditions
        weather_conditions = ["sunny", "rainy", "cloudy", "hot", "cold"]
        weather = random.choice(weather_conditions)
        
        # Random mood
        moods = ["happy", "tired", "stressed", "celebrating", "normal"]
        mood = random.choice(moods)
        
        history_entry = EatingHistory(
            user_id=user.id,
            restaurant_id=restaurant.id,
            dish_name=dish_name,
            cuisine_type=cuisine_type,
            price=price,
            rating=rating,
            meal_type=meal_type,
            date_time=date,
            weather=weather,
            mood=mood,
            was_satisfied=rating >= 3
        )
        eating_history.append(history_entry)
    
    # Add eating history to database
    for entry in eating_history:
        db.add(entry)
    
    db.commit()
    print(f"✅ Added {len(eating_history)} eating history entries")
    
    print("\n🎉 Sample data creation completed!")
    print(f"📊 User ID: {user.id}")
    print(f"🍽️  Restaurants: {len(restaurants)}")
    print(f"📝 History entries: {len(eating_history)}")
    print("\n🚀 You can now test the application with this sample data!")

if __name__ == "__main__":
    create_sample_data()