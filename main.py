from uuid import uuid4
from build_graph.build_graph_flight import graph
from langgraph.types import Command
from dotenv import load_dotenv
import os
load_dotenv(override=True)

config = {'configurable': {'thread_id': str(uuid4())}}
shown = 0

while True:
    question = input("Users: ")
    if question == 'exit':
        break
    response = graph.invoke({'messages':[{'role': 'user', 'content': question}]}, config)

    while '__interrupt__' in response:
        for m in response['messages'][shown:]:
            if m.type == 'ai' and m.content != '':
                print("AI:", m.content, "\n\n")

        shown = len(response['messages'])
        print("AI:", response['__interrupt__'][0].value, "\n")
        answer = input('User: ')
        response = graph.invoke(Command(resume=answer), config)

    for m in response['messages'][shown:]:
        if m.type == 'ai':
            print("AI:", m.content, "\n\n")

    shown = len(response['messages'])