from google.adk.agents import Agent

from .prompts import STUDENT_AGENT_PROMPT
from .models import DEFAULT_MODEL
from .tools import (
    calculator,
    current_time,
    motivation,
    study_plan,
    generate_quiz,
    read_pdf,
)

root_agent = Agent(
    name="student_agent",
    model=DEFAULT_MODEL,
    description="An AI assistant for students.",
    instruction=STUDENT_AGENT_PROMPT,

   tools=[
    calculator,
    current_time,
    motivation,
    study_plan,
    generate_quiz,
    read_pdf,
],
)