import ollama


def handle_coding(message):

    msg = message.lower().strip()

    coding_keywords = [
        "coding",
        "code",
        "program",
        "programming",
        "java",
        "python",
        "c++",
        "c language",
        "javascript",
        "algorithm",
        "dsa",
        "data structure",
        "binary search",
        "linear search",
        "merge sort",
        "quick sort",
        "bubble sort",
        "selection sort",
        "insertion sort",
        "array",
        "linked list",
        "stack",
        "queue",
        "tree",
        "graph",
        "hashmap",
        "recursion",
        "debug",
        "error in my code",
    ]

    # Don't activate for unrelated messages
    if not any(keyword in msg for keyword in coding_keywords):
        return None

    prompt = f"""
You are EduBot, an AI Student Assistant specializing in
programming, DSA and computer science.

The student asked:

{message}

Give a clear beginner-friendly answer.

Follow these rules:

1. First understand exactly what the student is asking.
2. If they ask for code, provide complete working code.
3. Explain the important parts of the code.
4. If the question is about DSA, explain:
   - What it is
   - How it works
   - Time complexity
   - Space complexity
5. Prefer Java when the student does not specify a language
   because Java is commonly used in their DSA preparation.
6. If the student specifies Python, C or another language,
   use that language.
7. Keep the explanation simple and suitable for a college student.
8. Do not unnecessarily make the answer very long.

Student question:

{message}
"""

    try:

        response = ollama.chat(
            model="gemma3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:

        return f"ERROR : {e}"