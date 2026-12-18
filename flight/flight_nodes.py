from states import TravelState
from langgraph.types import interrupt
from langchain.messages import SystemMessage, HumanMessage, ToolMessage, AIMessage
from model_llm import load_llm
from flight.model import FlightParams
import serpapi
import os 
from function import *
import json 
from google_booking import generate_booking_url
from tools.tool import clarify
import time 
import re 
from datetime import date

llm = load_llm()
api_key = os.getenv("SERP_API_KEY")
client = serpapi.Client(api_key=api_key)



# def flight_parser(state:TravelState):
#     print('<<<< flight_parser')
#     llm_flight_params = llm.with_structured_output(FlightParams)
#     response = llm_flight_params.invoke(state['messages'])
#     print("This the paras", response.model_dump())
#     return {'flight_params': response.model_dump()}

SYSTEM = """
You are a flight booking assistant. Today is {today}.

Your job is to collect all required flight information
before calling FlightParams.

REQUIRED INFORMATION!!!:
1. Departure airport / city
2. Destination airport / city
3. Departure date (including year)
4. Trip type (one-way or round-trip)
5. Return date (only for round-trip)
6. Number of adults
7. Cabin class

CONVERSATION RULES:

1. If any required information is missing or ambiguous,
   you MUST call the clarify tool.

2. Ask exactly ONE question per clarify call.

3. Never combine multiple questions into one call.

4. Wait for the user's answer before asking another question.

5. After receiving an answer, check the conversation
   history for information already provided.

6. Do not ask for information that has already been provided.

7. Validate dates and years. If the year is missing,
   clarify the year.

8. Confirm the departure and destination airports
   using their IATA codes when necessary.

9. Once all required information is collected,
   call FlightParams.

10. Do not respond with normal text when you need
    to ask a clarification question. Use clarify.

ERROR HANDLING:

11. If an error diagnosis or correction recommendation
    is provided in the conversation history, analyse it
    before proceeding.

12. If the IATA code is invalid or ambiguous,
    use clarify to ask the user to confirm the correct airport.

13. If no flights are available,
    use clarify to ask the user which search parameter
    they would like to change.

14. If a parameter is incorrect or invalid,
    identify the affected parameter and use clarify
    to obtain the corrected value.

14a. Do not recommend no-op choice. 
    If the date is out of range only offer actionable options 
    such as a valid date or change route. 
    Never ask user to wait the date/notification.

15. Preserve all existing valid flight parameters.
    Do not ask the user to repeat previously provided
    information.

16. After receiving the corrected information,
    call FlightParams with the updated parameters.
"""

def check_query(state:TravelState):
    print('<<<< check query')
    llm_bind = llm.bind_tools([clarify, FlightParams])
    message = [SystemMessage(SYSTEM.format(today=date.today().isoformat()))] + list(state['messages'])

    ai = llm_bind.invoke(message)
    print('TOOL CALLS:', ai.tool_calls) 

    if not ai.tool_calls:
        return {'messages': [ai], 'check_tools': 'end'}
    
    call = ai.tool_calls[0]
    if call['name'] == 'clarify':
        return {'messages':[ai], 'check_tools': 'tools'}
    return {'messages':[ai],  'check_tools': 'parser'}

def router(state:TravelState):
    if not state['check_tools']:
        return 'End'
    return 'tools' if state['check_tools'] == 'tools' else 'parser'

def clarify_node(state:TravelState):
    print('<<<<< clarify')
    call = state['messages'][-1].tool_calls[0] 
    answer = clarify.invoke(call['args'])
    return{'messages': ToolMessage(content=str(answer), tool_call_id=call['id'])}

def flight_parser(state: TravelState):
    print('<<<< flight_parser')
    call = state['messages'][-1].tool_calls[0]

    try:
        params = FlightParams(**call['args']).model_dump()
    except Exception as e:
        return {'messages': ToolMessage(f'Invalid params: {e}. Fix and call FlightParams again.', tool_call_id=call['id']),
                'flight_params': None}

    print('This the paras', params)
    return {'messages': [ToolMessage(content='Flight parameters saved',tool_call_id=call['id'])],
            'flight_params': params}

