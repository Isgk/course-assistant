from datetime import date
from pathlib import Path
import json

BASE_DIR = Path(__file__).parent
COURSES_FILE = BASE_DIR / "data" / "courses.json"
ASSIGNMENTS_FILE = BASE_DIR / "data" / "assignments.json"


def get_today() -> str:
    """ Use this function to get today's date in format YYYY-MM-DD
        Use it when you need to calculate or complete (for example, when the year is missing)
        users date or deadline """

    str_date = date.today().isoformat()
    return str_date


def get_courses() -> list:
    """ Use this function to get courses in list that contains -
        dictionary in format {"name": str, "lecturer": str , "credits": float}.
        Use it when the user asks about his courses or deadline,
        use it when user write a partial course name,
        use it before listing assignments for specific courses """

    with open(COURSES_FILE, "r", encoding="utf-8") as f:
        courses = json.load(f)
        return courses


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


if __name__ == "__main__":
    print(get_today())
    print(get_courses())
    print(get_assignments("AI-Driven Programming"))
    print(get_assignments("Data Structures"))
    print(get_assignments("No Such Course"))
