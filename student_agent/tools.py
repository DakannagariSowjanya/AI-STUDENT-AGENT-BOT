from datetime import datetime
import random
from .pdf_tools import extract_pdf_text

def calculator(expression: str) -> str:
    """
    Evaluates a simple mathematical expression.
    Example: 25*10+5
    """
    try:
        result = eval(expression)
        return f"The answer is {result}"
    except Exception:
        return "Invalid mathematical expression."


def current_time() -> str:
    """
    Returns the current system time.
    """
    return datetime.now().strftime("%I:%M %p")


def motivation() -> str:
    """
    Returns a random motivational quote.
    """
    quotes = [
        "Small progress every day leads to big results.",
        "Believe in yourself.",
        "Practice makes progress.",
        "Consistency beats motivation.",
        "Every expert was once a beginner."
    ]

    return random.choice(quotes)


def study_plan(subject: str) -> str:
    """
    Generates a practical day-by-day study plan.

    Supported examples:
        study plan Java for 30 days
        study plan DSA for 15 days
        study plan Python for 7 days
    """

    import re

    original_subject = subject.strip()

    # ==========================================
    # EXTRACT NUMBER OF DAYS
    # ==========================================

    day_match = re.search(
        r"(\d+)\s*(day|days|week|weeks|month|months)",
        original_subject.lower()
    )

    if day_match:

        number = int(day_match.group(1))
        unit = day_match.group(2).lower()

        if "week" in unit:
            total_days = number * 7

        elif "month" in unit:
            total_days = number * 30

        else:
            total_days = number

        subject = re.sub(
            r"\bfor\s+\d+\s*(day|days|week|weeks|month|months)\b",
            "",
            original_subject,
            flags=re.IGNORECASE
        )

        subject = re.sub(
            r"\b\d+\s*(day|days|week|weeks|month|months)\b",
            "",
            subject,
            flags=re.IGNORECASE
        ).strip()

    else:

        total_days = 7
        subject = original_subject

    # ==========================================
    # CLEAN SUBJECT
    # ==========================================

    subject = re.sub(
        r"\bfor\b",
        "",
        subject,
        flags=re.IGNORECASE
    ).strip()

    if not subject:
        subject = "General"

    # ==========================================
    # LIMIT EXTREMELY LARGE PLANS
    # ==========================================

    if total_days < 1:
        total_days = 7

    if total_days > 90:
        total_days = 90

    # ==========================================
    # SUBJECT TOPICS
    # ==========================================

    topic_map = {

        "java": [
            "Java basics and syntax",
            "Variables, data types and operators",
            "Conditional statements",
            "Loops",
            "Arrays",
            "Strings",
            "Methods",
            "Classes and Objects",
            "Constructors",
            "Encapsulation",
            "Inheritance",
            "Polymorphism",
            "Abstraction",
            "Interfaces",
            "Exception Handling",
            "Collections Framework",
            "ArrayList and LinkedList",
            "HashMap and HashSet",
            "Stack and Queue",
            "Sorting",
            "Searching and Binary Search",
            "Recursion",
            "Time and Space Complexity",
            "Java coding practice",
            "DSA problem solving",
            "Interview questions",
            "Revision",
            "Mock coding test",
            "Mock interview",
            "Final revision"
        ],

        "dsa": [
            "Time and Space Complexity",
            "Arrays",
            "Strings",
            "HashMap and HashSet",
            "Two Pointer Technique",
            "Sliding Window",
            "Prefix Sum",
            "Sorting",
            "Binary Search",
            "Recursion",
            "Linked Lists",
            "Stacks",
            "Queues",
            "Trees",
            "Binary Search Trees",
            "Heap and Priority Queue",
            "Graphs",
            "Graph Traversal",
            "Dynamic Programming",
            "Greedy Algorithms",
            "Backtracking",
            "Problem Solving",
            "Mixed DSA Practice",
            "Revision",
            "Mock Coding Test",
            "Interview Practice",
            "Final Revision"
        ],

        "python": [
            "Python basics",
            "Variables and data types",
            "Operators",
            "if and else",
            "Loops",
            "Strings",
            "Lists",
            "Tuples and Sets",
            "Dictionaries",
            "Functions",
            "Lambda Functions",
            "List Comprehension",
            "Modules",
            "File Handling",
            "Exception Handling",
            "Object-Oriented Programming",
            "Python Collections",
            "Searching and Sorting",
            "Recursion",
            "Problem Solving",
            "Coding Practice",
            "Revision",
            "Mock Test"
        ],

        "dbms": [
            "DBMS fundamentals",
            "Database architecture",
            "ER Model",
            "Relational Model",
            "SQL basics",
            "SQL queries",
            "Joins",
            "Subqueries",
            "Normalization",
            "Functional Dependencies",
            "Transactions",
            "ACID Properties",
            "Concurrency Control",
            "Serializability",
            "Locking Protocols",
            "Deadlocks",
            "Recovery",
            "Indexing",
            "B Trees and B+ Trees",
            "Query Processing",
            "Revision",
            "SQL Practice",
            "Mock Test"
        ],

        "machine learning": [
            "Machine Learning fundamentals",
            "Types of Machine Learning",
            "Data preprocessing",
            "Feature Engineering",
            "Train and Test Split",
            "Linear Regression",
            "Logistic Regression",
            "Decision Trees",
            "Random Forest",
            "KNN",
            "SVM",
            "Clustering",
            "K-Means",
            "Model Evaluation",
            "Confusion Matrix",
            "Precision and Recall",
            "Cross Validation",
            "Overfitting and Underfitting",
            "Feature Selection",
            "ML Project Practice",
            "Revision",
            "Mock Interview"
        ],

        "ai": [
            "AI fundamentals",
            "Search algorithms",
            "Knowledge representation",
            "Machine Learning basics",
            "Supervised Learning",
            "Unsupervised Learning",
            "Neural Networks",
            "Deep Learning",
            "Natural Language Processing",
            "Computer Vision",
            "Generative AI",
            "Large Language Models",
            "Prompt Engineering",
            "AI applications",
            "AI project practice",
            "Revision",
            "Mock Interview"
        ]
    }

    subject_key = subject.lower()

    # ==========================================
    # FIND TOPIC LIST
    # ==========================================

    topics = None

    for key in topic_map:

        if key in subject_key:

            topics = topic_map[key]
            break

    if topics is None:

        topics = [
            f"{subject} fundamentals",
            f"Basic concepts of {subject}",
            f"Core concepts of {subject}",
            f"Important terminology in {subject}",
            f"Beginner practice",
            f"Intermediate concepts",
            f"Problem solving",
            f"Advanced concepts",
            f"Practice questions",
            f"Revision",
            f"Mock test",
            f"{subject} interview questions",
            f"Final revision"
        ]

    # ==========================================
    # BUILD PLAN
    # ==========================================

    response = f"""
📅 {subject.title()} Study Plan

━━━━━━━━━━━━━━━━━━━━━━━━━━

⏳ Duration: {total_days} days

🎯 Goal:
Build a strong understanding of {subject},
practice regularly, and prepare for tests/interviews.

"""

    # ==========================================
    # DAILY PLAN
    # ==========================================

    for day in range(1, total_days + 1):

        # Spread topics across available days
        topic_index = (
            (day - 1) * len(topics)
        ) // total_days

        if topic_index >= len(topics):
            topic_index = len(topics) - 1

        topic = topics[topic_index]

        response += f"""
📘 Day {day}

• Learn: {topic}
• Practice: 3-5 questions/problems
• Revision: Review the previous day's topic
• Goal: Understand the concept and solve problems independently

"""

    # ==========================================
    # FINAL SECTION
    # ==========================================

    response += """
━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 Daily Routine

🕐 60 min → Learn concepts
💻 60 min → Practice problems
🔄 30 min → Revision
📝 30 min → Questions / coding practice

━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 At the end of the plan:

• Revise important concepts
• Solve a mixed set of problems
• Take a mock test
• Review your mistakes
• Practice interview questions

💡 Tip:
Don't just read the concepts. Try to solve problems
without looking at the solution first.
"""

    return response

def generate_quiz(topic: str) -> str:
    """
    Generates a short quiz.
    """

    return f"""
Quiz on {topic}

1. Explain {topic}.

2. Why is {topic} important?

3. Give one real-life application of {topic}.
"""
def read_pdf(pdf_path: str) -> str:
    """
    Reads a PDF and returns its text.
    Example:
    uploads/sample.pdf
    """
    try:
        return extract_pdf_text(pdf_path)
    except Exception as e:
        return f"Error reading PDF: {e}"