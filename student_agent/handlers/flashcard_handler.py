import ollama


def handle_flashcards(message):

    msg = message.lower().strip()

    # Keywords that activate flashcard generation
    keywords = [
        "flashcard",
        "flashcards",
        "flash card",
        "flash cards",
    ]

    if not any(keyword in msg for keyword in keywords):
        return None

    # Remove common commands to extract the topic
    topic = message

    remove_words = [
        "create flashcards on",
        "create flashcard on",
        "generate flashcards on",
        "generate flashcard on",
        "make flashcards on",
        "make flashcard on",
        "create flashcards for",
        "generate flashcards for",
        "make flashcards for",
        "flashcards on",
        "flashcard on",
        "flash cards on",
        "flash card on",
    ]

    for word in remove_words:
        if word in topic.lower():
            topic = topic.lower().replace(word, "").strip()
            break

    if topic == "":
        topic = "General"

    prompt = f"""
You are an AI Student Assistant.

Create 10 useful study flashcards about:

{topic}

Follow this exact format:

📇 Flashcards: {topic}

Card 1
Q: Question
A: Answer

--------------------

Card 2
Q: Question
A: Answer

--------------------

Continue until Card 10.

Rules:
- Questions should be useful for college students.
- Keep answers short and clear.
- Cover important concepts.
- Do not add unnecessary explanations.
- Do not use markdown bullet points.
- Keep each question and answer on separate lines.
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