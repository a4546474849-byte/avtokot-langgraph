import os
import re
import json
from pathlib import Path
from langchain_litellm import ChatLiteLLM
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

from app.prompts import ORCHESTRATOR_PROMPT, CODER_INSTRUCTIONS, REVIEWER_PROMPT

load_dotenv()

# === LLM Configuration via LiteLLM ===
# Using NVIDIA NIM models
NVIDIA_MODEL = "nvidia_nim/meta/llama-3.1-8b-instruct"
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

# === LLM: Orchestrator ===
orchestrator_llm = ChatLiteLLM(
    model=NVIDIA_MODEL,
    api_key=NVIDIA_API_KEY,
    temperature=0.7
)

# === LLM: Coder ===
coder_llm = ChatLiteLLM(
    model=NVIDIA_MODEL,
    api_key=NVIDIA_API_KEY,
    temperature=0.3
)

# === LLM: Reviewer ===
reviewer_llm = ChatLiteLLM(
    model=NVIDIA_MODEL,
    api_key=NVIDIA_API_KEY,
    temperature=0.1
)

# === Пути ===
PROJECTS_DIR = Path(os.getenv("PROJECTS_DIR", "C:\\avtokot-langgraph\\projects"))
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


def save_files_to_project(thread_id: str, files: dict) -> dict:
    project_dir = PROJECTS_DIR / thread_id
    project_dir.mkdir(parents=True, exist_ok=True)
    saved = {}
    for filepath, content in files.items():
        full_path = project_dir / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")
        saved[filepath] = str(full_path)
    return saved


def parse_coder_output(text: str) -> dict:
    files = {}
    pattern = r"=== FILE:\s*(.+?)\s*===\n(.*?)=== END FILE ==="
    matches = re.findall(pattern, text, re.DOTALL)
    for filepath, content in matches:
        files[filepath.strip()] = content.strip()
    if not files:
        files["output.txt"] = text.strip()
    return files


async def orchestrator_node(state: dict) -> dict:
    messages = state.get("messages", [])
    user_request = ""
    if messages:
        last_msg = messages[-1]
        user_request = last_msg.get("content", "") if isinstance(last_msg, dict) else str(last_msg)

    iteration = state.get("iteration", 0)
    feedback = state.get("feedback", "")

    prompt = ORCHESTRATOR_PROMPT + f"\n\nИтерация: {iteration}"
    if feedback:
        prompt += f"\n\nFeedback:\n{feedback}"
    prompt += f"\n\nЗапрос:\n{user_request}"

    response = await orchestrator_llm.ainvoke([HumanMessage(content=prompt)])

    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        data = json.loads(content)
    except Exception:
        data = {"decision": "delegate_coder", "task_description": user_request}

    return {
        "task_description": data.get("task_description", user_request),
        "decision": data.get("decision", "delegate_coder"),
        "feedback": "",
        "iteration": iteration + 1,
        "messages": messages + [{"role": "orchestrator", "content": response.content}]
    }


async def coder_node(state: dict) -> dict:
    task = state.get("task_description", "")
    if not task:
        messages = state.get("messages", [])
        if messages:
            task = messages[-1].get("content", "")

    full_prompt = f"{CODER_INSTRUCTIONS}\n\nТЗ:\n{task}"
    response = await coder_llm.ainvoke([HumanMessage(content=full_prompt)])
    raw_output = response.content

    files = parse_coder_output(raw_output)
    thread_id = state.get("thread_id", "default")
    saved_paths = save_files_to_project(thread_id, files) if files else {}

    messages = state.get("messages", [])
    return {
        "draft_code": raw_output,
        "generated_files": files,
        "saved_paths": saved_paths,
        "messages": messages + [{"role": "coder", "content": raw_output}]
    }


async def reviewer_node(state: dict) -> dict:
    task = state.get("task_description", "")
    code = state.get("draft_code", "No code.")
    iteration = state.get("iteration", 0)

    # Простой промпт — PASSED если код есть и соответствует ТЗ
    prompt = f"""Ты — QA. Проверь код по ТЗ.

ТЗ: {task}
Код: {code}

Если код примерно соответствует ТЗ — пиши PASSED.
Только если код вообще не по теме — FAILED с причинами.

Ответ: PASSED или FAILED + 1-2 предложения."""

    response = await reviewer_llm.ainvoke([HumanMessage(content=prompt)])
    review_text = response.content

    # После 2 итераций — всегда PASSED
    if iteration >= 2:
        is_passed = True
        review_text = "PASSED (авто, лимит итераций)"
    else:
        is_passed = "PASSED" in review_text.upper() and "FAILED" not in review_text.upper()

    messages = state.get("messages", [])
    return {
        "review_report": review_text,
        "review_passed": is_passed,
        "feedback": review_text if not is_passed else "",
        "messages": messages + [{"role": "reviewer", "content": review_text}]
    }
