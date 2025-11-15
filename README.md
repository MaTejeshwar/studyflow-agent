# StudyFlow: Multi-Agent Assignment & Study Concierge

Track: **Concierge Agents** (5-Day AI Agents Intensive with Google, Nov 10–14, 2025)

## 1. Problem

University students spend a lot of time on meta-work around assignments:
- Decoding vague assignment prompts
- Figuring out what tasks to do in what order
- Searching scattered resources
- Writing the first draft
- Checking if their draft actually matches the requirements

Most of this is repetitive, manual, and stressful — especially under deadlines.

## 2. Solution

**StudyFlow** is a multi-agent AI study concierge built with the **Google Agent Development Kit (ADK)** and **Gemini**.

Given an assignment description (and optionally a deadline), StudyFlow:

1. **Understands the assignment**  
   Breaks it into clear goals and a step-by-step plan.

2. **Plans your work**  
   Estimates total effort and uses a custom scheduling tool to compute recommended hours/day.

3. **Researches key concepts**  
   Uses a Google Search tool to gather high-level concepts and helpful links.

4. **Drafts an outline or code skeleton**  
   Generates either:
   - a structured report outline, or  
   - a language-specific code skeleton (e.g. Java),  
   depending on the assignment.

5. **Reviews and improves the draft**  
   A separate reviewer agent checks alignment with the prompt, highlights gaps, and suggests improvements.

The output is a complete study pack: plan, research notes, draft, and review hints.

## 3. Architecture

StudyFlow is implemented as a **sequential multi-agent system**:

- `planner_agent` (LlmAgent)  
  - Input: raw assignment + (optional) deadline  
  - Output: structured `plan` (goal, tasks, total_hours, schedule suggestion)  
  - Uses custom `schedule_helper_tool` to compute hours/day and difficulty.

- `research_agent` (LlmAgent + google_search tool)  
  - Input: assignment + `plan`  
  - Output: `research` (key concepts, 3–5 curated resources, warnings)

- `draft_agent` (LlmAgent)  
  - Input: assignment + `plan` + `research`  
  - Output: `draft` (report outline or code skeleton based on assignment type)

- `review_agent` (LlmAgent)  
  - Input: assignment + `plan` + `research` + `draft`  
  - Output: `final_output` (improved draft + bullet feedback + TODOs for the student)

- `studyflow_pipeline` (SequentialAgent)  
  - Orchestrates the four agents in order and passes state between them.

- `root_agent`  
  - Exposed to ADK as the entrypoint. In this project, `root_agent = studyflow_pipeline`.

All agents are powered by **Gemini (`gemini-2.5-flash`)** via Google AI Studio.

## 4. Features Demonstrated (per course rubric)

- **Multi-agent system**
  - Multiple LlmAgents + SequentialAgent composing them into a pipeline.

- **Tools**
  - Built-in **Google Search tool** (`google_search`) to gather learning resources.
  - **Custom Python tool** (`schedule_helper_tool`) to estimate daily workload from total hours and days left.

- **Effective use of Gemini (Bonus)**
  - All stages (planning, research, drafting, review) are powered by Gemini via ADK.

## 5. Example: Java Library Management System Assignment

Prompt given to the agent:

> Implement a Library Management System in Java using OOP concepts.  
> It should be a console-based program with a menu. Deadline: 5 days.  
> Help me plan, research, draft, and review this assignment.

The pipeline produced:

1. A 5-day plan with ~35 total hours and recommended ~7 hours/day.
2. A research summary of OOP concepts, Java collections, Scanner, and UML.
3. A complete Java skeleton, including:
   - `Book`, `User`, `Member`, `Librarian`, `Borrowable` interface  
   - `Library` service class (ArrayList-based collections, borrow/return logic)  
   - `LibraryApp` CLI with menu, input handling, and sample data.
4. A customization guide explaining what the student should change/extend to make the project their own.

This shows how StudyFlow can move a student from a vague prompt to a structured, reviewable solution.

## 6. How to Run

### Prerequisites

- Python 3.10+
- `google-adk`
- A **Google Gemini API key** from Google AI Studio.

### Setup

```bash
# Create and activate venv (example for Windows CMD)
python -m venv .venv
.venv\Scripts\activate.bat

# Install ADK
pip install --upgrade pip
pip install google-adk
