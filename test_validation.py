import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import tools

class ValidationTests(unittest.TestCase):
    def test_write_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            courses_file = Path(directory) / "courses.json"
            assignments_file = Path(directory) / "assignments.json"
            courses_file.write_text(json.dumps([{"name": "Math", "lecturer": "L", "credits": 3}]), encoding="utf-8")
            assignments_file.write_text("[]", encoding="utf-8")
            with patch.object(tools, "COURSES_FILE", courses_file), patch.object(tools, "ASSIGNMENTS_FILE", assignments_file):
                before_courses = courses_file.read_text(encoding="utf-8")
                self.assertIn("already exists", tools.add_course.func("Math", "Other", 2))
                self.assertEqual(before_courses, courses_file.read_text(encoding="utf-8"))
                self.assertIn("does not exist", tools.add_assignment.func("Missing", "Task", "2099-01-01", 10))
                self.assertEqual([], json.loads(assignments_file.read_text(encoding="utf-8")))
                self.assertIn("was added", tools.add_course.func("Physics", "L", 3))
                self.assertEqual(2, len(json.loads(courses_file.read_text(encoding="utf-8"))))
                self.assertIn("was added", tools.add_assignment.func("Math", "Task", "2099-01-01", 10))
                assignments = json.loads(assignments_file.read_text(encoding="utf-8"))
                self.assertEqual("Math", assignments[0]["course"])
                self.assertEqual("Task", assignments[0]["title"])
                self.assertIn("already exists", tools.add_course.invoke({"name": "Math", "lecturer": "L", "credits": 2}))
                self.assertIn("does not exist", tools.add_assignment.invoke({"course_name": "Missing", "title": "Task", "due_date": "2099-01-01", "weight": 10}))
                self.assertEqual(assignments, tools.get_assignments.invoke({"course_name": "Math"}))