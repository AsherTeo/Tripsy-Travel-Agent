from dotenv import load_dotenv
from langsmith import Client
import os

load_dotenv(override=True)

client = Client(
    api_key=os.getenv("LANGSMITH_API_KEY"),
    api_url="https://apac.api.smith.langchain.com",
    workspace_id="YOUR_ACTUAL_WORKSPACE_UUID"
)

print(list(client.list_projects(limit=5)))