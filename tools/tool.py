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
  
@tool(args_schema=ClarifyInput)
def clarify(question: str, options: Optional[List[str]]):
    """Ask the user to clarify missing or ambiguous information"""

    options = (options or [])[:4]
    prompt = question

    prompt += "\n" + "\n".join(f"{i}. {o}" for i, o in enumerate(options, 1))
    if options:
        prompt += f"\n (Reply with 1 to {len(options)}, or type your own answer)"

    answer = interrupt(prompt)          
    choice = str(answer).strip()

    if choice and choice.isdigit() and 1 <= int(choice) <= len(options):
        return options[int(choice) - 1]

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
