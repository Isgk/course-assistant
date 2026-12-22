from datetime import date
from pathlib import Path
import json

BASE_DIR = Path(__file__).parent
COURSES_FILE = BASE_DIR / "data" / "courses.json"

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


if __name__ == "__main__":
    print(get_today())
    print(get_courses())