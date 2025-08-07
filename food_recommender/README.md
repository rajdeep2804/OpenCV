# Smart Food Recommender 🍽️

An AI-powered food recommendation system that helps you decide what to eat based on your past eating habits, location, weather, mood, budget, and other contextual factors.

## 🌟 Features

### Core Features
- **Personalized Recommendations**: AI-driven suggestions based on your eating history
- **Multi-Source Integration**: Fetches restaurants from Swiggy and Zomato APIs
- **Context-Aware**: Considers weather, time of day, mood, and budget
- **Learning System**: Improves recommendations based on your feedback
- **Real-time Analytics**: Track your eating patterns and preferences

### Smart Parameters Considered
1. **Past Eating Habits** - Frequency, preferences, ratings
2. **Location & Nearby Restaurants** - Using Swiggy/Zomato APIs
3. **Budget Constraints** - Price range filtering
4. **Time of Day** - Lunch vs Dinner preferences
5. **Cuisine Preferences** - Based on history analysis
6. **Dietary Restrictions** - Vegetarian, vegan, etc.
7. **Weather Conditions** - Comfort food vs light meals
8. **Day of Week** - Weekend vs weekday patterns
9. **Health Goals** - Calorie tracking, nutrition
10. **Social Context** - Solo dining vs group dining
11. **Mood & Emotions** - Stress, celebration, tiredness
12. **Delivery Time** - Fast delivery preferences

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip
- API keys for Swiggy and Zomato (optional)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd food_recommender
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys and settings
```

4. **Run the application**
```bash
python main.py
```

5. **Open your browser**
```
http://localhost:8000
```

## 🔧 Configuration

### Environment Variables (.env)
```env
# API Keys (Optional - app works without them)
SWIGGY_API_KEY=your_swiggy_api_key_here
ZOMATO_API_KEY=your_zomato_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here

# Database
DATABASE_URL=sqlite:///./food_recommender.db

# App Settings
DEBUG=True
SECRET_KEY=your_secret_key_here

# Default Location (Bangalore)
DEFAULT_LATITUDE=12.9716
DEFAULT_LONGITUDE=77.5946
```

### Getting API Keys

#### Swiggy API
- Currently uses web scraping (no official API)
- For production, consider using their partner APIs

#### Zomato API
1. Go to [Zomato Developers](https://developers.zomato.com/)
2. Sign up for an account
3. Create a new application
4. Get your API key

#### OpenWeatherMap API (Optional)
1. Go to [OpenWeatherMap](https://openweathermap.org/api)
2. Sign up for a free account
3. Get your API key

## 📊 Database Schema

### Users
- Basic profile information
- Location preferences
- Budget constraints
- Dietary restrictions

### Restaurants
- Restaurant details from Swiggy/Zomato
- Location, ratings, cuisine types
- Price ranges and delivery times

### Eating History
- User's past orders and ratings
- Contextual information (weather, mood, time)
- Satisfaction tracking

### User Preferences
- Learned preferences over time
- Cuisine and meal type preferences
- Weather and time-based patterns

## 🎯 Usage Guide

### 1. Create Your Profile
- Enter your name and email
- Set your budget range
- Allow location access for nearby restaurants

### 2. Get Recommendations
- Select meal type (breakfast/lunch/dinner/snack)
- Choose cuisine preference (optional)
- Set your current mood (optional)
- Click "Find My Perfect Meal"

### 3. Rate and Learn
- Rate restaurants you try
- Provide feedback on recommendations
- The system learns from your preferences

### 4. View Analytics
- Check your eating patterns
- See preferred cuisines and restaurants
- Track your spending habits

## 🔌 API Endpoints

### User Management
- `POST /users/` - Create user profile
- `GET /users/{user_id}` - Get user details
- `PUT /users/{user_id}` - Update user preferences

### Restaurants
- `GET /restaurants/` - List restaurants
- `GET /restaurants/nearby/` - Find nearby restaurants
- `POST /restaurants/` - Add restaurant

### Recommendations
- `POST /recommendations/` - Get personalized recommendations
- `POST /recommendations/feedback/` - Submit feedback

### Analytics
- `GET /analytics/user/{user_id}` - User eating patterns

### External APIs
- `GET /api/swiggy/restaurants/` - Fetch from Swiggy
- `GET /api/zomato/restaurants/` - Fetch from Zomato
- `POST /api/sync-restaurants/` - Sync from both APIs

## 🧠 How It Works

### Recommendation Algorithm

1. **Context Analysis**
   - Current time and day
   - Weather conditions
   - User's mood and preferences

2. **Pattern Recognition**
   - Analyze eating history
   - Identify cuisine preferences
   - Learn budget patterns
   - Understand time-based preferences

3. **Scoring System**
   - Restaurant rating (20% weight)
   - Cuisine preference match (25% weight)
   - Budget compatibility (20% weight)
   - Weather preference (15% weight)
   - Time preference (10% weight)
   - Delivery time (10% weight)

4. **Learning Loop**
   - Track user selections
   - Update preference weights
   - Improve future recommendations

## 🛠️ Development

### Project Structure
```
food_recommender/
├── main.py                 # FastAPI application
├── models.py              # Database models
├── schemas.py             # Pydantic schemas
├── database.py            # Database configuration
├── api_clients.py         # External API clients
├── recommendation_engine.py # Core recommendation logic
├── templates/
│   └── index.html         # Web interface
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

### Adding New Features

1. **New Recommendation Factors**
   - Add to `recommendation_engine.py`
   - Update scoring algorithm
   - Add to database models if needed

2. **New API Integration**
   - Create new client in `api_clients.py`
   - Add endpoints in `main.py`
   - Update frontend if needed

3. **UI Enhancements**
   - Modify `templates/index.html`
   - Add new JavaScript functions
   - Update API calls

## 🧪 Testing

### Sample Data
```bash
# Add sample restaurants
python -c "
from database import get_db, create_tables
from models import Restaurant
from sqlalchemy.orm import Session

create_tables()
db = next(get_db())

# Add sample restaurants
restaurants = [
    Restaurant(name='Pizza Palace', cuisine_type='Italian', latitude=12.9716, longitude=77.5946, rating=4.2, price_range='$$'),
    Restaurant(name='Spice Garden', cuisine_type='Indian', latitude=12.9716, longitude=77.5946, rating=4.5, price_range='$$'),
    Restaurant(name='Sushi Bar', cuisine_type='Japanese', latitude=12.9716, longitude=77.5946, rating=4.0, price_range='$$$'),
]

for restaurant in restaurants:
    db.add(restaurant)
db.commit()
print('Sample data added!')
"
```

## 🚀 Deployment

### Local Development
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment
1. Use a production WSGI server (Gunicorn)
2. Set up a reverse proxy (Nginx)
3. Use a production database (PostgreSQL)
4. Set up environment variables
5. Enable HTTPS

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Swiggy and Zomato for restaurant data
- OpenWeatherMap for weather data
- FastAPI for the web framework
- Tailwind CSS for styling

## 📞 Support

For questions or support:
- Create an issue on GitHub
- Check the documentation
- Review the API endpoints

---

**Happy Eating! 🍕🍜🍔**