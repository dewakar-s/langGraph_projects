from langchain_openai import AzureChatOpenAI
import os 
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Annotated ,List
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph ,START,END
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from typing import List


load_dotenv()

API_KEY = os.environ.get("AZURE_OPENAI_KEY")
AZURE_ENDPOINT = os.environ.get("ENDPOINT_URL") 
DEPLOYMENT = os.environ.get("DEPLOYMENT_NAME") 
API_VERSION = "2025-03-01-preview"

llm= AzureChatOpenAI(
    azure_deployment=DEPLOYMENT,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=API_VERSION,
    api_key= API_KEY,
    temperature=0.8,
)

class simple_bot(BaseModel):
    message : Annotated[List[BaseMessage],add_messages]

def generate_post(state: simple_bot):
    response = llm.invoke(state.message)
    return simple_bot(message=state.message + [response])

def customer_satisfaction(state: simple_bot):
    # Access last message
    last_message = state.message[-1] if state.message else None
    print("Last message:", last_message)
    satisfied = input("Are you satisfied with the answer? (yes/no) ")
    
    if satisfied.lower() == "yes":
        return "post"
    else: 
        return "retry"

def retry(state: simple_bot):
    how_to_edit = input("What changes do you require? ")
    new_input = state.message + [how_to_edit]  
    response = llm.invoke(new_input)
    return simple_bot(message=new_input + [response])


def post(state:simple_bot):
    last_message = state.message[-1] 
    print("Last message:", last_message)

graph = StateGraph(simple_bot)

graph.add_node("generate_node", generate_post)
graph.add_node("review_node", retry)
graph.add_node("post_node", post)

graph.add_edge(START, "generate_node")
graph.add_edge("generate_node", "customer_satisfaction")
graph.add_conditional_edges(
    "customer_satisfaction",
    customer_satisfaction,
    {
        "post": "post_node",
        "retry": "review_node"
    }
)
graph.add_edge("review_node", "customer_satisfaction")
graph.add_edge("post_node", END)

agent = graph.compile()
response = agent.invoke({
    "message": [HumanMessage(content="Write me a LinkedIn post on AI Agents taking over content creation")]
})

print(response)




