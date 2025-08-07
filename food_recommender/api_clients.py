import requests
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

class SwiggyAPI:
    def __init__(self):
        self.api_key = os.getenv("SWIGGY_API_KEY")
        self.base_url = "https://www.swiggy.com/dapi"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
        }
    
    def search_restaurants(self, latitude: float, longitude: float, cuisine: Optional[str] = None) -> List[Dict]:
        """Search for restaurants near the given coordinates"""
        try:
            url = f"{self.base_url}/restaurants/search/v3"
            params = {
                "lat": latitude,
                "lng": longitude,
                "restaurantId": "",
                "filters": json.dumps({
                    "filters": {
                        "cuisine": [cuisine] if cuisine else [],
                        "costForTwo": [],
                        "sortBy": "RELEVANCE"
                    }
                }),
                "offset": 0,
                "pageType": "SEE_ALL",
                "userLatitude": latitude,
                "userLongitude": longitude
            }
            
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            restaurants = []
            
            if "data" in data and "cards" in data["data"]:
                for card in data["data"]["cards"]:
                    if "card" in card and "card" in card["card"]:
                        restaurant_data = card["card"]["card"]["info"]
                        restaurants.append({
                            "id": restaurant_data.get("id"),
                            "name": restaurant_data.get("name"),
                            "cuisine": restaurant_data.get("cuisines", []),
                            "rating": restaurant_data.get("avgRating", 0.0),
                            "delivery_time": restaurant_data.get("deliveryTime", 30),
                            "cost_for_two": restaurant_data.get("costForTwo", 500),
                            "location": {
                                "latitude": restaurant_data.get("lat", latitude),
                                "longitude": restaurant_data.get("lng", longitude)
                            }
                        })
            
            return restaurants
            
        except Exception as e:
            print(f"Error fetching Swiggy restaurants: {e}")
            return []

class ZomatoAPI:
    def __init__(self):
        self.api_key = os.getenv("ZOMATO_API_KEY")
        self.base_url = "https://developers.zomato.com/api/v2.1"
        self.headers = {
            "user-key": self.api_key,
            "Accept": "application/json"
        }
    
    def search_restaurants(self, latitude: float, longitude: float, cuisine: Optional[str] = None) -> List[Dict]:
        """Search for restaurants near the given coordinates"""
        try:
            url = f"{self.base_url}/search"
            params = {
                "lat": latitude,
                "lon": longitude,
                "radius": 5000,  # 5km radius
                "sort": "rating",
                "order": "desc"
            }
            
            if cuisine:
                # First get cuisine ID
                cuisine_id = self._get_cuisine_id(cuisine)
                if cuisine_id:
                    params["cuisines"] = cuisine_id
            
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            restaurants = []
            
            if "restaurants" in data:
                for restaurant in data["restaurants"]:
                    rest_data = restaurant["restaurant"]
                    restaurants.append({
                        "id": rest_data.get("id"),
                        "name": rest_data.get("name"),
                        "cuisine": rest_data.get("cuisines", "").split(", "),
                        "rating": float(rest_data.get("user_rating", {}).get("aggregate_rating", 0)),
                        "delivery_time": rest_data.get("average_cost_for_two", 500) // 100,  # Rough estimate
                        "cost_for_two": rest_data.get("average_cost_for_two", 500),
                        "location": {
                            "latitude": float(rest_data.get("location", {}).get("latitude", latitude)),
                            "longitude": float(rest_data.get("location", {}).get("longitude", longitude))
                        }
                    })
            
            return restaurants
            
        except Exception as e:
            print(f"Error fetching Zomato restaurants: {e}")
            return []
    
    def _get_cuisine_id(self, cuisine_name: str) -> Optional[int]:
        """Get cuisine ID from cuisine name"""
        try:
            url = f"{self.base_url}/cuisines"
            params = {"lat": 12.9716, "lon": 77.5946}  # Default to Bangalore
            
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            if "cuisines" in data:
                for cuisine in data["cuisines"]:
                    if cuisine_name.lower() in cuisine["cuisine"]["cuisine_name"].lower():
                        return cuisine["cuisine"]["cuisine_id"]
            
            return None
            
        except Exception as e:
            print(f"Error getting cuisine ID: {e}")
            return None

class WeatherAPI:
    def __init__(self):
        # Using OpenWeatherMap API (free tier)
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
    
    def get_weather(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get current weather for the given coordinates"""
        try:
            if not self.api_key:
                return {
                    "condition": "unknown",
                    "temperature": 25.0,
                    "humidity": 60.0,
                    "is_rainy": False
                }
            
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.api_key,
                "units": "metric"
            }
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "condition": data.get("weather", [{}])[0].get("main", "unknown").lower(),
                "temperature": data.get("main", {}).get("temp", 25.0),
                "humidity": data.get("main", {}).get("humidity", 60.0),
                "is_rainy": "rain" in data.get("weather", [{}])[0].get("main", "").lower()
            }
            
        except Exception as e:
            print(f"Error fetching weather: {e}")
            return {
                "condition": "unknown",
                "temperature": 25.0,
                "humidity": 60.0,
                "is_rainy": False
            }

# Factory function to get the appropriate API client
def get_api_client(source: str = "swiggy"):
    if source.lower() == "swiggy":
        return SwiggyAPI()
    elif source.lower() == "zomato":
        return ZomatoAPI()
    else:
        raise ValueError(f"Unsupported API source: {source}")