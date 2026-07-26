import asyncio
from app.agents.llm import get_llm

async def main():
    print("--- Testing Gemini LLM Connection ---")
    llm = get_llm()

    try:
        response = await llm.ainvoke("say hello in one short sentece")
        print(f"Gemini Response: {response.content}")
    except Exception as e:
        print(f"Connection failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())