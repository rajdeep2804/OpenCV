from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    latitude: Optional[float] = 12.9716
    longitude: Optional[float] = 77.5946
    budget_min: Optional[float] = 0.0
    budget_max: Optional[float] = 1000.0
    dietary_restrictions: Optional[str] = ""
    cuisine_preferences: Optional[str] = ""

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Restaurant schemas
class RestaurantBase(BaseModel):
    name: str
    cuisine_type: str
    address: str
    latitude: float
    longitude: float
    rating: Optional[float] = 0.0
    price_range: Optional[str] = "$$"
    delivery_time: Optional[int] = 30
    is_open: Optional[bool] = True
    source: Optional[str] = "swiggy"
    external_id: Optional[str] = None

class RestaurantCreate(RestaurantBase):
    pass

class Restaurant(RestaurantBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Eating history schemas
class EatingHistoryBase(BaseModel):
    restaurant_id: int
    dish_name: str
    cuisine_type: str
    price: float
    rating: float
    meal_type: str
    weather: Optional[str] = None
    mood: Optional[str] = None
    was_satisfied: Optional[bool] = True

class EatingHistoryCreate(EatingHistoryBase):
    pass

class EatingHistory(EatingHistoryBase):
    id: int
    user_id: int
    date_time: datetime
    
    class Config:
        from_attributes = True

# Recommendation schemas
class RecommendationRequest(BaseModel):
    user_id: int
    meal_type: str  # "breakfast", "lunch", "dinner", "snack"
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    cuisine_preference: Optional[str] = None
    weather: Optional[str] = None
    mood: Optional[str] = None
    is_group_dining: Optional[bool] = False
    dietary_restrictions: Optional[List[str]] = None

class RecommendationResponse(BaseModel):
    restaurants: List[Restaurant]
    recommendation_factors: Dict[str, Any]
    confidence_score: float
    alternative_suggestions: List[str]

# API response schemas
class SwiggyRestaurant(BaseModel):
    id: str
    name: str
    cuisine: List[str]
    rating: float
    delivery_time: int
    cost_for_two: int
    location: Dict[str, float]

class ZomatoRestaurant(BaseModel):
    restaurant_id: str
    name: str
    cuisines: str
    user_rating: Dict[str, Any]
    average_cost_for_two: int
    location: Dict[str, Any]

# Weather and context schemas
class WeatherInfo(BaseModel):
    condition: str
    temperature: float
    humidity: float
    is_rainy: bool

class UserContext(BaseModel):
    time_of_day: str
    day_of_week: int
    weather: Optional[WeatherInfo] = None
    mood: Optional[str] = None
    budget_available: float
    is_weekend: bool