import asyncio
import os #
from langchain.agents import create_agent
from tools import get_today, get_courses, get_assignments, get_upcoming_deadlines
from tools import add_course, add_assignment, add_note

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from dotenv import load_dotenv, find_dotenv
from anthropic import Anthropic

SYSTEM_PROMPT = (
    "You are a helpful course assistant. Use the tools to answer. "
    "Check the course list before adding a course or assignment. "
    "Do not add an existing course or an assignment for a missing course. "
    "Use the exact course name from the list. Use today's date when a year is missing. "
    "Report tool errors honestly and do not claim an unsuccessful write succeeded."
)

TOOLS = [get_today, get_courses, get_assignments, get_upcoming_deadlines, add_course, add_assignment, add_note]


def build_agent():
    """Create a course assistant using the seven project tools."""
    load_dotenv()
    return create_agent(
        model="claude-sonnet-5-6",
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )

def run_request(agent, request):
    'Run one request and print the tool calls in order.'
    result = agent.invoke({"messages": [{"role": "user", "content": request}]})
    for message in result["messages"]:
        if getattr(message, "tool_calls", None):
            for call in message.tool_calls:
                print("Tool call:", call["name"], call["args"])
        elif message.type == "tool":
            print("Tool result:", message.content)
    print("Answer:", result["messages"][-1].text)
    return result

### NEW AGENT WITH MCP ###

load_dotenv()


client = Anthropic()

async def run_with_mcp(user_message: str):
    async with streamable_http_client("http://localhost:8001/mcp") as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()

            # 1. Discover tools automatically
            mcp_tools = (await session.list_tools()).tools
            tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.input_schema,
                }
                for t in mcp_tools
            ]
            print(f"User: {user_message}\n")

            messages = [{"role": "user", "content": user_message}]

            # 2. Agentic loop
            while True:
                response = client.messages.create(
                    model="claude-sonnet-5-6",
                    max_tokens=1024,
                    system=SYSTEM_PROMPT,
                    tools=tools,
                    messages=messages,
                )

                # 3. If LLM wants to call tools
                if response.stop_reason == "tool_use":
                    tool_results = []

                    for block in response.content:
                        if block.type == "tool_use":
                            print(f"  -> {block.name}")
                            result = await session.call_tool(block.name, block.input)
                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": "\n".join(c.text for c in result.content if c.type == "text"),
                            })

                    # Add assistant response + tool results to history
                    messages.append({"role": "assistant", "content": response.content})
                    messages.append({"role": "user", "content": tool_results})

                # 4. Final answer
                else:
                    final_text = next(
                        b.text for b in response.content if hasattr(b, "text")
                    )
                    print(f"\nLLM: {final_text}")
                    break


if __name__ == "__main__":
    # agent = build_agent()
    # while True:
    #     request = input("Request (Enter to exit): ").strip()
    #     if not request:
    #         break
    #     run_request(agent, request)

   # asyncio.run(run_with_mcp("אילו קורסים אני לומד?"))
    asyncio.run(run_with_mcp("אילו מטלות יש לי בשבועיים הקרובים?"))