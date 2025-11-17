from typing import Annotated, Sequence
from langchain_core.messages import BaseMessage , SystemMessage , HumanMessage
from langchain_openai import AzureChatOpenAI
from pydantic import BaseModel
from langgraph.graph.message import add_messages
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode
from langgraph.graph import StateGraph , START, END
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.environ.get("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.environ.get("ENDPOINT_URL") 
DEPLOYMENT = os.environ.get("DEPLOYMENT_NAME") 
API_VERSION = "2025-03-01-preview"

llm = AzureChatOpenAI(
    azure_deployment=DEPLOYMENT,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=API_VERSION,
    api_key= API_KEY,
    temperature=0.8,
)

class react(BaseModel):
    messages : Annotated[Sequence[BaseMessage], add_messages]

@tool
def add(a: int, b: int) -> int:
    """this function adds two numbers"""
    return a + b

tools = [add]
model = llm.bind_tools(tools)

def model_call(state: react) -> react:
    system_prompt = SystemMessage(content="You are a helpful assistant. Use tools when math is needed.")
    response = model.invoke([system_prompt] + state.messages)
    return react(messages=state.messages + [response])  #

def should_continue(state: react):
    last_message = state.messages[-1]   
    if last_message.tool_calls:
        return "continue"
    return "end"

graph = StateGraph(react)

graph.add_node("model_node", model_call)
graph.add_node("tools_node", ToolNode(tools)) 

graph.add_edge(START, "model_node")
graph.add_conditional_edges(
   "model_node",
   should_continue,
   {"continue": "tools_node", "end": END}
)
graph.add_edge("tools_node", "model_node")

agent = graph.compile()



def print_stream(stream):
    for s in stream:
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print(message)
        else:
            message.pretty_print()

inputs = {"messages": [("user", "Add 40 + 12 and then multiply the result by 6. Also tell me a joke please.")]}
print_stream(agent.stream(inputs, stream_mode="values"))

