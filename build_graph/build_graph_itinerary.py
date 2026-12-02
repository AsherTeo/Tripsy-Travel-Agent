from langgraph.graph import StateGraph, START, END 
from langgraph.checkpoint.memory import InMemorySaver
from states import ItineraryState
from itinerary.itinerary_nodes import *

builder = StateGraph(ItineraryState)
builder.add_node('itineary_parser',itineary_parser)







##################################################### Connect Nodes #######################################################

builder.add_edge(START, 'itineary_parser')
builder.add_edge('itineary_parser', END)

graph = builder.compile(checkpointer=InMemorySaver())