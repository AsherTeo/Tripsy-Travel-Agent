from langchain.chat_models import init_chat_model
from langchain_openrouter import ChatOpenRouter
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv(override=True)

# @lru_cache
# def load_llm():
#     return init_chat_model(model = 'openai:gpt-4o')

@lru_cache
def load_llm():
    return ChatOpenRouter(model="deepseek/deepseek-v4.1-flash-1017")