from dotenv import load_dotenv
from langchain.agents import create_agent
from tools import get_today, get_courses, get_assignments, get_upcoming_deadlines
from tools import add_course, add_assignment, add_note

SYSTEM_PROMPT = (
    "You are a helpful course assistant. Use the tools to answer. "
    "Check the course list before adding a course or assignment. "
    "Do not add an existing course or an assignment for a missing course. "
    "Use the exact course name from the list. Use today's date when a year is missing. "
    "Report tool errors honestly and do not claim an unsuccessful write succeeded."
)

TOOLS = [get_today, get_courses, get_assignments, get_upcoming_deadlines, add_course, add_assignment, add_note]
# Stage 5 experiments (historical run, commit 3640a41):
# A (no get_today): get_courses, get_upcoming_deadlines, add_assignment; due=2027-01-15.
# B: add_assignment renamed to process_data; description: processes data.
# Calls: get_courses, get_today, process_data; due=2027-01-15. Original tools restored.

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
if __name__ == "__main__":
    agent = build_agent()
    while True:
        request = input("Request (Enter to exit): ").strip()
        if not request:
            break
        run_request(agent, request)