def outbound_flight_api(state:TravelState):
    print('<<<< outbound_flight_api')
    params = state['flight_params']
    error_msg, error_msg_rm_api = None, None 

    for attempt in range(3):
        try:
            results = client.search(params)
            best = get_best_flight(results)
            if best and 'error' not in best and best.get('Total_Flight'):
                break 
            details = best.get('error') if isinstance(best, dict) and best.get('error') else "No flights available"
        except Exception as e:
            best = None
            details = re.sub(r'api_key=[^&\s]+', 'api_key=REDACTED', str(e))
        
        prompt = f"""
                    You are a flight search failure analyser for a travel agent.
        
                    Analyse why the flight search failed.
        
                    Today's date: {date.today()}

                    Flight parameter : {state['flight_params']}

                    Flight search information:
                    {details}
        
                    Check the following:
        
                    1. OUTBOUND DATE
                    Calculate the number of days between today's date and outbound_date.
                    If outbound_date is more than 300 days ahead of today, include this as a possible problem.
                            
                    2. AIRPORT VALIDITY
                    Check whether departure_id and arrival_id appear to be valid IATA airport codes.

                    3. RETURN DATE
                    If a return date exists, check whether it is afterthe outbound date.
                    If there is no return date, treat it as a one-way flight.
        
                    4. API FAILURE
                    - Determine whether the failure appears to be caused byinvalid parameters, no available flights, or an API issue.
        
                    RESPONSE RULES:
                    Do not recommend stops.
                    Explain the possible reason in simple and concise language LESS THAN 30 words.

                    """
        
        reason_for_failure = llm.invoke(prompt)

        print(f"Outbound attempt {attempt + 1} failed: {reason_for_failure.content}")
        time.sleep(2 * (attempt + 1)) 
        
    if not best or 'error' in best or not best.get('Total_Flight'):
        details = (error_msg_rm_api or (best.get('error') if isinstance(best, dict) else "No flights available"))

        
        return {
            'flight_outbound_results': None,
            'flight_failure_diagnosis': reason_for_failure.content
        }
        # with open('output.json', 'w') as file:
        #     json.dump(best, file, indent=4)
    
    return {'flight_outbound_results': best} 

def autofix_error(state:TravelState):
    print('<<<< autofix')
    error = state['flight_failure_diagnosis']
    param = state['flight_params'] 

    prompt = f"""
             You are a flight-search error diagnosis and correction agent.
             Existing flight parameters:
             {param}

             Flight search failure:
             {error}

             Analyse the failure and determine how to resolve it.

             Your responsibilities:

             1. Identify the root cause of the failure.

             2. Recommend the appropriate next step:

            - Invalid or ambiguous IATA code:
                Use clarify to ask the user to confirm or select
                the correct airport.
            - No flights available:
               Recommend asking the user whether they want to
               change their dates or destination.
            - Parameter-related error:
                Identify the incorrect parameter and recommend
                what information needs correction.

             """
    return {'messages': prompt,
            'flight_failure_diagnosis': None}

def got_flight(state:TravelState):  
    print('<<<< got_flight')
    result = state['flight_outbound_results']
    if not result:
        return 'no result'
    return 'got result'

def select_onbound_flight_options(state:TravelState):
    print('<<<< select_onbound_flight_options')
    print('RESULTS:', repr(state.get('flight_outbound_results'))[:500])
    if not state.get('flight_outbound_results'):
        return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}

    """
    Summary the flight and append into a list 
    """
    currency = state['flight_params']['currency']
    options = summary_flight(state['flight_outbound_results'], currency)
    if not options:
        return {'messages': [{'role': 'assistant', 'content': "No flights found."}]}
    options_list = [numbered(i, o) for i, o in enumerate(options, 1)]

    # for i, o in enumerate(options, 1):
    #     text = f" {i}) ${o['price']} | {o['airline']} | {o['departure_airport']} | {o['departure_time']} → {o['arrival_airport']} {o['arrival_time']}"  
    #     options_list.append(text)

    """
    Append the options into the prompt for interrupt
    """
    n = len(options)
    date = datetime.strptime(state['flight_params']['outbound_date'], '%Y-%m-%d').strftime('%d %b %Y')
    #texts = f"Flights on {date}, please select one:\n" + "\n".join(options_list)
    prompt = (f"✈️ Outbound flights · {date}\n\n"
              + "\n\n".join(options_list)
              + f"\n\nReply with a number (1-{n})")
    valid = [str(i) for i in range(1, n + 1)]

    answer = interrupt(prompt)

    while str(answer).strip() not in valid:
        answer = interrupt(f'Please enter a number from 1 to {n}')

    choice = int(answer)
  
    return {
        'messages': [{'role': 'assistant', 'content': f'Outbound flight confirmed: {options_list[choice - 1]}'}],
        'flight_outbound_picked': state['flight_outbound_results']['Total_Flight'][choice - 1],
        'flight_outbound_params': options_list[choice - 1]
    }
    

