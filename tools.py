from langchain_core.tools import tool
from datetime import date, timedelta
from pathlib import Path
import json

import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


from mcp.server import MCPServer #MCP2

mcp = MCPServer("CourseAssistant") # MCP1

BASE_DIR = Path(__file__).parent
COURSES_FILE = BASE_DIR / "data" / "courses.json"
ASSIGNMENTS_FILE = BASE_DIR / "data" / "assignments.json"
NOTES_FILE = BASE_DIR / "data" / "notes.json"


@mcp.tool()
def get_today() -> str:
    """ Use this function to get today's date in format YYYY-MM-DD
        Use it when you need to calculate or complete (for example, when the year is missing)
        users date or deadline """

    str_date = date.today().isoformat()
    return str_date


@mcp.tool()
def get_courses() -> list:
    """ Use this function to get courses in list that contains -
        dictionary in format {"name": str, "lecturer": str , "credits": float}.
        Use it when the user asks about his courses or deadline,
        use it when user write a partial course name,
        use it before listing assignments for specific courses """

    with open(COURSES_FILE, "r", encoding="utf-8") as f:
        courses = json.load(f)
        return courses


@mcp.tool()
def get_assignments(course_name: str) -> list | str:
    """ Use this function to get assignments for specific course in list that contains -
        dictionary in format {"course": str, "title": str,
        "due": str date in format "YYYY-MM-DD", "weight": int}.
        Use it when the user asks about his assignments or/and
        deadline in a specific course or courses. """

    courses = get_courses()

    for course in courses:
        if course["name"] == course_name:
            with open(ASSIGNMENTS_FILE, "r", encoding="utf-8") as f:
                assignments = json.load(f)
            course_assignments = []
            for assignment in assignments:
                if assignment["course"] == course_name:
                    course_assignments.append(assignment)
            if not course_assignments:
                return f"There is no assignments for course :'{course_name}'."
            else:
                return course_assignments

    return f"The course: '{course_name}' is not Found."


@mcp.tool()
def get_upcoming_deadlines(days: int) -> list | str:
    """ Use this function to get assignments for specific time gap
        from now until user choice of days.
        get assignments in dictionary  format {"course": str, "title": str,
        "due": str date in format "YYYY-MM-DD", "weight": int}.
        Use it when the user asks about his assignments due date in the
        following days to come."""

    if days < 0:
        return "Number of days must be greater or equal to 0."

    start_date = date.today()
    end_date = start_date + timedelta(days=days)
    due_assignments = []

    with open(ASSIGNMENTS_FILE, "r", encoding="utf-8") as f:
        assignments = json.load(f)

    for assignment in assignments:
        assignment_due_date = date.fromisoformat(assignment["due"])
        if start_date <= assignment_due_date <= end_date:
            due_assignments.append(assignment)

    if not due_assignments:
        return f"There are no assignments in the next '{days}' days"
    else:
        return due_assignments


@mcp.tool()
def add_course(name: str, lecturer: str, credits: float | int) -> str:
    """ Use this function to add a new course to the courses list
        if it succeeds the function returns string with confirmation
        if failed the function returns error string
        Use this when the User wants to add a new course """

    courses = get_courses()

    if any(course["name"] == name for course in courses):
        return f"Error: course '{name}' already exists; no course was added."
    courses.append({"name": name, "lecturer": lecturer, "credits": credits})

    try:
        with open(COURSES_FILE, "w", encoding="utf-8") as f:
            json.dump(courses, f, ensure_ascii=False, indent=2)
    except OSError as e:
        return f"Could not save the courses file because:{e}"

    return f"The course '{name}' was added to the courses list"


@mcp.tool()
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """ Use this function to add a new assignment to the assignments list
        if it succeeds the function returns string with confirmation
        if failed the function returns error string.
        The date need to be in format "YYYY-MM-DD".
        The course_name must exactly match the course name from the courses list.
        Use this when the User wants to add a new assignment to the assignments list """

    if not any(course["name"] == course_name for course in get_courses()):
        return f"Error: course '{course_name}' does not exist; no assignment was added."
    current_date = date.today()
    try:
        the_due_date = date.fromisoformat(due_date)
    except ValueError as e:
        return f" Wrong date format : {e} , please enter a valid date format YYYY-MM-DD"

    if the_due_date < current_date:
        return "The assignment due date was passed, the assigment was not added"

    with open(ASSIGNMENTS_FILE, "r", encoding="utf-8") as f:
        assignments = json.load(f)

    assignments.append({"course": course_name, "title": title, "due": due_date, "weight": weight})

    try:
        with open(ASSIGNMENTS_FILE, "w", encoding="utf-8") as f:
            json.dump(assignments, f, ensure_ascii=False, indent=2)
    except OSError as e:
        return f"Could not save the assignments file because:{e}"
    return (f"The assignment '{title}' for course '{course_name}' was added to the assignments list \n"
            f"its due date until '{due_date}', and has a weight of '{weight}'")


@mcp.tool()
def add_note(course_name: str, note: str) -> str:
    """ Use this function to add a new note to the notes list in a format:
        {"course": "Data Structures", "note": "The exam is open book"}.
        Return a string with confirmation if successful and string with error  if failed.
        the Course must exist in the course list
        Use this when the User wants to add a new note to the notes list about specific course.
        Don't use this when the user want to add an assigment with a du date to the assignments list """
    if not any(course["name"] == course_name for course in get_courses()):
        return f"Error: course '{course_name}' does not exist; no note was added."

    if NOTES_FILE.exists():
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            notes = json.load(f)
    else:
        notes = []

    notes.append({"course": course_name, "note": note})

    try:
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
    except OSError as e:
        return f"Could not save the notes file because:{e}"

    return f"The note '{note}' was added to the notes list"




if __name__ == "__main__":

    mcp.run(transport='streamable-http', host='localhost', port=8001)
    # print(get_today.invoke({}))
    # print(get_courses.invoke({}))
    # print(get_assignments.invoke({"course_name": "AI-Driven Programming"}))
    # print(get_assignments.invoke({"course_name": "Data Structures"}))
    # print(get_assignments.invoke({"course_name": "No Such Course"}))
    # for days in (7, 14, 30, -1):
    #     print(get_upcoming_deadlines.invoke({"days": days}))