import asyncio
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

SYSTEM_PROMPT = (
    "You are a helpful course assistant. Use the tools to answer. "
    "Check the course list before adding a course or assignment. "
    "Do not add an existing course or an assignment for a missing course. "
    "Use the exact course name from the list. Use today's date when a year is missing. "
    "Report tool errors honestly and do not claim an unsuccessful write succeeded."
)



### NEW AGENT WITH MCP ###

load_dotenv()

async def run_with_mcp(user_message: str):
    async with MCPAdapter("http://localhost:8001/mcp") as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model="anthropic:claude-sonnet-4-6",
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )
        print(f"User: {user_message}\n")
        response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": user_message}]}
        )
        for message in response["messages"]:
            for call in getattr(message, "tool_calls", []):
                print(f"  -> {call['name']}")
        print(f"\nLLM: {response['messages'][-1].content}")

async def main():
    await run_with_mcp("אילו קורסים אני לומד?")
    await run_with_mcp("הוסיפו את הקורס אתיקה, מרצה ד״ר דוד שטרן, 2 נק״ז")
    await run_with_mcp("לקורס אתיקה הוסיפו מטלה 'תרגיל בית 1' לתאריך 15.1, משקל 10")
    await run_with_mcp("הוסיפו את הקורס אתיקה שוב")
    await run_with_mcp("לקורס מערכות הפעלה הוסיפו מטלה 'תרגיל 1' לתאריך 20.1, משקל 5")
    await run_with_mcp("מה צריך להגיש בחודש הקרוב?")


if __name__ == "__main__":
    asyncio.run(main())