import re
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


# ==========================================================
# EXTRACT SUBJECT
# ==========================================================

def extract_notes_subject(message):

    msg = message.strip()

    patterns = [

        r"create\s+(?:detailed\s+)?notes\s+(?:on|for|about)\s+(.+)",

        r"generate\s+(?:detailed\s+)?notes\s+(?:on|for|about)\s+(.+)",

        r"make\s+(?:detailed\s+)?notes\s+(?:on|for|about)\s+(.+)",

        r"prepare\s+(?:detailed\s+)?notes\s+(?:on|for|about)\s+(.+)",

        r"give\s+(?:me\s+)?(?:detailed\s+)?notes\s+(?:on|for|about)\s+(.+)",

        r"notes\s+(?:on|for|about)\s+(.+)",
    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            msg,
            re.IGNORECASE
        )

        if match:

            subject = match.group(1).strip()

            if subject:
                return subject

    return None


# ==========================================================
# NOTES HANDLER
# ==========================================================

def handle_notes(message):

    msg = message.lower().strip()

    # ======================================================
    # ACTIVE NOTES TASK
    # ======================================================

    if conversation_state["active_task"] == "notes":

        # --------------------------------------------------
        # SUBJECT
        # --------------------------------------------------

        if conversation_state["step"] == "subject":

            save_data(
                "subject",
                message.strip()
            )

            set_step("level")

            return (
                "📘 **Notes Topic:** "
                f"{message.strip()}\n\n"
                "What level do you need?\n\n"
                "• Beginner\n"
                "• Intermediate\n"
                "• Advanced"
            )

        # --------------------------------------------------
        # LEVEL
        # --------------------------------------------------

        if conversation_state["step"] == "level":

            level = message.strip()

            save_data(
                "level",
                level
            )

            set_step("type")

            return (
                "What type of notes do you want?\n\n"
                "• Short Notes\n"
                "• Detailed Notes"
            )

        # --------------------------------------------------
        # TYPE
        # --------------------------------------------------

        if conversation_state["step"] == "type":

            note_type = message.strip()

            save_data(
                "type",
                note_type
            )

            subject = get_data("subject")
            level = get_data("level")

            prompt = f"""
Generate {note_type} for:

Subject:
{subject}

Level:
{level}

Requirements:

- Easy to understand
- Well structured
- Use headings
- Use bullet points
- Include examples
- Highlight important points
- Exam-oriented
- Do not ask follow-up questions
- Generate the actual notes now
"""

            try:

                response = ollama.chat(

                    model="gemma3",

                    messages=[

                        {
                            "role": "system",
                            "content":
                                STUDENT_AGENT_PROMPT,
                        },

                        {
                            "role": "user",
                            "content":
                                prompt,
                        },

                    ],

                    options={
                        "temperature": 0.3,
                        "num_predict": 1000,
                    },

                    keep_alive="10m",
                )

                result = (
                    response
                    .get("message", {})
                    .get("content", "")
                )

                reset_state()

                return result

            except Exception as e:

                reset_state()

                return (
                    f"❌ Notes generation failed: {e}"
                )

    # ======================================================
    # NEW NOTES COMMAND
    # ======================================================

    subject = extract_notes_subject(message)

    if subject:

        # Start fresh notes task
        reset_state()

        start_task("notes")

        save_data(
            "subject",
            subject
        )

        set_step("level")

        return (
            f"📘 **Notes Topic:** {subject}\n\n"
            "What level do you need?\n\n"
            "• Beginner\n"
            "• Intermediate\n"
            "• Advanced"
        )

    # ======================================================
    # GENERIC NOTES REQUEST
    # ======================================================

    if "notes" in msg:

        reset_state()

        start_task("notes")

        set_step("subject")

        return (
            "Sure! 📘 Which subject do you want notes for?"
        )

    return None