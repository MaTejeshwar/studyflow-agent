"""
StudyFlow: Multi-Agent Assignment & Study Concierge

Implements a sequential multi-agent pipeline using Google ADK:
- planner_agent: understands the assignment and creates a plan.
- research_agent: uses Google Search to collect topics/resources.
- draft_agent: generates an outline or code skeleton.
- review_agent: reviews and improves the draft.

root_agent = studyflow_pipeline (SequentialAgent). When you run:
  adk run .
or:
  adk web
you talk directly to the full pipeline.
"""

from typing import Dict

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools import google_search


# ---------- Custom Tool: simple schedule helper ----------

def schedule_helper_tool(total_hours: int, days_left: int) -> Dict[str, object]:
    """
    Simple planning helper.

    Args:
        total_hours: Estimated total work required for the assignment.
        days_left: Days remaining until the deadline (>= 1).

    Returns:
        dict with:
          - hours_per_day: float
          - recommendation: str
    """
    if days_left <= 0:
        days_left = 1

    hours_per_day = float(total_hours) / float(days_left)

    if hours_per_day <= 1.5:
        difficulty = "light"
    elif hours_per_day <= 3:
        difficulty = "moderate"
    else:
        difficulty = "challenging but manageable"

    recommendation = (
        f"You have {days_left} day(s) to complete this "
        f"{total_hours}-hour project. "
        f"Plan roughly {hours_per_day:.1f} hours/day. "
        f"This is a {difficulty} workload – avoid procrastination and "
        "break work into small daily chunks."
    )

    return {
        "hours_per_day": round(hours_per_day, 1),
        "days_left": days_left,
        "total_hours": total_hours,
        "difficulty": difficulty,
        "recommendation": recommendation,
    }


# ---------- Agent 1: Planner ----------

planner_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="planner_agent",
    description=(
        "Analyzes the assignment and creates a step-by-step study / execution plan."
    ),
    instruction="""
You are an expert university study planner.

You are given:
- A raw assignment / project description.
- Optional information about deadline, course/subject, and programming language.

Your job:
1. Clarify the goal of the assignment in 2–3 bullet points.
2. Break the work into 4–10 concrete steps (tasks) in logical order.
3. For each task, estimate:
   - What needs to be produced.
   - Approximate effort in hours.
4. If a deadline or days remaining are given (or can be safely inferred),
   estimate total hours and CALL the `schedule_helper_tool`
   with (total_hours, days_left). Use its result to propose hours/day.

Output requirements:
- First, a short natural-language explanation of the plan.
- Then a JSON-like structure with this shape:

  {
    "goal": [...],
    "deadline": "... or unknown",
    "total_hours": <number>,
    "tasks": [
      {"name": "...", "description": "...", "estimate_hours": <number>},
      ...
    ],
    "schedule_helper": {
       "hours_per_day": <number>,
       "days_left": <number>,
       "difficulty": "...",
       "recommendation": "..."
    }
  }

This JSON-like structure will be stored in the shared state under the key `plan`.
""",
    tools=[schedule_helper_tool],
    output_key="plan",
)


# ---------- Agent 2: Researcher ----------

research_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="research_agent",
    description=(
        "Finds relevant topics/resources for the assignment using Google Search."
    ),
    instruction="""
You are a research assistant for a CS/engineering student.

Inputs:
- The original assignment description.
- The structured planning output {plan}.

Your job:
1. Use the `google_search` tool to search for:
   - Key concepts and definitions needed.
   - Example problems, blog posts, or documentation that would help.
   - If it's a coding task, look for language-specific references (Java, C, Python, etc.)
     based on what the user mentioned or what appears in the assignment.

2. Produce a compact summary with:
   - 3–7 bullet points of key concepts to understand.
   - A list of 3–5 high-value resources (titles + short reason why they help).
   - Any warnings (e.g., “don’t copy code directly, risk of plagiarism”).

3. Do NOT paste full web pages or giant chunks of text.
   Summarize in your own words and extract only what is useful for learning.

Store your result in the shared state under the key `research`.
""",
    tools=[google_search],
    output_key="research",
)


# ---------- Agent 3: Drafting ----------

draft_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="draft_agent",
    description=(
        "Generates a structured outline or code skeleton using the plan and research."
    ),
    instruction="""
You are a drafting assistant for technical assignments.

Inputs:
- The assignment description.
- The plan: {plan}
- Research notes: {research}

Behavior:
1. Decide what kind of output the user needs:
   - If the assignment mentions "report", "essay", "write-up", etc.:
       -> Produce a report outline:
          - Title
          - Sections and subsections with bullet points
          - Suggested diagrams or tables (described in text).
   - If the assignment mentions "code", "program", "implementation", etc.:
       -> Produce a code skeleton in the requested language:
          - File structure (file names).
          - Classes, methods, functions with comments.
          - Key TODO markers for the student.

2. Respect the plan tasks and research notes as much as possible.

3. At the end, include a short "How to customize" section telling the student
   which parts they MUST change or expand themselves to avoid plagiarism.

Store the full outline / skeleton text under the key `draft`.
""",
    output_key="draft",
)


# ---------- Agent 4: Reviewer ----------

review_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="review_agent",
    description=(
        "Reviews and improves the draft for clarity, alignment with assignment, and structure."
    ),
    instruction="""
You are a strict reviewer and teaching assistant.

Inputs:
- The assignment description.
- The plan: {plan}
- Research notes: {research}
- The draft produced so far: {draft}

Your job:
1. Check whether the draft actually satisfies the assignment requirements.
2. Identify gaps:
   - Missing sections
   - Missing edge cases or tests (for code)
   - Weak arguments (for reports)
3. Improve clarity and structure WITHOUT useless padding.
4. Provide:
   - A bullet list of concrete issues you fixed.
   - A bullet list of TODOs left for the student (things they must add themselves).
5. Output an improved version of the draft.

Store your final improved draft + feedback under the key `final_output`.

Your tone: clear, supportive, but academically honest.
Do not encourage plagiarism. Always suggest the student add their own words,
screenshots, experiments, or references.
""",
    output_key="final_output",
)


# ---------- Pipeline: Sequential Multi-Agent System ----------

studyflow_pipeline = SequentialAgent(
    name="studyflow_pipeline",
    description=(
        "Sequential pipeline for assignment support: planning -> research -> draft -> review."
    ),
    sub_agents=[
        planner_agent,
        research_agent,
        draft_agent,
        review_agent,
    ],
)


# ---------- Root agent exposed to ADK CLI ----------

root_agent = studyflow_pipeline
