import asyncio
from app.graph import avtokot_graph

async def main():
    result = await avtokot_graph.ainvoke({
        "messages": [{"role": "user", "content": "test"}],
        "iteration": 0,
        "thread_id": "test1",
        "task_description": "",
        "draft_code": "",
        "generated_files": {},
        "saved_paths": {},
        "review_report": "",
        "review_passed": False,
        "feedback": "",
        "decision": ""
    }, config={"configurable": {"thread_id": "test1"}})
    print("SUCCESS:", result)

asyncio.run(main())
