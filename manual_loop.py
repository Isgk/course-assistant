from tools import get_today, get_courses, get_assignments
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

tools = [
    {
        "name": "get_today",
        "description": """Use this function to get today's date in format YYYY-MM-DD
        Use it when you need to calculate or complete (for example, when the year is missing)
        users date or deadline """,
        "input_schema": {
            "type": "object",
            "properties": {},
        },

    },
    {
        "name": "get_courses",
        "description": """ Use this function to get courses in list that contains -
        dictionary in format {"name": str, "lecturer": str , "credits": float}.
        Use it when the user asks about his courses or deadline,
        use it when user write a partial course name,
        use it before listing assignments for specific courses """,
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },

    {
        "name": "get_assignments",
        "description": """ Use this function to get assignments for specific course in list that contains -
        dictionary in format {"course": str, "title": str,
        "due": str date in format "YYYY-MM-DD", "weight": int}.
        Use it when the user asks about his assignments or/and
        deadline in a specific course or courses. """,
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {"type": "string"},
            },
            "required": ["course_name"],
        },
    }

]

tools_impls = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}

def run_with_tools(user_message : str)->str:

    messages  = [{"role": "user","content": user_message}]
    while True:
        response = client.messages.create(model="claude-sonnet-5-6", max_tokens=4096,
                                          tools=tools,messages=messages,)
        print(f" 1- stop reason: {response.stop_reason}")
        if response.stop_reason == "end_turn":
            return "".join(block.text for block in response.content
                           if block.type == "text")

        print(f" 2 - response.content: {response.content}")
        messages.append({"role": "assistant","content": response.content})