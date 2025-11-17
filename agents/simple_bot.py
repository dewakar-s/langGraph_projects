
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from typing import List
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END

load_dotenv()

API_KEY = os.environ.get("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.environ.get("ENDPOINT_URL") 
DEPLOYMENT = os.environ.get("DEPLOYMENT_NAME") 
API_VERSION = "2025-03-01-preview"

class simple_bot(BaseModel):

    message:List[HumanMessage]


llm= AzureChatOpenAI(
    azure_deployment=DEPLOYMENT,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=API_VERSION,
    api_key= API_KEY,
    temperature=0.8,
)
def process(state:simple_bot) -> simple_bot:
   response = llm.invoke(state.message)
   print(f"\nAI: {response.content}")

   return state

graph = StateGraph(simple_bot)
graph.add_node("process",process)
graph.add_edge(START,"process")
graph.add_edge("process",END)

agent = graph.compile()

while True:

    user_input = input("ENTER :")
    
    if user_input.lower() == "exit":
        print("Exiting chat...")
        break # Exit the loop immediately
    
    
    initial_state = {"message": [HumanMessage(content=user_input)]}
    agent.invoke(initial_state)