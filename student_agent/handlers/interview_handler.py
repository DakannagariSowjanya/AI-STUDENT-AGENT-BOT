import ollama

from ..conversation_manager import (
    conversation_state,
)

# ==========================================================
# INTERVIEW STATE
# ==========================================================

interview_state = {
    "active": False,
    "subject": "",
    "question_number": 0,
    "questions": [],
    "scores": [],
}


# ==========================================================
# NEW TASK DETECTION
# ==========================================================

def is_new_task(message):

    msg = message.lower().strip()

    new_task_phrases = [

        # Notes
        "create notes",
        "generate notes",
        "make notes",
        "write notes",

        # Quiz
        "create quiz",
        "generate quiz",
        "make quiz",
        "start quiz",

        # Flashcards
        "create flashcards",
        "generate flashcards",
        "make flashcards",

        # Study plan
        "study plan",
        "give me a study plan",
        "make a study plan",

        # Coding
        "coding help",
        "help me with coding",

        # PDF
        "pdf chat",
        "ask my pdf",
        "uploaded pdf",

        # New interview
        "start interview",
        "begin interview",
        "mock interview",
        "practice interview",
    ]

    return any(
        phrase in msg
        for phrase in new_task_phrases
    )


# ==========================================================
# RESET INTERVIEW
# ==========================================================

def reset_interview():

    interview_state["active"] = False
    interview_state["subject"] = ""
    interview_state["question_number"] = 0
    interview_state["questions"] = []
    interview_state["scores"] = []


# ==========================================================
# START INTERVIEW
# ==========================================================

def start_interview(subject):

    prompt = f"""
You are a technical interviewer.

Create exactly 10 interview questions for:

{subject}

Difficulty progression:

1. Beginner
2. Beginner
3. Intermediate
4. Intermediate
5. Intermediate
6. Intermediate
7. Advanced
8. Advanced
9. Advanced
10. Advanced

The questions must be specifically about {subject}.

Do not include questions about unrelated subjects.

Return ONLY the 10 questions.

Format:

1. Question
2. Question
3. Question
4. Question
5. Question
6. Question
7. Question
8. Question
9. Question
10. Question
"""

    try:

        response = ollama.chat(

            model="gemma3",

            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],

        )

        text = (
            response
            .get("message", {})
            .get("content", "")
        )

        questions = []

        for line in text.splitlines():

            line = line.strip()

            if not line:
                continue

            # Remove numbering
            if "." in line[:4]:

                parts = line.split(
                    ".",
                    1
                )

                if parts[0].strip().isdigit():

                    question = (
                        parts[1].strip()
                    )

                    if question:

                        questions.append(
                            question
                        )

        questions = questions[:10]

        if len(questions) < 10:

            return (
                "❌ Could not generate "
                "10 interview questions."
            )

        interview_state["active"] = True

        interview_state["subject"] = subject

        interview_state["question_number"] = 1

        interview_state["questions"] = questions

        interview_state["scores"] = []

        return f"""
🎯 {subject} Interview

Question 1/10

{questions[0]}

💡 Take your time and answer the question.
"""

    except Exception as e:

        return f"ERROR: {e}"


# ==========================================================
# EVALUATE ANSWER
# ==========================================================

def evaluate_answer(answer):

    if not interview_state["active"]:

        return None

    question_number = (
        interview_state["question_number"]
    )

    subject = (
        interview_state["subject"]
    )

    questions = (
        interview_state["questions"]
    )

    if (
        question_number < 1
        or question_number > len(questions)
    ):

        reset_interview()

        return None

    question = questions[
        question_number - 1
    ]

    prompt = f"""
You are evaluating a technical interview answer.

Subject:
{subject}

Interview Question:
{question}

Student Answer:
{answer}

IMPORTANT:

Evaluate ONLY the student's answer
against the interview question.

Do not treat the answer as a new request.

Give exactly:

Score: X/10

Feedback:
A short explanation of what was correct
and what should be improved.

Keep the evaluation concise.

Do not generate another task.
Do not generate notes.
Do not generate a quiz.
Do not answer a different question.
"""

    try:

        response = ollama.chat(

            model="gemma3",

            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],

        )

        evaluation = (
            response
            .get("message", {})
            .get("content", "")
        )

        interview_state["scores"].append(
            evaluation
        )

        # ==============================================
        # LAST QUESTION
        # ==============================================

        if question_number >= 10:

            reset_interview()

            return f"""
{evaluation}

================================

🏆 Interview Completed!

You completed all 10 questions.

Great job! 🎉
"""

        # ==============================================
        # NEXT QUESTION
        # ==============================================

        interview_state["question_number"] += 1

        next_number = (
            interview_state["question_number"]
        )

        next_question = (
            interview_state["questions"][
                next_number - 1
            ]
        )

        return f"""
{evaluation}

================================

🎯 {subject} Interview

Question {next_number}/10

{next_question}

💡 Take your time and answer the question.
"""

    except Exception as e:

        return f"ERROR: {e}"


# ==========================================================
# DETERMINE SUBJECT
# ==========================================================

def determine_subject(msg):

    if "java" in msg:
        return "Java"

    if "python" in msg:
        return "Python"

    if "dsa" in msg:
        return "Data Structures and Algorithms"

    if "data structure" in msg:
        return "Data Structures"

    if "machine learning" in msg:
        return "Machine Learning"

    if (
        "artificial intelligence" in msg
        or " ai " in f" {msg} "
    ):
        return "Artificial Intelligence"

    if "dbms" in msg:
        return "DBMS"

    if (
        "operating system" in msg
        or " os interview" in msg
    ):
        return "Operating Systems"

    if (
        "computer network" in msg
        or " cn interview" in msg
    ):
        return "Computer Networks"

    return "General"


# ==========================================================
# MAIN INTERVIEW HANDLER
# ==========================================================

def handle_interview(message):

    msg = message.lower().strip()

    # ======================================================
    # ABSOLUTE PRIORITY:
    # NEW TASK COMMAND
    # ======================================================

    if is_new_task(message):

        # A new task means interview is over.
        reset_interview()

        return None


    # ======================================================
    # ACTIVE INTERVIEW
    # ======================================================

    if interview_state["active"]:

        return evaluate_answer(message)


    # ======================================================
    # INTERVIEW START
    # ======================================================

    interview_keywords = [

        "interview",
        "interview prep",
        "interview preparation",
        "start interview",
        "mock interview",
        "practice interview",
        "begin interview",
    ]

    if not any(
        keyword in msg
        for keyword in interview_keywords
    ):

        return None


    # ======================================================
    # DETERMINE SUBJECT
    # ======================================================

    subject = determine_subject(msg)


    # ======================================================
    # START
    # ======================================================

    return start_interview(subject)