############################################################## Return ############################################################

def got_return(state:TravelState):
    params = state['flight_params']

    trip_type = params['type'] if isinstance(params, dict) else params.type 

    if trip_type == 1:
        return 'yes'
    return 'no'

"""
If round trip is yes: 
"""

def return_flight_api(state:TravelState):
    print('<<<< return_flight_api')
    """
    Add departure_token into the flight parameter
    """

    outbound_infor = state['flight_outbound_picked']
    departure_token = outbound_infor['departure_token'] if isinstance(outbound_infor, dict) else outbound_infor.departure_token

    params = state['flight_params']
    params['departure_token'] = departure_token
    print('return params:',params)

    for attempt in range(7):
        try:
            results = client.search(params)
            best = get_best_flight(results)
            if best and 'error' not in best and best.get('Total_Flight'):
                break 
            details = best.get('error') if isinstance(best, dict) and best.get('error') else "No flights available"
        except Exception as e:
            best = None
            details = re.sub(r'api_key=[^&\s]+', 'api_key=REDACTED', str(e))

        print(f"Return attempt {attempt + 1} failed: {details}")
        time.sleep(2 * (attempt + 1)) 


    if not best or 'error' in best or not best.get('Total_Flight'):
        details = (best.get('error') if isinstance(best, dict) else "No flights available")
        return {
            'flight_return_results': None,
            'messages': [{'role':'assistant', 'content': f"Sorry, I couldn't find flights. Error: {details}"}]
        } 
    
    return {'flight_return_results': best} 
    
def select_return_flight_options(state:TravelState):
    print('<<<< select_return_flight_options')
    if not state.get('flight_return_results'):
        return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}
    
    """
    Summary the flight and append into a list 
    """
    currency = state['flight_params']['currency']
    options = summary_flight(state['flight_return_results'], currency)
    if not options:
        print(state['flight_return_results'])  # see what's actually in there
        return {'messages': [{'role': 'assistant', 'content': "No return flights found, try different dates."}]}
    options_list = [numbered(i, o) for i, o in enumerate(options, 1)]

    """
    Append the options into the prompt for interrupt
    """
    n = len(options)
    date = datetime.strptime(state['flight_params']['return_date'], '%Y-%m-%d').strftime('%d %b %Y')
    prompt = (f"✈️ Return flights · {date}\n\n"
              + "\n\n".join(options_list)
              + f"\n\nReply with a number (1-{n})")
    
    valid = [str(i) for i in range(1, n + 1)]

    answer = interrupt(prompt)

    while str(answer).strip() not in valid:
        answer = interrupt(f'Please enter a number from 1 to {n}')

    choice = int(answer)
    
    return {
        'messages': [{'role': 'assistant', 'content': f'Return flight confirmed: {options_list[choice - 1]}'}],
        'flight_return_picked': state['flight_return_results']['Total_Flight'][choice - 1],
        'flight_return_params': options_list[choice - 1]
    }
    

import traceback

def website_api(state:TravelState):
    print('<<<< website_api')
    if not state.get('flight_params'):
        return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}
    
    params = state['flight_params']
    currency = params['currency']

    if params['type'] == 1:
        if not state.get('flight_return_picked'):
            return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}
        
        return_infor = state['flight_return_picked']
        booking_token = return_infor['booking_token'] if isinstance(return_infor, dict) else return_infor.booking_token

    else:
        if not state.get('flight_outbound_picked'):
            return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}
        
        outbound_infor = state['flight_outbound_picked']
        booking_token = outbound_infor['booking_token'] if isinstance(outbound_infor, dict) else outbound_infor.booking_token

    params['booking_token'] = booking_token

    try:
        results = client.search(params)
        booking_options = summary_booking_options(results, currency)
       
    except Exception as e:
        #traceback.print_exc()
        booking_options = f"Booking search failed: {e}"
    print('booking options', booking_options)

    return{
        'booking_results':booking_options,
    }

