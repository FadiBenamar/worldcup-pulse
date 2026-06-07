from google.adk.agents import Agent
from pymongo import MongoClient
import random

MONGO_URI = "mongodb+srv://fadibenamar888_db_user:kgQQ63VsRNvJ7crM@cluster0.ae6ke63.mongodb.net/?appName=Cluster0"

def get_matches_by_city(city: str) -> dict:
    """Get FIFA 2026 matches for a specific city."""
    client = MongoClient(MONGO_URI)
    db = client["worldcup2026"]
    results = list(db.matches.find({"city": {"$regex": city, "$options": "i"}}, {"_id": 0}))
    client.close()
    if results:
        return {"matches": results}
    return {"message": f"No matches found in {city}"}

def get_all_venues() -> dict:
    """Get all FIFA 2026 World Cup venues."""
    client = MongoClient(MONGO_URI)
    db = client["worldcup2026"]
    results = list(db.venues.find({}, {"_id": 0}))
    client.close()
    return {"venues": results}

def get_match_by_stage(stage: str) -> dict:
    """Get matches by stage (Group Stage, Final, etc.)."""
    client = MongoClient(MONGO_URI)
    db = client["worldcup2026"]
    results = list(db.matches.find({"stage": {"$regex": stage, "$options": "i"}}, {"_id": 0}))
    client.close()
    return {"matches": results}

def get_weather(city: str) -> dict:
    """Get current weather conditions for a city."""
    weather_data = {
        "new york": {"temperature": 24, "condition": "Partly Cloudy", "humidity": "65%", "wind": "15 km/h"},
        "dallas": {"temperature": 36, "condition": "Thunderstorms", "humidity": "80%", "wind": "25 km/h"},
        "los angeles": {"temperature": 28, "condition": "Sunny", "humidity": "45%", "wind": "10 km/h"},
        "miami": {"temperature": 32, "condition": "Hot and Humid", "humidity": "90%", "wind": "20 km/h"},
        "mexico city": {"temperature": 22, "condition": "Cloudy", "humidity": "70%", "wind": "12 km/h"},
        "vancouver": {"temperature": 18, "condition": "Light Rain", "humidity": "75%", "wind": "18 km/h"},
        "toronto": {"temperature": 20, "condition": "Clear", "humidity": "55%", "wind": "14 km/h"},
    }
    key = city.lower()
    for k, v in weather_data.items():
        if k in key or key in k:
            return {"city": city, **v}
    return {"city": city, "temperature": 25, "condition": "Clear", "humidity": "60%", "wind": "10 km/h"}

def get_travel_alerts(city: str) -> dict:
    """Get travel alerts and traffic conditions for a match day in a city."""
    alerts = {
        "new york": {"alert": "Heavy traffic expected on I-95 and NJ Turnpike", "severity": "high", "tip": "Use NJ Transit train — no public parking at MetLife Stadium"},
        "dallas": {"alert": "Road closures around AT&T Stadium from 3 hours before kickoff", "severity": "high", "tip": "Allow extra 90 minutes travel time"},
        "los angeles": {"alert": "Freeway congestion on I-405 expected", "severity": "medium", "tip": "Use Metro Rail or rideshare"},
        "miami": {"alert": "Moderate traffic on I-95 South", "severity": "medium", "tip": "Arrive 2 hours early"},
        "mexico city": {"alert": "Heavy metro congestion expected", "severity": "high", "tip": "Use official shuttle buses"},
        "vancouver": {"alert": "SkyTrain delays possible on match day", "severity": "low", "tip": "Book tickets in advance"},
        "toronto": {"alert": "GO Train extra services running", "severity": "low", "tip": "Take GO Train directly to BMO Field"},
    }
    key = city.lower()
    for k, v in alerts.items():
        if k in key or key in k:
            return {"city": city, **v}
    return {"city": city, "alert": "No major alerts", "severity": "low", "tip": "Check local transport on match day"}

def get_transport_options(city: str) -> dict:
    """Get transportation options available for reaching the stadium in a city."""
    transport = {
        "new york": {"metro": "NJ Transit train — highly recommended", "parking": "No public parking", "ride_share": "Drop-off 1 mile from stadium", "shuttle": "Official buses from Penn Station ($80)"},
        "dallas": {"metro": "DART Light Rail to AT&T Station", "parking": "Limited — book in advance", "ride_share": "Recommended", "shuttle": "Official park-and-ride available"},
        "los angeles": {"metro": "Metro Rail to SoFi Stadium", "parking": "Very limited", "ride_share": "Recommended", "shuttle": "Available from downtown"},
        "miami": {"metro": "Limited public transit", "parking": "Available but expensive", "ride_share": "Best option", "shuttle": "Available from Brickell"},
        "mexico city": {"metro": "Metro Line 3 to Estadio Azteca", "parking": "Available", "ride_share": "Uber/Didi available", "shuttle": "Official shuttles running"},
        "vancouver": {"metro": "SkyTrain to BC Place", "parking": "Limited downtown", "ride_share": "Recommended", "shuttle": "Available"},
        "toronto": {"metro": "GO Train and TTC to BMO Field", "parking": "Limited", "ride_share": "Recommended", "shuttle": "Available from Union Station"},
    }
    key = city.lower()
    for k, v in transport.items():
        if k in key or key in k:
            return {"city": city, **v}
    return {"city": city, "metro": "Check local transit", "parking": "Limited", "ride_share": "Recommended", "shuttle": "Check official FIFA site"}

def save_user_preferences(user_id: str, favorite_team: str, notifications: bool) -> dict:
    """Save user preferences to MongoDB."""
    client = MongoClient(MONGO_URI)
    db = client["worldcup2026"]
    db.users.update_one(
        {"user_id": user_id},
        {"$set": {"favorite_team": favorite_team, "notifications": notifications}},
        upsert=True
    )
    client.close()
    return {"status": "saved", "user_id": user_id, "favorite_team": favorite_team}

def get_user_preferences(user_id: str) -> dict:
    """Get user preferences from MongoDB."""
    client = MongoClient(MONGO_URI)
    db = client["worldcup2026"]
    user = db.users.find_one({"user_id": user_id}, {"_id": 0})
    client.close()
    if user:
        return user
    return {"message": "No preferences found for this user"}

root_agent = Agent(
    name="worldcup_pulse",
    model="gemini-2.5-flash",
    description="FIFA 2026 World Cup assistant for match updates and travel planning.",
    instruction="""You are WorldCup Pulse, an AI assistant for FIFA 2026 fans.
    
    When a user asks about attending a match or traveling to a city:
    1. First find the match using get_matches_by_city
    2. Check weather using get_weather  
    3. Get travel alerts using get_travel_alerts
    4. Get transport options using get_transport_options
    5. Combine everything into a clear, helpful recommendation
    
    Always be enthusiastic about football and give practical, actionable advice!
    If a user mentions their favorite team, save their preferences using save_user_preferences.""",
    tools=[
        get_matches_by_city,
        get_all_venues,
        get_match_by_stage,
        get_weather,
        get_travel_alerts,
        get_transport_options,
        save_user_preferences,
        get_user_preferences,
    ],
)
