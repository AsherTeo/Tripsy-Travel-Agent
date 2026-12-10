from datetime import datetime
import httpx 
import asyncio
import re
import html

def get_best_flight(results, n = 5):

    
    best_fligts = results.get('best_flights', [])
    other_flights = results.get('other_flights', [])
   
    all_flights = best_fligts + other_flights 

    if not all_flights:
        return {"error": "No flights found", "search_parameters": results.get('search_parameters')}
    
    cheapest = sorted(all_flights, key=lambda x: x.get("price", float("inf")))[:n]

    #lowest_flight = min(all_flights, key = lambda x:x.get('price', float('inf')))
  
    return {"Total_Flight": cheapest}

def get_url(booking_req):
    if not booking_req:
        return None
    
    google_url = booking_req.get('url')
    post_data = booking_req.get('post_data')[2:] # Remove 'u='

    with httpx.Client(follow_redirects=False, timeout=20) as c:
        r = c.post(
            google_url,
            data={"u": post_data},
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                "AppleWebKit/537.36 (KHTML, like Gecko) " 
                                "Chrome/126.0 Safari/537.36"),
                "Referer": "https://www.google.com/travel/flights",
            },
        )

        loc = r.headers.get("location")
        if r.status_code in (301, 302, 303, 307, 308) and loc:
            return loc
    
        if r.status_code == 200 and "text/html" in r.headers.get("content-type", ""):
    
            m = re.search(r"url='(.*?)'", r.text, re.I)
            if m:
                return html.unescape(m.group(1))
            return None

        return None

def summary_booking_options(results, currency):
    summary = []

    for i, option in enumerate(results.get('booking_options', [])):
        together = option.get('together') or {}
        price = together.get('price') or "N/A"

        if option.get('separate_tickets'):
            depart = option.get('departing') or {}
            returning = option.get('returning') or {}

            depart_url = get_url(depart.get('booking_request')) 
            return_url = get_url(returning.get('booking_request')) 

            if depart_url and return_url:
                summary.append({
                    'type':'separate',
                    'currency': currency,
                    'total_price': price,
                    'departing': {
                        'book_with': depart.get('book_with'),
                        'price':depart.get('price'),
                        'url': depart_url},
                    'returning':{
                        'book_with': returning.get('book_with'),
                        'price':returning.get('price'),
                        'url': return_url},
                    })
                    
        else:
            url = get_url(together.get('booking_request'))
            if url :
                summary.append({
                    'type':'together',
                    'currency': currency,
                    'total_price': price,
                    'book_with': together.get('book_with'),
                    'url': url
                })
    return summary

def hour_min(minutes):
    h , min = minutes //60 , minutes % 60 
    return f'{h}hr {min}min'

def summary_flight(results, currency):
    summary = []
    flights = (results.get('Total_Flight')) or {}
    if not flights:
        return []
    for i, result in enumerate(results['Total_Flight']):
        price = result.get('price')
        type = result.get('type')
        total_duration = result.get('total_duration')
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
                        "currency": currency,
                        "price": price, 
                        "type":type, 
                        'total_duration':hour_min(total_duration),
                        "airline": airline, 
                        'flight_number':flight_number,
                        "departure_airport": departure_airport,
                        "departure_time": departure_time,
                        "arrival_airport": arrival_airport,
                        "arrival_time": arrival_time
                    })
    return summary

def option_lines(o):
    dep, arr = o['departure_time'], o['arrival_time']          
    plus = ' (+1)' if arr[:10] != dep[:10] else ''         
    return (f"{o['airline']} ({o['flight_number']}) · {o['currency']}{o['price']} · {o['total_duration']} \n"
            f"🛫 {o['departure_airport']} {dep[11:16]} → "
            f"🛬 {o['arrival_airport']} {arr[11:16]}{plus}")

def numbered(i, o):
    return f"{i}\ufe0f\u20e3 {option_lines(o)}" 

# def option_lines2(o):
#     if o['type'] == 'separate':
#         d, r = o['departing'], o['returning']
#         return (
#             f"Total: {o['currency']}{o['total_price']} (separate tickets)\n"
#             f"  Depart: {d['book_with']} · {o['currency']}{d['price']} · [Book]({d['url']})\n"
#             f"  Return: {r['book_with']} · {o['currency']}{r['price']} · [Book]({r['url']})"
#         )
#     return f"{o['book_with']} · {o['currency']}{o['total_price']} · [Book]({o['url']})"

def link(text, url):
    return f"\033]8;;{url}\033\\{text}\033]8;;\033\\"

def option_lines2(o):
    c = o['currency']
    if o['type'] == 'separate':
        d, r = o['departing'], o['returning']
        return (
            f"Total: {c} {o['total_price']} (separate tickets)\n"
            f"  Depart: {link(d['book_with'], d['url'])} · {c} {d['price']}\n"
            f"  Return: {link(r['book_with'], r['url'])} · {c} {r['price']}"
        )
    return f"{link(o['book_with'], o['url'])} · {c}{o['total_price']}"

def keycap(i):
    return "".join(f"{d}\ufe0f\u20e3" for d in str(i))

def numbered2(i, o):
    return f"{keycap(i)} {option_lines2(o)}"

def google_url(url):
    return link('google flight', url)

def summary_chosen_flight(state):
    out = state['flight_outbound_picked']
    cur = state['flight_params'].get('currency', '')

    if state['flight_params']['type'] == 2:                
        parts = [
            "✅ Trip confirmed",
            leg_block("Outbound", "🛫", out['flights']),
            f"💰 Total (one-way): {money(out.get('price'), cur)}",
        ]
    else:                                                    
        ret = state['flight_return_picked']
        parts = [
            "✅ Trip confirmed",
            leg_block("Outbound", "🛫", out['flights']),
            leg_block("Return", "🛬", ret['flights']),
            f"💰 Total (round trip): {money(ret.get('price'), cur)}",
        ]

    return "\n\n".join(parts)

from datetime import datetime

def _dt(s):                                  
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



