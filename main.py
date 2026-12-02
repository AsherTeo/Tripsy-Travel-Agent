from uuid import uuid4
from build_graph.build_graph_itinerary import graph
from langgraph.types import Command

config = {'configurable': {'thread_id': str(uuid4())}}
shown = 0

while True:
    question = input("Users: ")
    if question == 'exit':
        break 

    response = graph.invoke({'messages':[{'role': 'user', 'content': question}]}, config)

    print(response['messages'][-1].content)

# while True:
#     question = input("Users: ")
#     if question == 'exit':
#         break
#     response = graph.invoke({'messages':[{'role': 'user', 'content': question}]}, config)

#     while '__interrupt__' in response:
#         for m in response['messages'][shown:]:
#             if m.type == 'ai':
#                 print("AI:", m.content, "\n\n")

#         shown = len(response['messages'])
#         print("AI:", response['__interrupt__'][0].value, "\n\n")
#         answer = input('User: ')
#         response = graph.invoke(Command(resume=answer), config)

#     for m in response['messages'][shown:]:
#         if m.type == 'ai':
#             print("AI:", m.content, "\n\n")

#     shown = len(response['messages'])