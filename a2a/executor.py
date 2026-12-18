import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   
sys.path.append(str(ROOT))

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from build_graph.build_graph_flight import graph
from langgraph.types import Command
from langchain.messages import AIMessage

def cli_ask(question, options):
    print("\nAI:", question)
    for i, o in enumerate(options, 1):
        print(f"  {i}. {o}")
    if options:
        print("(Reply with a number, or type your own answer)")
    return input("User: ")



class Flight_executor(AgentExecutor):

  
    async def execute(self, context:RequestContext, event_queue: EventQueue):

        """
        Get user Input 
        """

        query = context.get_user_input()
        config = {'configurable': {'thread_id': context.context_id}}

        """
        Check the state if there is any interruption
        """

        state = await graph.aget_state(config)
        seen = {v.id for v in state.values.get("messages", [])}

        if state.next:
            graph_input = Command(resume=query)
        else:
            graph_input = {'messages': [{'role': 'user', "content": query}]}

        response = await graph.ainvoke(graph_input, config)

        """
        Display latest AI messages by the lastest chat ID
        """

        reply = [str(m.content) for m in response['messages']
         if m.id not in seen and isinstance(m, AIMessage) and m.content]

        """
        Check if there is interrupt and display the prompt
        """

        interrupt = response.get('__interrupt__')
        if interrupt:
            reply.append(str(interrupt[0].value))

        replies = '\n\n'.join(reply) or 'Done.'

        """
        Send the replies
        """

        await event_queue.enqueue_event(new_text_message(replies))

    async def cancel(self, context:RequestContext, event_queue: EventQueue):
        raise NotImplemented("canncel not supported")