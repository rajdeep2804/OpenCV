# Quick Start Guide 🚀

Get the Smart Food Recommender running in 5 minutes!

## Option 1: Simple Python Setup (Recommended)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python run.py
```

### 3. Open Your Browser
Go to: http://localhost:8000

## Option 2: Docker Setup

### 1. Build and Run with Docker
```bash
docker-compose up --build
```

### 2. Open Your Browser
Go to: http://localhost:8000

## Option 3: Manual Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Database
```bash
python sample_data.py
```

### 3. Start Server
```bash
python main.py
```

## What You'll See

1. **Home Page**: Create your profile with name, email, and budget
2. **Location Access**: Allow location access for nearby restaurants
3. **Recommendations**: Get personalized food suggestions
4. **Rating System**: Rate restaurants to improve future recommendations
5. **Analytics**: View your eating patterns and preferences

## Sample Data

The app comes with:
- 10 sample restaurants (Italian, Indian, Japanese, etc.)
- 1 sample user with 30 days of eating history
- Various cuisines and price ranges

## API Documentation

Once running, visit:
- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Testing

Run the test suite:
```bash
python test_app.py
```

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Database Issues
```bash
# Remove and recreate database
rm food_recommender.db
python sample_data.py
```

### Dependencies Issues
```bash
# Upgrade pip and reinstall
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. **Add API Keys**: Get Swiggy/Zomato API keys for real restaurant data
2. **Customize**: Modify the recommendation algorithm in `recommendation_engine.py`
3. **Deploy**: Use Docker for production deployment
4. **Extend**: Add new features like dietary restrictions, health tracking

## Support

- Check the main README.md for detailed documentation
- Review API endpoints at http://localhost:8000/docs
- Create issues for bugs or feature requests

---

**Enjoy your smart food recommendations! 🍕🍜🍔**