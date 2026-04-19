import asyncio
import sys
import io

# Fix encoding for Windows console
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from app.nodes import orchestrator_node, coder_node, reviewer_node

async def test_orchestrator():
    print("=== Тест ОРКЕСТРАТОРА ===")
    state = {
        "messages": [{"role": "user", "content": "Напиши простой сайт-визитку"}],
        "iteration": 0,
        "feedback": ""
    }
    result = await orchestrator_node(state)
    print(f"decision: {result['decision']}")
    print(f"task_description: {result['task_description'][:200]}...")
    print(f"iteration: {result['iteration']}")
    print("✅ Оркестратор OK\n")
    return result

async def test_coder(state_from_orch):
    print("=== Тест КОДЕРА ===")
    state = {
        "messages": state_from_orch.get("messages", []),
        "task_description": state_from_orch["task_description"],
        "thread_id": "test_all"
    }
    result = await coder_node(state)
    print(f"generated_files: {list(result['generated_files'].keys())}")
    print(f"saved_paths: {result['saved_paths']}")
    print(f"draft_code length: {len(result['draft_code'])}")
    print("✅ Кодер OK\n")
    return result

async def test_reviewer(state_from_coder):
    print("=== Тест РЕВЬЮЕРА ===")
    state = {
        "messages": state_from_coder.get("messages", []),
        "task_description": "Напиши простой сайт-визитку",
        "draft_code": state_from_coder["draft_code"],
        "iteration": 1
    }
    result = await reviewer_node(state)
    print(f"review_passed: {result['review_passed']}")
    print(f"review_report: {result['review_report'][:200]}...")
    print("✅ Ревьюер OK\n")
    return result

async def test_full_graph():
    print("=== Тест ПОЛНОГО ГРАФА ===")
    from app.graph import avtokot_graph
    
    result = await avtokot_graph.ainvoke({
        "messages": [{"role": "user", "content": "Напиши Python скрипт для скачивания файла по URL"}],
        "iteration": 0,
        "thread_id": "full_test",
        "task_description": "",
        "draft_code": "",
        "generated_files": {},
        "saved_paths": {},
        "review_report": "",
        "review_passed": False,
        "feedback": "",
        "decision": ""
    }, config={"configurable": {"thread_id": "full_test"}})
    
    print(f"iterations: {result.get('iteration')}")
    print(f"review_passed: {result.get('review_passed')}")
    print(f"files: {list(result.get('generated_files', {}).keys())}")
    print("✅ Полный граф OK\n")
    return result

async def main():
    try:
        # Тест каждого узла
        orch_result = await test_orchestrator()
        coder_result = await test_coder(orch_result)
        reviewer_result = await test_reviewer(coder_result)
        
        # Полный граф
        await test_full_graph()
        
        print("═══════════════════════════════════")
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ")
        print("═══════════════════════════════════")
    except Exception as e:
        print(f"❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(main())
