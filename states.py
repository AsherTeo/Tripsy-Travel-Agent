from langgraph.graph import MessagesState
from pydantic import BaseModel, Field
from typing import Literal, Optional, List
from flight.model import FlightParams
from itinerary.model import ItineraryParams 

class TravelState(MessagesState):
    check_tools: str

    flight_params: FlightParams | None

    flight_outbound_results: dict
    flight_outbound_picked:List| None
    flight_outbound_params: dict| None 

    flight_return_results: dict
    flight_return_picked:List| None
    flight_return_params: dict| None 
    flight_failure_diagnosis: str 
    
    booking_results: dict
    book_anot: str
    try_again : str

class ItineraryState(MessagesState):
    itinerary_params = ItineraryParams | None