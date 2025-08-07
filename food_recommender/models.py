from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    latitude = Column(Float, default=12.9716)
    longitude = Column(Float, default=77.5946)
    budget_min = Column(Float, default=0.0)
    budget_max = Column(Float, default=1000.0)
    dietary_restrictions = Column(Text, default="")  # JSON string
    cuisine_preferences = Column(Text, default="")   # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    eating_history = relationship("EatingHistory", back_populates="user")
    preferences = relationship("UserPreference", back_populates="user")

class Restaurant(Base):
    __tablename__ = "restaurants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cuisine_type = Column(String, index=True)
    address = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    rating = Column(Float, default=0.0)
    price_range = Column(String)  # $, $$, $$$, $$$$
    delivery_time = Column(Integer)  # in minutes
    is_open = Column(Boolean, default=True)
    source = Column(String)  # "swiggy" or "zomato"
    external_id = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class EatingHistory(Base):
    __tablename__ = "eating_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    dish_name = Column(String)
    cuisine_type = Column(String)
    price = Column(Float)
    rating = Column(Float)  # 1-5 scale
    meal_type = Column(String)  # "breakfast", "lunch", "dinner", "snack"
    date_time = Column(DateTime, default=datetime.utcnow)
    weather = Column(String)  # weather condition when ordered
    mood = Column(String)  # user's mood
    was_satisfied = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="eating_history")
    restaurant = relationship("Restaurant")

class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    cuisine_type = Column(String)
    preference_score = Column(Float, default=0.0)  # 0-1 scale
    meal_type = Column(String)  # "breakfast", "lunch", "dinner"
    day_of_week = Column(Integer)  # 0-6 (Monday=0)
    time_of_day = Column(String)  # "morning", "afternoon", "evening", "night"
    weather_preference = Column(String)  # weather condition preference
    budget_range = Column(String)  # "low", "medium", "high"
    
    # Relationships
    user = relationship("User", back_populates="preferences")

class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    recommended_restaurants = Column(Text)  # JSON string of restaurant IDs
    selected_restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=True)
    recommendation_factors = Column(Text)  # JSON string of factors considered
    user_feedback = Column(String)  # "accepted", "rejected", "modified"
    created_at = Column(DateTime, default=datetime.utcnow)