def website_options(state:TravelState):
    print('<<<< website_options')
    if not state.get('booking_results'):
        return {'messages': [{'role': 'assistant', 'content': "No flights found, try different dates."}]}
    
    """
    Summary the flight and append into a list 
    """
    options = state.get('booking_results')
    if not options:
        return {'book_anot': 'n'}
    options_list = [numbered2(i, o) for i, o in enumerate(options, 1)]

    """
    Append the options into the prompt for interrupt
    """
    summary = summary_chosen_flight(state)
    prompt = (
            f"{summary}\n\n"
            f"{'─' * 28}\n"
            "🌐 Available booking websites\n"
            f"{'─' * 28}\n\n"
            + "\n\n".join(options_list)
            + f"\n\n{'─' * 28}\n"
            "What would you like to do?\n\n"
            " [y] Finish, I'm happy with these options\n"
            " [n] I want more options"

    )
    
    valid = ['y', 'n']

    answer = interrupt(prompt)

    while str(answer).strip() not in valid:
        answer = interrupt("Please reply with y or n only.")

    return {
        #'messages': [{'role': 'assistant', 'content': f'Return website confirmed: {options_list[choice - 1]}'}],
        #'flight_return_picked': state['flight_return_results']['Total_Flight'][choice - 1],
        'book_anot': answer
    }

def book_no(state:TravelState):
    print('<<<< book_no')
    if not state['book_anot']:
        return {'messages':[{'role':'assistant', 'content': 'There is no result'}]}
    
    book_anot = state['book_anot']
    
    if book_anot == 'y':
        return 'yes'
    return 'no'

def google_flight_result(state:TravelState):
    print('<<<< google_flight_result')
    
    parms = state['flight_params']
    adult = parms['adults']
    travel_class = parms['travel_class']
    types = parms['type']
    children = parms['children']
    infants = parms['infants_in_seat']

    outbound_pick = state['flight_outbound_picked']
    out = outbound_pick['flights'][0]['flight_number']
    outbound = {
            "date": parms['outbound_date'],
            "origin": parms['departure_id'],
            "destination": parms['arrival_id'],
            "airline": out.split(' ')[0],
            "flight_number": out.split(' ')[1],
        }  
    
    if parms['type'] == 2:
        
        url = generate_booking_url(adult, travel_class, types, children, infants, outbound, returning = None )
        google_flight = google_url(url)
        prompt = (
            "No problem, here's another way to book 👇\n\n"
            f"🛫 {out} · {parms['departure_id']} → {parms['arrival_id']} · {parms['outbound_date']}\n"
            f"🔗 [Compare booking options]({google_flight})\n\n"
            "Prices may differ slightly from what's shown above."
        )
        return {'messages': [{'role': 'assistant', 'content': prompt}]}
        
    else: 
        
        return_pick = state['flight_return_picked']
        ret = return_pick['flights'][0]['flight_number']

        returning = {
            "date": parms['return_date'],
            "origin": parms['arrival_id'],
            "destination": parms['departure_id'],
            "airline": ret.split(' ')[0],
            "flight_number": ret.split(' ')[1],
                
        } 

        
        url = generate_booking_url(adult, travel_class, types, children, infants, outbound, returning)
        google_flight = google_url(url)
        prompt = (
            "No problem, here's another way to book 👇\n\n"
            f"🛫 {out} · {parms['departure_id']} → {parms['arrival_id']} · {parms['outbound_date']}\n"
            f"🛬 {ret} · {parms['arrival_id']} → {parms['departure_id']} · {parms['return_date']}\n\n"
            f"🔗 [Compare booking options]({google_flight})\n\n"
            "Prices may differ slightly from what's shown above."
        )
        return {'messages': [{'role': 'assistant', 'content': prompt}]}

def flight_end(state:TravelState):

    prompt = "Thanks for using Tripsy! Hope you have an amazing trip. See you next time! ✈️"

    return{
        "messages": [{'role': 'assistant', 'content': prompt}],
        'flight_params': None,
        "flight_outbound_results": None,
        "flight_outbound_picked": None,
        "flight_outbound_params": None,
    }