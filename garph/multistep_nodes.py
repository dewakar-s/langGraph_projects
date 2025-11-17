from langgraph.graph import StateGraph
from pydantic import BaseModel
from typing import List, Optional

class message(BaseModel):
    name : str
    age: int
    skills : List[str]
    result: Optional[str] = None

def first_functon(state:message) ->  message:
    state.result = state.name +" welcome to the system"
    return state
def second_function(state:message) -> message :
    state.result = state.result +" you are " + str(state.age)
    return state
def third_function(state:message) -> message  :
    skills_set = ",".join(state.skills)
    state.result = state.result +" " +skills_set 
    return state

graph = StateGraph(message)

graph.add_node("welcome_node", first_functon)
graph.add_node("tell_age_node",second_function)
graph.add_node("skills_node",third_function)

graph.add_edge("welcome_node","tell_age_node")
graph.add_edge("tell_age_node","skills_node")

graph.set_entry_point("welcome_node")
graph.set_finish_point("skills_node")

app = graph.compile()

inputs = {"name":"dewakar", "age": 35 ,"skills":["python","langGraph"]}

final_output = app.invoke(inputs)
print(final_output)
