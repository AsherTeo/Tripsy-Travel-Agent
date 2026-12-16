from uuid import uuid4
from build_graph.build_graph_flight import graph
from langgraph.types import Command
from dotenv import load_dotenv
from tools.tool import set_ask_callback
import os
load_dotenv(override=True)

def cli_ask(question, options):
    print("\nAI:", question)
    for i, o in enumerate(options, 1):
        print(f"  {i}. {o}")
    if options:
        print("(Reply with a number, or type your own answer)")
    return input("User: ")


set_ask_callback(cli_ask) 
config = {'configurable': {'thread_id': str(uuid4())}}
shown = 0

while True:
    question = input("Users: ")
    if question == 'exit':
        break
    response = graph.invoke({'messages':[{'role': 'user', 'content': question}]}, config)

    while '__interrupt__' in response:
        for m in response['messages'][shown:]:
            if m.type == 'ai':
                print("AI:", m.content, "\n\n")

        shown = len(response['messages'])
        print("AI:", response['__interrupt__'][0].value, "\n\n")
        answer = input('User: ')
        response = graph.invoke(Command(resume=answer), config)

    for m in response['messages'][shown:]:
        if m.type == 'ai':
            print("AI:", m.content, "\n\n")

    shown = len(response['messages'])