from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import InMemorySaver 
from states import TravelState
from flight.flight_nodes import *

builder = StateGraph(TravelState)
builder.add_node('check_query', check_query)
builder.add_node('clarify_node', clarify_node)
builder.add_node('flight_parser', flight_parser)
builder.add_node('outbound_flight_api', outbound_flight_api)
builder.add_node('select_onbound_flight_options', select_onbound_flight_options)
builder.add_node('autofix_error', autofix_error)

builder.add_node('return_flight_api', return_flight_api)
builder.add_node('select_return_flight_options', select_return_flight_options)
builder.add_node('website_api', website_api)
builder.add_node('website_options', website_options)
builder.add_node('google_flight_result', google_flight_result)
builder.add_node('flight_end', flight_end)

##################################################### Connect Nodes #######################################################

builder.add_edge(START, 'check_query')
builder.add_conditional_edges('check_query', router, {'tools': 'clarify_node', 'parser': 'flight_parser', 'end': END})
builder.add_edge('clarify_node', 'check_query')
builder.add_edge('flight_parser', 'outbound_flight_api')
builder.add_conditional_edges('outbound_flight_api', got_flight, {'got result':'select_onbound_flight_options', 'no result': 'autofix_error'})
builder.add_edge('autofix_error', 'check_query')

builder.add_conditional_edges('select_onbound_flight_options', got_return, {'yes': 'return_flight_api', 'no': 'website_api'})
builder.add_edge('return_flight_api', 'select_return_flight_options')
builder.add_edge('select_return_flight_options', 'website_api')
builder.add_edge('website_api', 'website_options')

builder.add_conditional_edges('website_options', book_no, {'yes': 'flight_end', 'no': 'google_flight_result'})

builder.add_edge('google_flight_result', 'flight_end')
builder.add_edge('flight_end', END)

graph = builder.compile(checkpointer=InMemorySaver())



