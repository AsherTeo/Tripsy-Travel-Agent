from pydantic import BaseModel, Field
from typing import Optional, Literal, List

class ItineraryParams(BaseModel):

    destination : str 
    start_date: str = Field(description="Departure date in YYYY-MM-DD format, e.g. 2026-12-01")
    end_date: str = Field(description="Return date in YYYY-MM-DD format")
    interest: Optional[List[str]] = Literal['shopping', 'hiking', ...]
    cuisine: List[str] = Field(default= 'local', 
                               description= 'Get the cuisine from the user example: chinese food return "chinese"'
                               
                               ),
    type_of_food: List[str] = Field(description= 'street food, fine dining, ...')
    number_of_location : int = Field(default= 3 , description='Number of places in a day')
