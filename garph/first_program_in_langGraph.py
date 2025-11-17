
from langgraph.graph import StateGraph
from typing import TypedDict

class Agentstate(TypedDict):
    message: str

def great_message(state:Agentstate) -> Agentstate:
    state['message']= state["message"] + " you are doing great job learing langGraph"
    return state 
graph = StateGraph(Agentstate)
graph.add_node("great_node",great_message)
graph.set_entry_point("great_node")
graph.set_finish_point("great_node")
app = graph.compile()

inputs = {"message":"bob"}
final_state = app.invoke(inputs)

print(final_state)