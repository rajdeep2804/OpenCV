from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from database import get_db, create_tables
from models import User, Restaurant, EatingHistory, UserPreference
from schemas import (
    UserCreate, User as UserSchema, 
    RestaurantCreate, Restaurant as RestaurantSchema,
    EatingHistoryCreate, EatingHistory as EatingHistorySchema,
    RecommendationRequest, RecommendationResponse
)
from recommendation_engine import FoodRecommendationEngine
from api_clients import get_api_client, SwiggyAPI, ZomatoAPI

app = FastAPI(
    title="Smart Food Recommender",
    description="AI-powered food recommendation system based on eating habits, location, and context",
    version="1.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with recommendation interface"""
    return templates.TemplateResponse("index.html", {"request": request})

# User endpoints
@app.post("/users/", response_model=UserSchema)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/{user_id}", response_model=UserSchema)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=UserSchema)
def update_user(user_id: int, user_update: UserCreate, db: Session = Depends(get_db)):
    """Update user preferences"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    for field, value in user_update.dict().items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    return user

# Restaurant endpoints
@app.post("/restaurants/", response_model=RestaurantSchema)
def create_restaurant(restaurant: RestaurantCreate, db: Session = Depends(get_db)):
    """Add a restaurant to the database"""
    db_restaurant = Restaurant(**restaurant.dict())
    db.add(db_restaurant)
    db.commit()
    db.refresh(db_restaurant)
    return db_restaurant

@app.get("/restaurants/", response_model=List[RestaurantSchema])
def get_restaurants(
    skip: int = 0, 
    limit: int = 100, 
    cuisine: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get restaurants with optional filtering"""
    query = db.query(Restaurant)
    if cuisine:
        query = query.filter(Restaurant.cuisine_type.ilike(f"%{cuisine}%"))
    return query.offset(skip).limit(limit).all()

@app.get("/restaurants/nearby/", response_model=List[RestaurantSchema])
def get_nearby_restaurants(
    latitude: float = Query(..., description="User latitude"),
    longitude: float = Query(..., description="User longitude"),
    radius: float = Query(5.0, description="Search radius in km"),
    db: Session = Depends(get_db)
):
    """Get restaurants near the given coordinates"""
    # Simple distance calculation (in production, use proper geospatial queries)
    restaurants = db.query(Restaurant).all()
    nearby = []
    
    for restaurant in restaurants:
        distance = ((restaurant.latitude - latitude) ** 2 + 
                   (restaurant.longitude - longitude) ** 2) ** 0.5
        if distance <= radius / 111:  # Rough conversion to degrees
            nearby.append(restaurant)
    
    return nearby

# Eating history endpoints
@app.post("/eating-history/", response_model=EatingHistorySchema)
def add_eating_history(history: EatingHistoryCreate, db: Session = Depends(get_db)):
    """Add eating history entry"""
    db_history = EatingHistory(**history.dict())
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    return db_history

@app.get("/eating-history/{user_id}", response_model=List[EatingHistorySchema])
def get_eating_history(user_id: int, db: Session = Depends(get_db)):
    """Get eating history for a user"""
    history = db.query(EatingHistory).filter(EatingHistory.user_id == user_id).all()
    return history

# Recommendation endpoints
@app.post("/recommendations/", response_model=RecommendationResponse)
def get_recommendations(request: RecommendationRequest, db: Session = Depends(get_db)):
    """Get personalized restaurant recommendations"""
    engine = FoodRecommendationEngine(db)
    
    try:
        result = engine.get_recommendations(request.dict())
        return RecommendationResponse(
            restaurants=result["restaurants"],
            recommendation_factors=result["recommendation_factors"],
            confidence_score=result["confidence_score"],
            alternative_suggestions=result["alternative_suggestions"]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/recommendations/feedback/")
def submit_recommendation_feedback(
    user_id: int,
    restaurant_id: int,
    rating: float = Query(..., ge=1, le=5),
    feedback: str = Query("accepted", regex="^(accepted|rejected|modified)$"),
    db: Session = Depends(get_db)
):
    """Submit feedback for a recommendation"""
    engine = FoodRecommendationEngine(db)
    engine.update_user_preferences(user_id, restaurant_id, rating, feedback)
    return {"message": "Feedback recorded successfully"}

# API integration endpoints
@app.get("/api/swiggy/restaurants/")
def fetch_swiggy_restaurants(
    latitude: float = Query(..., description="Latitude"),
    longitude: float = Query(..., description="Longitude"),
    cuisine: Optional[str] = Query(None, description="Cuisine filter")
):
    """Fetch restaurants from Swiggy API"""
    try:
        swiggy_api = SwiggyAPI()
        restaurants = swiggy_api.search_restaurants(latitude, longitude, cuisine)
        return {"restaurants": restaurants, "source": "swiggy"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching from Swiggy: {str(e)}")

@app.get("/api/zomato/restaurants/")
def fetch_zomato_restaurants(
    latitude: float = Query(..., description="Latitude"),
    longitude: float = Query(..., description="Longitude"),
    cuisine: Optional[str] = Query(None, description="Cuisine filter")
):
    """Fetch restaurants from Zomato API"""
    try:
        zomato_api = ZomatoAPI()
        restaurants = zomato_api.search_restaurants(latitude, longitude, cuisine)
        return {"restaurants": restaurants, "source": "zomato"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching from Zomato: {str(e)}")

@app.post("/api/sync-restaurants/")
def sync_restaurants_from_apis(
    latitude: float = Query(..., description="Latitude"),
    longitude: float = Query(..., description="Longitude"),
    db: Session = Depends(get_db)
):
    """Sync restaurants from both Swiggy and Zomato APIs"""
    synced_count = 0
    
    # Sync from Swiggy
    try:
        swiggy_api = SwiggyAPI()
        swiggy_restaurants = swiggy_api.search_restaurants(latitude, longitude)
        
        for rest_data in swiggy_restaurants:
            # Check if restaurant already exists
            existing = db.query(Restaurant).filter(
                Restaurant.external_id == str(rest_data["id"])
            ).first()
            
            if not existing:
                restaurant = Restaurant(
                    name=rest_data["name"],
                    cuisine_type=", ".join(rest_data["cuisine"]),
                    address="",  # Would need to fetch from API
                    latitude=rest_data["location"]["latitude"],
                    longitude=rest_data["location"]["longitude"],
                    rating=rest_data["rating"],
                    delivery_time=rest_data["delivery_time"],
                    source="swiggy",
                    external_id=str(rest_data["id"])
                )
                db.add(restaurant)
                synced_count += 1
    except Exception as e:
        print(f"Error syncing from Swiggy: {e}")
    
    # Sync from Zomato
    try:
        zomato_api = ZomatoAPI()
        zomato_restaurants = zomato_api.search_restaurants(latitude, longitude)
        
        for rest_data in zomato_restaurants:
            # Check if restaurant already exists
            existing = db.query(Restaurant).filter(
                Restaurant.external_id == str(rest_data["id"])
            ).first()
            
            if not existing:
                restaurant = Restaurant(
                    name=rest_data["name"],
                    cuisine_type=", ".join(rest_data["cuisine"]),
                    address="",  # Would need to fetch from API
                    latitude=rest_data["location"]["latitude"],
                    longitude=rest_data["location"]["longitude"],
                    rating=rest_data["rating"],
                    delivery_time=rest_data["delivery_time"],
                    source="zomato",
                    external_id=str(rest_data["id"])
                )
                db.add(restaurant)
                synced_count += 1
    except Exception as e:
        print(f"Error syncing from Zomato: {e}")
    
    db.commit()
    return {"message": f"Synced {synced_count} new restaurants"}

# Analytics endpoints
@app.get("/analytics/user/{user_id}")
def get_user_analytics(user_id: int, db: Session = Depends(get_db)):
    """Get analytics for a user"""
    engine = FoodRecommendationEngine(db)
    patterns = engine.analyze_eating_patterns(user_id)
    
    # Get recent history
    recent_history = db.query(EatingHistory).filter(
        EatingHistory.user_id == user_id
    ).order_by(EatingHistory.date_time.desc()).limit(10).all()
    
    return {
        "eating_patterns": patterns,
        "recent_history": [
            {
                "restaurant": history.restaurant.name if history.restaurant else "Unknown",
                "dish": history.dish_name,
                "rating": history.rating,
                "date": history.date_time.isoformat()
            }
            for history in recent_history
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)