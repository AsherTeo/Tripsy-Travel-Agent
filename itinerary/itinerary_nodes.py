from states import ItineraryState
from itinerary.model import ItineraryParams
from model_llm import load_llm


llm = load_llm()

def itineary_parser(state:ItineraryState):
    itineary_llm = llm.with_structured_output(ItineraryParams)

    response = itineary_llm.invoke(state['messages'])

    print("this is itineray params", response)
    
    return {
        'itinerary_params' : response.model_dump()
    }
