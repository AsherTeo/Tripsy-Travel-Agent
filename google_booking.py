
import base64
from urllib.parse import urlencode

def varint(value):
    result = bytearray()

    while value > 127:
        result.append((value & 127) | 128)
        value >>= 7

    result.append(value)
    return bytes(result)


def encode_int(field, value):
    return varint(field << 3) + varint(value)


def encode_bytes(field, value):
    if isinstance(value, str):
        value = value.encode("utf-8")

    return (
        varint((field << 3) | 2)
        + varint(len(value))
        + value
    )


def encode_flight(date, origin, destination, airline="", flight_number="", ):
    details = b""
    details += encode_bytes(1, origin)
    details += encode_bytes(2, date)
    details += encode_bytes(3, destination)

    if airline:
        details += encode_bytes(5, airline)

    if flight_number:
        details += encode_bytes(6, flight_number)

    segment = b""
    segment += encode_bytes(2, date)
    segment += encode_bytes(4, details)

    
    departure = encode_int(1, 1) + encode_bytes(2, origin)
    segment += encode_bytes(13, departure)

    arrival = encode_int(1, 1) + encode_bytes(2, destination)
    segment += encode_bytes(14, arrival)

    return encode_bytes(3, segment)

def generate_tfu():
    state = b""

    state += encode_int(1, 0)
    state += encode_int(2, 0)
    state += encode_bytes(4, b"")

    data = encode_bytes(2, state)

    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def generate_booking_url(adult, travel_class, types, children, infants, outbound,returning,currency="SGD",language="en",country="sg"):
    data = b""

    # Outer protobuf fields observed in your example
    data += encode_int(1, 28)
    data += encode_int(2, 2)

    # Outbound and return flight segments
    data += encode_flight(**outbound)

    if returning :
        data += encode_flight(**returning)

    # Remaining settings copied from your example 
    
    data += encode_int(8, 1) * adult # 1 : adults, 2: Children, 3: Infants, 4: Infants on lap   
    if children:
        data += encode_int(8, 2) * children           
    if infants:
        data += encode_int(8, 3) * infants                                  
    #data += encode_int(8, 2) # 
    data += encode_int(9, travel_class) # 1 : Economy, 2: Premium Economy, 3: Business, 4: First 

    nested = encode_int(1, (1 << 64) - 1)
    data += encode_bytes(16, nested)

    data += encode_int(19, types) # 1: Round-way, 2: One-way

    # Base64 URL-safe encoding
    tfs = base64.urlsafe_b64encode(data).decode()
    tfs = tfs.rstrip("=")

    params = {
        "tfs": tfs,
        "tfu": generate_tfu(),
        "hl": language,
        "gl": country,
        "curr": currency
    }

    return (
        "https://www.google.com/travel/flights/booking?"
        + urlencode(params)
    )


# # =====================================
# # YOUR FLIGHTS
# # =====================================

# outbound = {
#     "date": "2027-02-24",
#     "origin": "SIN",
#     "destination": "EWR",
#     "airline": "SQ",
#     "flight_number": "22",
    
# }

# returning = {
#     "date": "2027-02-27",
#     "origin": "EWR",
#     "destination": "SIN",
#     "airline": "SQ",
#     "flight_number": "21",
# }





