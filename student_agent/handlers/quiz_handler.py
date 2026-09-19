import ollama

from ..conversation_manager import (
    conversation_state,
    start_task,
    set_step,
    save_data,
    get_data,
    reset_state,
)

from ..prompts import STUDENT_AGENT_PROMPT


def handle_quiz(message):

    msg = message.lower().strip()

    # -----------------------------
    # Start Quiz
    # -----------------------------
    if "quiz" in msg and conversation_state["active_task"] is None:

        start_task("quiz")
        set_step("subject")

        return "Sure! 😊 Which subject do you want the quiz on?"

    # -----------------------------
    # Subject
    # -----------------------------
    if (
        conversation_state["active_task"] == "quiz"
        and conversation_state["step"] == "subject"
    ):

        save_data("subject", message)
        set_step("questions")

        return "Great! How many questions do you need?"

    # -----------------------------
    # Number of Questions
    # -----------------------------
    if (
        conversation_state["active_task"] == "quiz"
        and conversation_state["step"] == "questions"
    ):

        if not message.isdigit():
            return "Please enter only the number of questions."

        save_data("questions", int(message))
        set_step("difficulty")

        return "What difficulty level?\n\nEasy\nMedium\nHard"

    # -----------------------------
    # Difficulty
    # -----------------------------
    if (
        conversation_state["active_task"] == "quiz"
        and conversation_state["step"] == "difficulty"
    ):

        save_data("difficulty", message)
        set_step("answers")

        return "Do you want answers as well? (Yes / No)"

    # -----------------------------
    # Answers
    # -----------------------------
    if (
        conversation_state["active_task"] == "quiz"
        and conversation_state["step"] == "answers"
    ):

        save_data("answers", message)

        prompt = f"""
Generate {get_data('questions')} multiple choice questions.

Subject:
{get_data('subject')}

Difficulty:
{get_data('difficulty')}

Include Answers:
{get_data('answers')}

Requirements:
- Number each question.
- Provide 4 options.
- Highlight the correct answer if requested.
- Format neatly.
"""

        response = ollama.chat(
            model="gemma3",
            messages=[
                {
                    "role": "system",
                    "content": STUDENT_AGENT_PROMPT,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )

        reset_state()

        return response["message"]["content"]

    return None