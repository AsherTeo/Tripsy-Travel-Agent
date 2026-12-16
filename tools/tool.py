from langchain.tools import tool
from langgraph.types import interrupt
from pydantic import BaseModel, Field
from typing import List, Optional

class ClarifyInput(BaseModel):
    question : str = Field(description= 'Short, specific question for the user about the missing or ambiguous flight info.' 
                                        'Check the airport IATA is valid if not ask the user for options'
                                        'Do not ask user what they going to do during the trip')
    
    options: Optional[List[str]] = Field(description= 'Up to 3 clear options plus others as the last one. ' \
                                                      'If the user only gave a country, list its popular airports.'
                                                      'Leave null for open questions like dates.')


_ask = None                      

def set_ask_callback(fn):
    global _ask
    _ask = fn                    

def ask(question, options=None):
    if _ask is None:
        raise RuntimeError("Call set_ask_callback() in main.py first")
    return str(_ask(question, options or [])).strip()

@tool(args_schema=ClarifyInput)
def clarify(question: str, options: Optional[List[str]]):
    """Ask the user to clarify missing or ambiguous information"""

    options = (options or [])[:4]

    answer = ask(question, options)          

    if options and answer.isdigit() and 1 <= int(answer) <= len(options):
        return options[int(answer) - 1]

    return answer

















































# class ClarifyInput(BaseModel):
#     question: str = Field(description= 'Short, specific question for the user about the missing or ambiguous trip info.')
#     choices : List[str] = Field(default= None, description= 'Up to 4 options, only if there are clear ones (e.g. cabin class). Leave null for open questions like dates.')

# @tool(args_schema= ClarifyInput)
# def clarify(question: str, choices: list[str]):
#     """Ask the user a question when required trip info is missing or ambiguous."""

#     prompt = question 
#     if choices: 
#         prompt += "\n" + "\n".join(f"{i}) {c}" for i, c in enumerate(choices[:4], 1))
#     answer = interrupt(prompt)
#     return answer
