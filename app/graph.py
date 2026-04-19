from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Optional, Any

from app.nodes import orchestrator_node, coder_node, reviewer_node


class AVTOKOTState(TypedDict, total=False):
    messages: List[Any]
    task_description: str
    draft_code: str
    generated_files: dict
    saved_paths: dict
    review_report: str
    review_passed: bool
    feedback: str
    iteration: int
    decision: str
    thread_id: str


def route_after_orchestrator(state: AVTOKOTState) -> str:
    decision = state.get("decision", "delegate_coder")
    if decision == "finalize":
        return "finalize"
    return "coder"


def route_after_reviewer(state: AVTOKOTState) -> str:
    if state.get("review_passed", False):
        return END
    return "retry"


workflow = StateGraph(AVTOKOTState)

workflow.add_node("orchestrator", orchestrator_node)
workflow.add_node("coder", coder_node)
workflow.add_node("reviewer", reviewer_node)

workflow.set_entry_point("orchestrator")

workflow.add_conditional_edges(
    "orchestrator",
    route_after_orchestrator,
    {"coder": "coder", "finalize": END}
)

workflow.add_edge("coder", "reviewer")

workflow.add_conditional_edges(
    "reviewer",
    route_after_reviewer,
    {"retry": "coder", END: END}
)

memory = MemorySaver()
avtokot_graph = workflow.compile(checkpointer=memory)
