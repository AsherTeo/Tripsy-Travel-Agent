from pydantic import BaseModel, Field
from typing import Optional, Literal, List


Interest = Literal['shopping', 'hiking', 'museums', 'temples', 'nightlife',
                   'beaches', 'nature', 'theme parks', 'history', 'food']


class ItineraryParams(BaseModel):

    destination : str = Field(description="City or country the user wants to visit")
    start_date: str = Field(description="Departure date in YYYY-MM-DD format, e.g. 2026-12-01")
    end_date: str = Field(description="Return date in YYYY-MM-DD format")
    interests: Optional[List[Interest]] = Field(default= None, description="Activities the user likes. Leave null if the user did not say.")
    cuisine: List[str] = Field(default_factory=lambda: ['local'],description="Cuisines wanted, lowercase, e.g. 'chinese food' -> 'chinese'")
    food_types: Optional[List[str]]= Field(default=None, description="e.g. street food, fine dining, cafes")
    places_per_day: int = Field(default=3, description="Places to visit per day")



