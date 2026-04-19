from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import asyncio
import traceback
from uuid import uuid4

load_dotenv()

from app.graph import avtokot_graph

app = FastAPI(title="AVTOKOT Orchestrator")


class Request(BaseModel):
    user_request: str
    thread_id: str = None


@app.post("/orchestrate")
async def orchestrate(req: Request):
    try:
        thread_id = req.thread_id or str(uuid4())
        config = {"configurable": {"thread_id": thread_id}}

        result = await avtokot_graph.ainvoke({
            "messages": [{"role": "user", "content": req.user_request}],
            "iteration": 0,
            "thread_id": thread_id,
            "task_description": "",
            "draft_code": "",
            "generated_files": {},
            "saved_paths": {},
            "review_report": "",
            "review_passed": False,
            "feedback": "",
            "decision": ""
        }, config=config)

        return {
            "result": result.get("draft_code") or str(result.get("messages", [])[-1].get("content", ""))[:500],
            "saved_paths": result.get("saved_paths", {}),
            "iterations": result.get("iteration", 0),
            "status": "success" if result.get("review_passed", False) else "completed",
            "thread_id": thread_id
        }
    except Exception as e:
        tb = traceback.format_exc()
        print(f"ERROR: {tb}")
        return JSONResponse(status_code=500, content={"error": str(e), "traceback": tb[:1000]})


@app.get("/health")
async def health():
    return {"status": "ok", "service": "avtokot-orchestrator"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8002)))
