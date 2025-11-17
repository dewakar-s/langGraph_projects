import math
from langgraph.graph import StateGraph
from pydantic import BaseModel
from typing import List , Optional

# State Model
class ArithmaticOperations(BaseModel): 
    values:List[int]
    name:str
    result: Optional[str] = None
    operator:str

def calculate_arithmetic(state: ArithmaticOperations) -> ArithmaticOperations:
    
    
    if state.operator == "addition":
        
        calculated_value = sum(state.values)
    
    elif state.operator == "multiplication":
        calculated_value = math.prod(state.values)
        
    else:
        return {"result": f"Error: Unknown operator: {state.operator}"}

    result_message = f"the score is {calculated_value} for {state.name} using {state.operator}"
    
    return {"result": result_message}



graph = StateGraph(ArithmaticOperations)
graph.add_node("calculator_node", calculate_arithmetic) 
graph.set_entry_point("calculator_node")
graph.set_finish_point("calculator_node")
app = graph.compile()

inputs = {"values": [1, 2, 3, 4], "name": "dewakar", "operator": "addition"}
final_state = app.invoke(inputs)

print(final_state["result"])