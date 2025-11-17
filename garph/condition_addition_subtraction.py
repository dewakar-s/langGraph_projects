from langgraph.graph import StateGraph, START, END
from typing import Optional
from pydantic import BaseModel
import os # Imported for the optional visualization code
# from langgraph.graph import Graph # Not needed if we use app.get_graph().draw_png()

# --- State Definition ---
class condition_add_sub(BaseModel):
    # Stage 1 Variables (Uses operator1, finalanswer1)
    number1: int
    number2: int 
    operator1: str
    finalanswer1: Optional[int] = None

    # Stage 2 Variables (Uses operator2, finalanswer2)
    number3: int
    number4: int 
    operator2: str
    finalanswer2: Optional[int] = None

# --- STAGE 1 NODES (Use number1, number2, finalanswer1) ---

def addition(state: condition_add_sub) -> condition_add_sub: 
    """Node 1: Calculates result 1 (Addition)."""
    state.finalanswer1 = state.number1 + state.number2
    print(f"[STAGE 1 - ADDITION] Result: {state.number1} + {state.number2} = {state.finalanswer1}")
    return state

def subtraction(state: condition_add_sub) -> condition_add_sub:
    """Node 1: Calculates result 1 (Subtraction)."""
    state.finalanswer1 = state.number1 - state.number2
    print(f"[STAGE 1 - SUBTRACTION] Result: {state.number1} - {state.number2} = {state.finalanswer1}")
    return state

# --- STAGE 2 NODES (Use number3, number4, finalanswer2) ---

def addition2(state: condition_add_sub) -> condition_add_sub: 
    """Node 2: Calculates result 2 (Addition)."""
    state.finalanswer2 = state.number3 + state.number4
    print(f"[STAGE 2 - ADDITION] Result: {state.number3} + {state.number4} = {state.finalanswer2}")
    return state

def subtraction2(state: condition_add_sub) -> condition_add_sub:
    """Node 2: Calculates result 2 (Subtraction)."""
    state.finalanswer2 = state.number3 - state.number4
    print(f"[STAGE 2 - SUBTRACTION] Result: {state.number3} - {state.number4} = {state.finalanswer2}")
    return state

# --- ROUTERS ---

# Router 1: Checks operator1 and returns keys that match its map
def router_condition1(state: condition_add_sub) -> str:
    """Routes Stage 1 based on operator1."""
    if state.operator1 == "+":
        return "add_op1" # Unique key for Stage 1 Addition
    elif state.operator1 =="-":
        return "sub_op1" # Unique key for Stage 1 Subtraction
    return END

# Router 2: Checks operator2 and returns keys that match its map
def router_condition2(state: condition_add_sub) -> str:
    """Routes Stage 2 based on operator2."""
    if state.operator2 == "+":
        return "add_op2" # Unique key for Stage 2 Addition
    elif state.operator2 =="-":
        return "sub_op2" # Unique key for Stage 2 Subtraction
    return END


# --- Graph Setup ---
graph = StateGraph(condition_add_sub)

# Stage 1 Nodes
# FIX: Router functions must NOT be added as nodes. Use a lambda that returns the state.
graph.add_node("router1", lambda state: state) 
graph.add_node("add_node1", addition)
graph.add_node("sub_node1", subtraction)

# Stage 2 Nodes
# FIX: Router functions must NOT be added as nodes. Use a lambda that returns the state.
graph.add_node("router2", lambda state: state) 
graph.add_node("add_node2", addition2)
graph.add_node("sub_node2", subtraction2)


# --- EDGES ---

# 1. Entry: Start -> Router 1 (now a pass-through node)
graph.add_edge(START,"router1")

# 2. Stage 1 Conditional Edge
# The conditional edge starts AFTER the "router1" node is executed.
graph.add_conditional_edges(
    "router1",
    router_condition1,
    {
        "add_op1": "add_node1",
        "sub_op1": "sub_node1"
    }
)

# 3. Transitions to Router 2 (now a pass-through node) after Stage 1 completes
graph.add_edge("add_node1", "router2")
graph.add_edge("sub_node1", "router2")

# 4. Stage 2 Conditional Edge
# The conditional edge starts AFTER the "router2" node is executed.
graph.add_conditional_edges(
    "router2",
    router_condition2, # <-- NOW USING THE CORRECT ROUTER FUNCTION
    {
        "add_op2": "add_node2", 
        "sub_op2": "sub_node2" 
    }
)

# 5. Finish: Stage 2 -> END
graph.add_edge("add_node2", END)
graph.add_edge("sub_node2", END)


app = graph.compile()

# --- EXECUTION ---
inputs = {
    "number1": 1, 
    "number2": 2, 
    "operator1": "+",  # Stage 1: Addition (1 + 2 = 3)
    "number3": 5, 
    "number4": 2, 
    "operator2": "-"   # Stage 2: Subtraction (5 - 2 = 3)
}

final_answer = app.invoke(inputs)
print("\n--- FINAL STATE ---")
print(final_answer)