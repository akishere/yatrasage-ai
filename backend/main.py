from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator

# --------- Schemas ---------
class ItineraryRequest(BaseModel):
    destination: str = Field(..., description="City or region, e.g. 'Jaipur'")
    start_date: str = Field(..., description="YYYY-MM-DD")
    end_date: str = Field(..., description="YYYY-MM-DD")
    interests: Optional[List[str]] = []
    budget: Optional[str] = "moderate"

    @validator("start_date", "end_date")
    def validate_dates(cls, v):
        # raises if bad format
        datetime.strptime(v, "%Y-%m-%d")
        return v

class DayPlan(BaseModel):
    day: int
    date: str
    summary: str
    activities: List[str]

class BookingLinks(BaseModel):
    flights: Optional[str] = None
    hotels: Optional[str] = None
    activities: Optional[str] = None

class ItineraryResponse(BaseModel):
    destination: str
    days: List[DayPlan]
    booking_links: BookingLinks
    notes: Optional[str] = None

# --------- App ---------
app = FastAPI(title="YatraSage AI Backend", version="1.0.0")

# CORS - allow all for prototype
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# --------- Helpers ---------
SAMPLE_ACTIVITIES = {
    "heritage": [
        "Guided heritage walk in the old city",
        "Visit a fort and museum with a local guide",
        "Photowalk at an iconic landmark at sunrise",
    ],
    "food": [
        "Street food trail with must-try local snacks",
        "Dinner at a top-rated regional restaurant",
        "Morning chai & breakfast at a popular joint",
    ],
    "adventure": [
        "Early morning trek / hike nearby",
        "Zip-lining or boating experience (weather permitting)",
        "Try an ATV or water-sport activity",
    ],
    "nightlife": [
        "Rooftop lounge with live music",
        "Pub hop through top-rated venues",
        "Night bazaar exploration",
    ],
    "nature": [
        "Lakeside/riverfront sunset point",
        "City park / garden relaxation",
        "Birding or nature trail (seasonal)",
    ],
}

def parse_interests(interests: List[str]) -> List[str]:
    keys = []
    for raw in interests or []:
        k = raw.strip().lower()
        if k in SAMPLE_ACTIVITIES:
            keys.append(k)
    if not keys:
        keys = ["heritage", "food"]
    return keys

def daterange(start: datetime, end: datetime):
    for i in range((end - start).days + 1):
        yield start + timedelta(days=i)

def make_emt_links(destination: str) -> BookingLinks:
    # Simple friendly redirects (user refines origin/dates on EMT)
    dest_slug = destination.strip().lower().replace(" ", "-")
    flights = "https://www.easemytrip.com/flights.html"
    hotels = f"https://www.easemytrip.com/hotels/hotels-in-{dest_slug}/"
    activities = "https://www.easemytrip.com/activities/"
    return BookingLinks(flights=flights, hotels=hotels, activities=activities)

def synthesize_notes(destination: str, budget: str, interests: List[str]) -> str:
    theme = ", ".join(interests[:3])
    return f"Personalized {theme} itinerary for {destination} on a {budget} budget."

# --------- Routes ---------
@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "ts": datetime.utcnow().isoformat()}

@app.post("/api/generate_itinerary", response_model=ItineraryResponse)
def generate_itinerary(req: ItineraryRequest):
    start = datetime.strptime(req.start_date, "%Y-%m-%d")
    end = datetime.strptime(req.end_date, "%Y-%m-%d")
    if end < start:
        raise HTTPException(400, "end_date must be on/after start_date")

    interest_keys = parse_interests(req.interests)
    days = list(daterange(start, end))
    day_plans: List[DayPlan] = []

    for idx, day in enumerate(days, start=1):
        # Rotate interest buckets morning/afternoon/evening
        buckets = ["morning", "afternoon", "evening"]
        activities: List[str] = []
        for b_i, bucket in enumerate(buckets):
            key = interest_keys[(idx + b_i) % len(interest_keys)]
            options = SAMPLE_ACTIVITIES.get(key, SAMPLE_ACTIVITIES["heritage"])
            activity = options[(idx + b_i) % len(options)]
            activities.append(f"{bucket.title()}: {activity}")
        activities.append(f"Optional: Explore a hidden gem in {req.destination}.")

        day_plans.append(DayPlan(
            day=idx,
            date=day.strftime("%Y-%m-%d"),
            summary=f"Day {idx} in {req.destination}",
            activities=activities
        ))

    return ItineraryResponse(
        destination=req.destination,
        days=day_plans,
        booking_links=make_emt_links(req.destination),
        notes=synthesize_notes(req.destination, req.budget, interest_keys),
    )
