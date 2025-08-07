import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
from sqlalchemy.orm import Session
from models import User, Restaurant, EatingHistory, UserPreference, RecommendationLog
from api_clients import WeatherAPI
import math

class FoodRecommendationEngine:
    def __init__(self, db: Session):
        self.db = db
        self.weather_api = WeatherAPI()
        self.scaler = StandardScaler()
        
    def get_user_context(self, user_id: int, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get current context for the user"""
        now = datetime.now()
        
        # Get weather
        weather = self.weather_api.get_weather(latitude, longitude)
        
        # Determine time of day
        hour = now.hour
        if 6 <= hour < 12:
            time_of_day = "morning"
        elif 12 <= hour < 17:
            time_of_day = "afternoon"
        elif 17 <= hour < 21:
            time_of_day = "evening"
        else:
            time_of_day = "night"
        
        # Determine if weekend
        is_weekend = now.weekday() >= 5
        
        return {
            "time_of_day": time_of_day,
            "day_of_week": now.weekday(),
            "weather": weather,
            "is_weekend": is_weekend,
            "current_hour": hour
        }
    
    def analyze_eating_patterns(self, user_id: int) -> Dict[str, Any]:
        """Analyze user's eating patterns and preferences"""
        # Get eating history
        history = self.db.query(EatingHistory).filter(
            EatingHistory.user_id == user_id
        ).all()
        
        if not history:
            return {
                "preferred_cuisines": [],
                "preferred_meal_times": {},
                "average_rating": 3.5,
                "budget_preference": "medium",
                "weather_preferences": {},
                "weekend_patterns": {}
            }
        
        # Analyze cuisine preferences
        cuisine_counts = {}
        for entry in history:
            cuisine = entry.cuisine_type.lower()
            cuisine_counts[cuisine] = cuisine_counts.get(cuisine, 0) + 1
        
        preferred_cuisines = sorted(cuisine_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Analyze meal time preferences
        meal_time_counts = {}
        for entry in history:
            meal_time = entry.date_time.hour
            meal_time_counts[meal_time] = meal_time_counts.get(meal_time, 0) + 1
        
        # Analyze ratings
        ratings = [entry.rating for entry in history if entry.rating]
        avg_rating = sum(ratings) / len(ratings) if ratings else 3.5
        
        # Analyze budget preferences
        prices = [entry.price for entry in history if entry.price]
        avg_price = sum(prices) / len(prices) if prices else 300
        
        if avg_price < 200:
            budget_pref = "low"
        elif avg_price < 500:
            budget_pref = "medium"
        else:
            budget_pref = "high"
        
        # Analyze weather preferences
        weather_prefs = {}
        for entry in history:
            if entry.weather:
                weather = entry.weather.lower()
                if weather not in weather_prefs:
                    weather_prefs[weather] = {"count": 0, "avg_rating": 0}
                weather_prefs[weather]["count"] += 1
                weather_prefs[weather]["avg_rating"] += entry.rating
        
        for weather in weather_prefs:
            weather_prefs[weather]["avg_rating"] /= weather_prefs[weather]["count"]
        
        # Analyze weekend patterns
        weekend_patterns = {"weekend": [], "weekday": []}
        for entry in history:
            if entry.date_time.weekday() >= 5:
                weekend_patterns["weekend"].append(entry.cuisine_type)
            else:
                weekend_patterns["weekday"].append(entry.cuisine_type)
        
        return {
            "preferred_cuisines": [cuisine for cuisine, _ in preferred_cuisines],
            "preferred_meal_times": meal_time_counts,
            "average_rating": avg_rating,
            "budget_preference": budget_pref,
            "weather_preferences": weather_prefs,
            "weekend_patterns": weekend_patterns,
            "average_price": avg_price
        }
    
    def calculate_restaurant_score(self, restaurant: Restaurant, user_patterns: Dict, 
                                 context: Dict, request: Dict) -> float:
        """Calculate a score for a restaurant based on various factors"""
        score = 0.0
        factors = {}
        
        # Base rating score (0-5 scale)
        rating_score = restaurant.rating * 0.2
        score += rating_score
        factors["rating"] = rating_score
        
        # Cuisine preference score
        cuisine_score = 0
        restaurant_cuisine = restaurant.cuisine_type.lower()
        if restaurant_cuisine in user_patterns["preferred_cuisines"]:
            cuisine_score = 1.0
        elif any(cuisine in restaurant_cuisine for cuisine in user_patterns["preferred_cuisines"]):
            cuisine_score = 0.7
        score += cuisine_score
        factors["cuisine_preference"] = cuisine_score
        
        # Budget compatibility score
        budget_score = 0
        if restaurant.price_range == "$" and user_patterns["budget_preference"] in ["low", "medium"]:
            budget_score = 1.0
        elif restaurant.price_range == "$$" and user_patterns["budget_preference"] in ["low", "medium", "high"]:
            budget_score = 0.8
        elif restaurant.price_range == "$$$" and user_patterns["budget_preference"] in ["medium", "high"]:
            budget_score = 0.6
        elif restaurant.price_range == "$$$$" and user_patterns["budget_preference"] == "high":
            budget_score = 0.4
        score += budget_score
        factors["budget_compatibility"] = budget_score
        
        # Weather preference score
        weather_score = 0
        current_weather = context["weather"]["condition"]
        if current_weather in user_patterns["weather_preferences"]:
            weather_pref = user_patterns["weather_preferences"][current_weather]
            weather_score = min(weather_pref["avg_rating"] / 5.0, 1.0)
        score += weather_score
        factors["weather_preference"] = weather_score
        
        # Time of day preference
        time_score = 0
        current_hour = context["current_hour"]
        if current_hour in user_patterns["preferred_meal_times"]:
            time_score = min(user_patterns["preferred_meal_times"][current_hour] / 10.0, 1.0)
        score += time_score
        factors["time_preference"] = time_score
        
        # Weekend vs weekday preference
        day_score = 0
        if context["is_weekend"]:
            weekend_cuisines = user_patterns["weekend_patterns"]["weekend"]
            if restaurant_cuisine in weekend_cuisines:
                day_score = 0.5
        else:
            weekday_cuisines = user_patterns["weekend_patterns"]["weekday"]
            if restaurant_cuisine in weekday_cuisines:
                day_score = 0.5
        score += day_score
        factors["day_preference"] = day_score
        
        # Delivery time score (faster is better)
        delivery_score = max(0, 1 - (restaurant.delivery_time / 60.0))
        score += delivery_score * 0.3
        factors["delivery_time"] = delivery_score * 0.3
        
        # Special meal type preference
        meal_score = 0
        meal_type = request.get("meal_type", "lunch")
        if meal_type == "breakfast" and "breakfast" in restaurant.name.lower():
            meal_score = 0.5
        elif meal_type == "dinner" and any(word in restaurant.name.lower() for word in ["dinner", "fine", "restaurant"]):
            meal_score = 0.3
        score += meal_score
        factors["meal_type"] = meal_score
        
        return score, factors
    
    def get_recommendations(self, request: Dict) -> Dict[str, Any]:
        """Get restaurant recommendations based on user request"""
        user_id = request["user_id"]
        meal_type = request.get("meal_type", "lunch")
        
        # Get user
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        
        # Get user context
        context = self.get_user_context(user_id, user.latitude, user.longitude)
        
        # Analyze eating patterns
        patterns = self.analyze_eating_patterns(user_id)
        
        # Get nearby restaurants
        restaurants = self.db.query(Restaurant).filter(
            Restaurant.is_open == True
        ).all()
        
        # Filter by budget if specified
        if request.get("budget_min") is not None or request.get("budget_max") is not None:
            budget_min = request.get("budget_min", 0)
            budget_max = request.get("budget_max", float('inf'))
            # This is a simplified filter - in reality you'd need actual menu prices
            restaurants = [r for r in restaurants if self._estimate_restaurant_cost(r) >= budget_min and self._estimate_restaurant_cost(r) <= budget_max]
        
        # Calculate scores for each restaurant
        scored_restaurants = []
        for restaurant in restaurants:
            score, factors = self.calculate_restaurant_score(restaurant, patterns, context, request)
            scored_restaurants.append({
                "restaurant": restaurant,
                "score": score,
                "factors": factors
            })
        
        # Sort by score and get top recommendations
        scored_restaurants.sort(key=lambda x: x["score"], reverse=True)
        top_recommendations = scored_restaurants[:10]
        
        # Calculate confidence score
        if top_recommendations:
            avg_score = sum(r["score"] for r in top_recommendations) / len(top_recommendations)
            confidence_score = min(avg_score / 5.0, 1.0)
        else:
            confidence_score = 0.0
        
        # Generate alternative suggestions
        alternative_suggestions = self._generate_alternative_suggestions(patterns, context, request)
        
        # Log recommendation
        self._log_recommendation(user_id, [r["restaurant"].id for r in top_recommendations[:5]], 
                               {"patterns": patterns, "context": context}, "generated")
        
        return {
            "restaurants": [r["restaurant"] for r in top_recommendations],
            "recommendation_factors": {
                "user_patterns": patterns,
                "context": context,
                "individual_scores": {r["restaurant"].name: r["factors"] for r in top_recommendations[:3]}
            },
            "confidence_score": confidence_score,
            "alternative_suggestions": alternative_suggestions
        }
    
    def _estimate_restaurant_cost(self, restaurant: Restaurant) -> float:
        """Estimate cost for one person at a restaurant"""
        price_ranges = {
            "$": 200,
            "$$": 400,
            "$$$": 800,
            "$$$$": 1500
        }
        return price_ranges.get(restaurant.price_range, 400)
    
    def _generate_alternative_suggestions(self, patterns: Dict, context: Dict, request: Dict) -> List[str]:
        """Generate alternative food suggestions"""
        suggestions = []
        
        # Weather-based suggestions
        weather = context["weather"]["condition"]
        if weather == "rainy":
            suggestions.extend(["Hot soup", "Comfort food", "Warm beverages"])
        elif weather == "hot":
            suggestions.extend(["Cold beverages", "Light salads", "Ice cream"])
        
        # Time-based suggestions
        if context["time_of_day"] == "morning":
            suggestions.extend(["Breakfast items", "Coffee shops", "Bakery items"])
        elif context["time_of_day"] == "night":
            suggestions.extend(["Late night food", "Quick bites", "Desserts"])
        
        # Cuisine-based suggestions
        if patterns["preferred_cuisines"]:
            suggestions.extend([f"Try {cuisine} cuisine" for cuisine in patterns["preferred_cuisines"][:2]])
        
        # Budget-based suggestions
        if patterns["budget_preference"] == "low":
            suggestions.extend(["Street food", "Home delivery", "Budget-friendly options"])
        elif patterns["budget_preference"] == "high":
            suggestions.extend(["Fine dining", "Premium restaurants", "Gourmet options"])
        
        return list(set(suggestions))[:5]
    
    def _log_recommendation(self, user_id: int, restaurant_ids: List[int], 
                          factors: Dict, feedback: str):
        """Log recommendation for analysis"""
        log = RecommendationLog(
            user_id=user_id,
            recommended_restaurants=json.dumps(restaurant_ids),
            recommendation_factors=json.dumps(factors),
            user_feedback=feedback
        )
        self.db.add(log)
        self.db.commit()
    
    def update_user_preferences(self, user_id: int, restaurant_id: int, 
                              rating: float, feedback: str = "accepted"):
        """Update user preferences based on their choice"""
        # Log the selection
        self._log_recommendation(user_id, [restaurant_id], {}, feedback)
        
        # Update eating history
        restaurant = self.db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
        if restaurant:
            history = EatingHistory(
                user_id=user_id,
                restaurant_id=restaurant_id,
                dish_name="Selected from recommendation",
                cuisine_type=restaurant.cuisine_type,
                price=self._estimate_restaurant_cost(restaurant),
                rating=rating,
                meal_type="lunch",  # This should be determined from context
                was_satisfied=rating >= 3.0
            )
            self.db.add(history)
            self.db.commit()