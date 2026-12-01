import asyncio
import uuid
import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_message_text
from a2a.types import Message, Part, Role, SendMessageRequest

BASE_URL = 'http://127.0.0.1:8000'

async def main():
    timeout = httpx.Timeout(120.0, connect=10.0)

    async with httpx.AsyncClient(timeout=timeout) as http:
        card = await A2ACardResolver(http, BASE_URL).get_agent_card()
        print("Connected to:", card.name)

        client = await create_client(
            card,
            client_config=ClientConfig(streaming=False, httpx_client=http),
        )
        context_id = str(uuid.uuid4())

        try:
            while True:
                text = await asyncio.to_thread(input, "You: ")
                if text.strip().lower() in ("exit", "quit"):
                    break
                if not text.strip():
                    continue

                msg = Message(
                    role=Role.ROLE_USER,
                    message_id=str(uuid.uuid4()),
                    context_id=context_id,
                    parts=[Part(text=text)],
                )

                async for event in client.send_message(SendMessageRequest(message=msg)):
                    if event.HasField("message"):
                        print("Agent:", get_message_text(event.message))
        finally:
            await client.close()

asyncio.run(main())