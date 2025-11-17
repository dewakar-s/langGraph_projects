
import random
from langgraph.graph import StateGraph ,START, END
from pydantic import BaseModel
from typing import List ,Optional

class guess_number(BaseModel):
    name: str
    guess: List[int]
    finding_number: int
    lower_bound: int
    upper_bound: int
    counter:Optional[int]= 0
    result: Optional[str]=None

def setup(state:guess_number) -> guess_number:
    state.result = state.name +"welcome to the gusses game"
    return state

def random_guess(state:guess_number) -> guess_number:
    generated_number = random.randint(state.lower_bound,state.upper_bound)
    state.guess.append(generated_number)
    state.counter += 1
    return state
def condition(state: guess_number) -> str:

    if state.finding_number == state.guess[-1]:
        state.result = f" Found number {state.finding_number} in {state.counter} tries!"
        return "end"

    if state.counter < 7  :
        return "loop"

    state.result = f"Failed to guess in 7 tries. Last guess was {state.guess[-1]}"
    return "end"
    


graph = StateGraph(guess_number)

graph.add_node("setup_node", setup)
graph.add_node("random_node", random_guess)

graph.add_conditional_edges(
    "random_node",
    condition,
    {
        "loop": "random_node",
        "end": END
    }
)

graph.add_edge(START,"setup_node")
graph.add_edge("setup_node", "random_node")
app = graph.compile()
inputs = {
    "name": "dewakar",
    "guess": [],
    "lower_bound": 0,
    "upper_bound": 20,
    "finding_number":5
}
final_answer = app.invoke(inputs)
print(final_answer)



