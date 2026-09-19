import ollama
import base64
import os


def analyze_image(image_path: str, question: str = "") -> str:
    """
    Analyze an image using Gemma 3 vision.

    image_path:
        Path to the image file.

    question:
        Optional question about the image.
    """

    if not image_path:
        return "❌ No image path was provided."

    if not os.path.exists(image_path):
        return "❌ Image file not found."

    # ==========================================
    # DEFAULT QUESTION
    # ==========================================

    if not question.strip():

        question = """
Analyze this image carefully.

Explain what is visible in the image.
If it contains text, read and explain the text.
If it contains a question, identify the question
and provide the answer.
If it contains a diagram, graph, chart, or technical
figure, explain it clearly.

Give the answer in a simple, student-friendly way.
"""

    try:

        # ==========================================
        # READ IMAGE
        # ==========================================

        with open(image_path, "rb") as image_file:

            image_data = base64.b64encode(
                image_file.read()
            ).decode("utf-8")

        # ==========================================
        # GEMMA 3 VISION
        # ==========================================

        response = ollama.chat(

            model="gemma3",

            messages=[
                {
                    "role": "user",
                    "content": question,
                    "images": [image_data],
                }
            ],

        )

        # ==========================================
        # GET RESPONSE
        # ==========================================

        reply = response["message"]["content"]

        return reply

    except Exception as e:

        return f"❌ Image analysis failed: {e}"