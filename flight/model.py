from pydantic import BaseModel, Field
from typing import Literal, Optional, List

class FlightParams(BaseModel):
    engine: Literal['google_flights'] = 'google_flights'
    hl: Literal['en'] = 'en'  
    gl: Literal['sg'] = 'sg' 
    departure_id: str = Field(default='SIN', description="Return the IATA airport code of the country. " \
                                                         "If the user doesn't mention where they're flying from, use 'SIN'.")
    arrival_id: str = Field(description='Return the IATA airport code of the country')
    currency: Literal['SGD'] = 'SGD'
    type: Literal[1, 2] = Field(default=1,description=(
                                            "Determine the flight type: "
                                            "1 = Round trip, 2 = One way. "
                                            "Follow these rules strictly: "
                                            "1. If the user provides both an outbound date and a return date, "
                                            "classify as 1 (round trip), even if they do not explicitly mention "
                                            "'return' or 'round trip'. "
                                            "2. If the user provides only one travel date without mentioning "
                                            "a return date, classify as 2 (one way). "
                                            "3. If the user explicitly says 'one way', 'single trip', or "
                                            "mentions booking the return later, classify as 2 (one way). "
                                            "4. If the user explicitly requests a round trip, classify as "
                                            "1 (round trip)."
                                        ))
    outbound_date: str = Field(description="Departure date in YYYY-MM-DD format, e.g. 2026-12-01")
    return_date: Optional[str] = Field(default=None, description="Return date in YYYY-MM-DD format")
    travel_class: Literal[1, 2, 3, 4] = Field(default=1, description="1 = economy, 2 = premium economy, 3 = business, 4 = first. Use 1 if the user doesn't say.")
    stops : Literal[1] = 1
    
    deep_search : bool =  True
    no_cache: bool = True
     
    # exclude_airlines : Optional[List[str]] = Field(default=None, description="Airlines to exclude, as 2-character IATA codes. "
    #                                                                          "Example: 'avoid Scotts and AirAsia' -> ['TR', 'AK']. "
    #                                                                          "Leave null if the user didn't ask to exclude any.")
    
    # include_airlines : Optional[List[str]] = Field(default=None, description="Only show these airlines, as 2-character IATA codes. "
    #                                                                          "Example: 'only Singapore Airlines' -> ['SQ']. "
    #                                                                          "Leave null if the user has no airline preference."),

        
    #multi_city_json: Dict = Field(default_factory=dict)
    
    adults : int 
    children : Optional[int] = Field(default= 0, description='Number of children aged 2 to 11. Leave 0 if none.')
    infants_in_seat: Optional[int] = Field(default= 0, description='Number of infants under age 2 who will have their own seat. Leave 0 if none.')
    # infants_on_lap : int = 0
    
    outbound_times:Optional[str] = Field(default=None, description=("Departure time window as 'start_hour,end_hour' in 24-hour clock, whole hours only, "
                                                                      "no spaces, no colons. Example: 2 am to 6 am -> '2,6'; 11 am to 7 pm -> '11,19'. "
                                                                      "Leave null if the user gave no time preference."))
    
    return_times: Optional[str] = Field(default=None, description=("Return flight departure time window as 'start_hour,end_hour' in 24-hour clock, "
                                                                     "whole hours only, no spaces, no colons. Example: 4 pm to midnight -> '16,23'. "
                                                                     "Leave null if the user gave no time preference."))
    # max_price : Optional[int] = None 
    # max_duration : Optional[int] = None 

class AirlineNames(BaseModel):
    names: str = Field(description="Full airline names for the given 2-letter IATA codes, in the same order, e.g. ['Singapore Airlines', 'Garuda Indonesia']")