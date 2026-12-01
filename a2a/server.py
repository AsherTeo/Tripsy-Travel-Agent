from a2a.server.request_handlers import DefaultRequestHandler
from a2a.types import AgentCard, AgentSkill, AgentCapabilities, AgentInterface
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
import uvicorn
from starlette.applications import Starlette
from executor import Flight_executor


"""
Create Agent Skills
"""

flight_agent_skill = AgentSkill(
    id = 'flight search',
    name = 'Flight Search',
    description= 'Searches flights from natural-language requests, asks the user to choose an option, and confirms it.',
    tags = 'travel, flight',
    examples= ['Find me flights from Singapore to Tokyo on 12 Dec to 14 Dec 2026']
)

"""
Create Agent Card
"""

flight_agent_card = AgentCard(
    name = 'Flight Agent',
    description= 'Searches flights between airports on given dates, asks the user to choose an option, and confirms it. Use for any flight request.',
    version= "1.0.0",
    supported_interfaces= [
        AgentInterface(
            url = "http://127.0.0.1:8000/",
            protocol_binding= "JSONRPC",
            protocol_version= "1.0"
        )
    ],
    capabilities= AgentCapabilities(
        streaming= False,
        push_notifications= False,
    ),
    default_input_modes= ['text/plain'],
    default_output_modes= ['text/plain'],
    skills = [flight_agent_skill]

)

"""
Create Handlers
"""

handler = DefaultRequestHandler(
    agent_executor= Flight_executor(),
    task_store= InMemoryTaskStore(),
    agent_card= flight_agent_card
)

"""
Routes and apps
"""

app = Starlette(
    routes= [
        *create_agent_card_routes(flight_agent_card),
        *create_jsonrpc_routes(handler, rpc_url='/')
    ]
)

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)