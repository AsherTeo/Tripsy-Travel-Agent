from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import InMemorySaver 
from states import TravelState
from flight.flight_nodes import *

builder = StateGraph(TravelState)
builder.add_node('flight_parser', flight_parser)
builder.add_node('outbound_flight_api', outbound_flight_api)
builder.add_node('select_onbound_flight_options', select_onbound_flight_options)
builder.add_node('retry_outbound_node', retry_outbound_node)
builder.add_node('update_outbound_node', update_outbound_node)

builder.add_node('return_flight_api', return_flight_api)
builder.add_node('select_return_flight_options', select_return_flight_options)
builder.add_node('website_api', website_api)
builder.add_node('website_options', website_options)
builder.add_node('google_flight_result', google_flight_result)
builder.add_node('flight_end', flight_end)

##################################################### Connect Nodes #######################################################

builder.add_edge(START, 'flight_parser')
builder.add_edge('flight_parser', 'outbound_flight_api')
builder.add_conditional_edges('outbound_flight_api', got_flight, {'got result':'select_onbound_flight_options', 'no result': 'retry_outbound_node'})
builder.add_conditional_edges('retry_outbound_node', yes_node, {'yes': 'update_outbound_node', 'no': 'flight_end'})
builder.add_edge('update_outbound_node', 'outbound_flight_api')


builder.add_conditional_edges('select_onbound_flight_options', got_return, {'yes': 'return_flight_api', 'no': 'website_api'})
builder.add_edge('return_flight_api', 'select_return_flight_options')
builder.add_edge('select_return_flight_options', 'website_api')
builder.add_edge('website_api', 'website_options')

builder.add_conditional_edges('website_options', book_no, {'yes': 'flight_end', 'no': 'google_flight_result'})

builder.add_edge('google_flight_result', 'flight_end')
builder.add_edge('flight_end', END)

graph = builder.compile(checkpointer=InMemorySaver())



