import asyncio
import httpx
import sys
import json

async def main():
    if len(sys.argv) < 2:
        print("Usage: avtokot_orchestrate.py <запрос>")
        sys.exit(1)

    task = " ".join(sys.argv[1:])
    
    async with httpx.AsyncClient(timeout=300) as client:
        resp = await client.post(
            "http://localhost:8002/orchestrate",
            json={"user_request": task}
        )
        resp.raise_for_status()
        data = resp.json()

    print(f"✅ Статус: {data['status']}")
    print(f"📝 Итераций: {data['iterations']}")
    print(f"🔗 Thread: {data['thread_id']}")

    if data.get('saved_paths'):
        print("\n📁 Сохранённые файлы:")
        for name, path in data['saved_paths'].items():
            print(f"  • {name} → {path}")

    print(f"\n📄 Результат:\n{data['result']}")

asyncio.run(main())
