from datetime import datetime

def get_best_flight(results, n = 5):

    
    best_fligts = results.get('best_flights', [])
    other_flights = results.get('other_flights', [])
   
    all_flights = best_fligts + other_flights 

    if not all_flights:
        return {"error": "No flights found", "search_parameters": results.get('search_parameters')}
    
    cheapest = sorted(all_flights, key=lambda x: x.get("price", float("inf")))[:n]

    #lowest_flight = min(all_flights, key = lambda x:x.get('price', float('inf')))
  
    return {"Total_Flight": cheapest}

def summary_flight(results):
    summary = []

    for i, result in enumerate(results['Total_Flight']):
    
        price = result.get('price')
        if price is None:
            continue
        flights = result['flights']

        departure_airport = flights[0]['departure_airport']['id']
        departure_time = flights[0]['departure_airport']['time']
        arrival_airport = flights[0]['arrival_airport']['id']
        arrival_time = flights[0]['arrival_airport']['time']

        flight_number = flights[0]['flight_number']
        airline = flights[0]['airline']

        summary.append({
                        "price": price, 
                        "airline": airline, 
                        'flight_number':flight_number,
                        "departure_airport": departure_airport,
                        "departure_time": departure_time,
                        "arrival_airport": arrival_airport,
                        "arrival_time": arrival_time
                    })
    return summary

def fmt_leg(f):
    departure = f[0]['departure_airport']
    arrival = f[0]['arrival_airport']

    dep = datetime.strptime(departure['time'], "%Y-%m-%d %H:%M")
    arr = datetime.strptime(arrival['time'], "%Y-%m-%d %H:%M")
    return (
        f"{f[0]['airline']} {f[0]['flight_number']}\n"
        f"   {departure['name']} {dep:%a %d %b, %H:%M} → "
        f"{arrival['name']} {arr:%a %d %b, %H:%M}"
    )

def option_lines(o):
    """Two phone-friendly lines for one flight (no number)."""
    dep, arr = o['departure_time'], o['arrival_time']          
    plus = ' (+1)' if arr[:10] != dep[:10] else ''         
    return (f"{o['airline']} · ${o['price']}\n"
            f"🛫 {o['departure_airport']} {dep[11:16]} → "
            f"🛬 {o['arrival_airport']} {arr[11:16]}{plus}")

def numbered(i, o):
    return f"{i}\ufe0f\u20e3 {option_lines(o)}" 

from datetime import datetime

def _dt(s):                                   # "2027-02-04 09:20"
    return datetime.strptime(s, "%Y-%m-%d %H:%M")

def leg_block(title, icon, segments):
    first, last = segments[0], segments[-1]
    dep, arr = first['departure_airport'], last['arrival_airport']
    d, a = _dt(dep['time']), _dt(arr['time'])
    days = (a.date() - d.date()).days
    plus = f" (+{days})" if days > 0 else ""
    stops = len(segments) - 1
    stop_text = "direct" if stops == 0 else f"{stops} stop{'s' if stops > 1 else ''}"
    airlines = " + ".join(dict.fromkeys(
        f"{s['airline']} {s['flight_number']}" for s in segments))
    return (
        f"{icon} {title} · {d.strftime('%a %d %b')}\n"
        f"{airlines}\n"
        f"🛫 {dep['id']} {d.strftime('%H:%M')} → 🛬 {arr['id']} {a.strftime('%H:%M')}{plus} · {stop_text}"
    )

def money(x, cur):
    return f"{cur} {x:,.0f}" if isinstance(x, (int, float)) else "n/a"


