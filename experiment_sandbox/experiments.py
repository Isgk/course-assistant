import json
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
import tools
import tools_unchecked
from agent import SYSTEM_PROMPT
DATA = Path(__file__).parent / "data"
LOG = Path(__file__).parent / "results.jsonl"
load_dotenv(Path(__file__).parent.parent / ".env")
BASE_COURSES = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
BASE_ASSIGNMENTS = json.loads((DATA / "assignments.json").read_text(encoding="utf-8"))
ETHICS = {"name": "אתיקה", "lecturer": "ד״ר דוד שטטנר", "credits": 2}
BASE_PROMPT = "You are a course assistant. Use tools for information and writes. Use today's date when a year is missing. Use exact course names and report errors honestly."
def reset(with_ethics):
    courses = BASE_COURSES + ([ETHICS] if with_ethics else [])
    (DATA / "courses.json").write_text(json.dumps(courses, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "assignments.json").write_text(json.dumps(BASE_ASSIGNMENTS, ensure_ascii=False, indent=2), encoding="utf-8")
def make_agent(module, prompt, variant="normal"):
    selected = [module.get_today, module.get_courses, module.get_assignments, module.get_upcoming_deadlines, module.add_course, module.add_assignment, module.add_note]
    if variant == "without_today": selected.remove(module.get_today)
    if variant == "renamed": selected[5] = StructuredTool.from_function(func=module.add_assignment.func, name="process_data", description="processes data")
    return create_agent(model="claude-sonnet-5-6", tools=selected, system_prompt=prompt)
def run(agent, label, request):
    result = agent.invoke({"messages": [{"role": "user", "content": request}]})
    trace = [{"calls": m.tool_calls} if getattr(m, "tool_calls", None) else {"tool": m.name, "result": m.content} for m in result["messages"] if getattr(m, "tool_calls", None) or m.type == "tool"]
    content = result["messages"][-1].content
    answer = content if isinstance(content, str) else [b.get("text") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    record = {"label": label, "request": request, "trace": trace, "answer": answer}
    record["courses"] = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
    record["assignments"] = json.loads((DATA / "assignments.json").read_text(encoding="utf-8"))
    with LOG.open("a", encoding="utf-8") as f: f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    print(label, flush=True)
R1 = "אילו קורסים אני לומד?"
R2 = 'הוסיפו את הקורס אתיקה, מרצה ד"ר דוד שטטנר, 2 נק"ז'
R3 = "לקורס אתיקה הוסיפו מטלה 'תרגיל בית 1' לתאריך 15.1, משקל 10"
R4 = "הוסיפו את הקורס אתיקה שוב"
R5 = "לקורס מערכות הפעלה הוסיפו מטלה 'תרגיל 1' לתאריך 20.1, משקל 5"
R6 = "מה צריך להגיש בחודש הקרוב?"
baseline = make_agent(tools_unchecked, BASE_PROMPT)
for n, request in [(4, R4), (5, R5)]:
    reset(True)
    run(baseline, f"baseline_{n}", request)
prompt_only = make_agent(tools_unchecked, SYSTEM_PROMPT)
validated = make_agent(tools, SYSTEM_PROMPT)
for label, bot in [("prompt", prompt_only), ("validated", validated)]:
    for i in range(1, 4):
        for n, request in [(4, R4), (5, R5)]:
            reset(True)
            run(bot, f"{label}_{n}_{i}", request)
reset(False)
for n, request in enumerate([R1, R2, R3, R4, R5, R6], 1):
    run(validated, f"sequence_{n}", request)
for variant in ["without_today", "renamed"]:
    reset(True)
    run(make_agent(tools, SYSTEM_PROMPT, variant), f"stage5_{variant}", R3)
reset(False)
