from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename

import os
import base64
import ollama

from student_agent.router import process_message
from student_agent.pdf_tools import extract_pdf_text
from student_agent.pdf_memory import save_pdf_text, clear_pdf_text
from student_agent.rag_manager import rag_engine

# Interview state
from student_agent.handlers.interview_handler import interview_state

# Conversation/task state
from student_agent.conversation_manager import (
    conversation_state,
    reset_state,
)

# ==========================================================
# FLASK APP
# ==========================================================

app = Flask(__name__)

# ==========================================================
# CONFIGURATION
# ==========================================================

UPLOAD_FOLDER = "uploads"

IMAGE_FOLDER = os.path.join(
    UPLOAD_FOLDER,
    "images"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

os.makedirs(
    IMAGE_FOLDER,
    exist_ok=True
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["IMAGE_FOLDER"] = IMAGE_FOLDER

# ==========================================================
# COMMAND DETECTION
# ==========================================================

def is_new_task_command(message):
    """
    Detect commands that should start a completely new task.

    This prevents an active interview from treating commands
    such as 'Create notes on OS' as an interview answer.
    """

    msg = message.lower().strip()

    task_commands = [
        "create notes",
        "generate notes",
        "make notes",

        "create quiz",
        "generate quiz",
        "make quiz",

        "create flashcards",
        "generate flashcards",
        "make flashcards",

        "study plan",
        "give me a study plan",

        "coding help",
        "help me with coding",

        "start interview",
        "begin interview",
        "mock interview",
        "start java interview",
        "start python interview",
        "start dsa interview",
        "start dbms interview",
        "start ai interview",
        "start machine learning interview",
        "start os interview",
        "start operating system interview",
        "start cn interview",
        "start computer networks interview",
    ]

    return any(
        command in msg
        for command in task_commands
    )


def reset_active_tasks():
    """
    Safely reset an old task before starting a new one.

    Important:
    We do NOT reset the state for ordinary interview answers.
    """

    # Reset interview
    interview_state["active"] = False
    interview_state["subject"] = ""
    interview_state["question_number"] = 0
    interview_state["questions"] = []
    interview_state["scores"] = []

    # Reset multi-step task state
    try:
        reset_state()
    except Exception as e:
        print(
            "TASK RESET WARNING:",
            e
        )


# ==========================================================
# HOME
# ==========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ==========================================================
# CHAT
# ==========================================================

@app.route(
    "/chat",
    methods=["POST"]
)
def chat():

    try:

        data = request.get_json(
            silent=True
        )

        if not data:

            return jsonify({
                "reply":
                    "Please send a message."
            }), 400

        message = str(
            data.get(
                "message",
                ""
            )
        ).strip()

        if not message:

            return jsonify({
                "reply":
                    "Please enter a message."
            }), 400

        print(
            f"\nUSER: {message}"
        )

        # ==================================================
        # IMPORTANT TASK SWITCHING
        # ==================================================
        #
        # If the user explicitly asks for a new task while
        # an interview is active, do NOT evaluate that text
        # as an interview answer.
        #
        # Example:
        #
        # Interview Question:
        # "What is polymorphism?"
        #
        # User:
        # "Create notes on Operating Systems"
        #
        # This must start Notes, not become an interview
        # answer.
        # ==================================================

        if is_new_task_command(message):

            reset_active_tasks()

            print(
                "TASK SWITCH: previous task cleared."
            )

        # ==================================================
        # PROCESS MESSAGE
        # ==================================================

        reply = process_message(
            message
        )

        if reply is None:

            reply = (
                "I'm not sure how to handle that yet. "
                "Please try asking your question again."
            )

        print(
            "BOT:",
            str(reply)[:300]
        )

        return jsonify({
            "reply": reply
        })

    except Exception as e:

        print(
            "CHAT ERROR:",
            repr(e)
        )

        return jsonify({
            "reply":
                "❌ Server error. Please try again."
        }), 500


# ==========================================================
# UPLOAD PDF
# ==========================================================

@app.route(
    "/upload",
    methods=["POST"]
)
def upload_pdf():

    try:

        if "pdf" not in request.files:

            return jsonify({
                "message":
                    "No PDF selected."
            }), 400

        pdf = request.files["pdf"]

        if pdf.filename == "":

            return jsonify({
                "message":
                    "Please select a PDF."
            }), 400

        filename = secure_filename(
            pdf.filename
        )

        if not filename.lower().endswith(
            ".pdf"
        ):

            return jsonify({
                "message":
                    "Only PDF files are allowed."
            }), 400

        save_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        pdf.save(
            save_path
        )

        print(
            f"\nPDF uploaded: {filename}"
        )

        # Extract text
        pdf_text = extract_pdf_text(
            save_path
        )

        if not pdf_text or not pdf_text.strip():

            return jsonify({
                "message":
                    "The PDF does not contain readable text."
            }), 400

        # Save PDF text
        save_pdf_text(
            pdf_text
        )

        # Index PDF
        rag_engine.load_pdf(
            filename,
            pdf_text
        )

        print(
            f"{filename} indexed successfully."
        )

        return jsonify({
            "message":
                f"{filename} uploaded and indexed successfully."
        })

    except Exception as e:

        print(
            "PDF UPLOAD ERROR:",
            repr(e)
        )

        return jsonify({
            "message":
                f"PDF upload failed: {str(e)}"
        }), 500


# ==========================================================
# IMAGE UPLOAD
# ==========================================================

@app.route(
    "/upload-image",
    methods=["POST"]
)
def upload_image():

    try:

        # --------------------------------------------------
        # Check image
        # --------------------------------------------------

        if "image" not in request.files:

            return jsonify({
                "message":
                    "No image selected."
            }), 400

        image = request.files["image"]

        if image.filename == "":

            return jsonify({
                "message":
                    "Please select an image."
            }), 400

        # --------------------------------------------------
        # Secure filename
        # --------------------------------------------------

        filename = secure_filename(
            image.filename
        )

        # --------------------------------------------------
        # Allowed formats
        # --------------------------------------------------

        allowed_extensions = {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp"
        }

        extension = os.path.splitext(
            filename
        )[1].lower()

        if extension not in allowed_extensions:

            return jsonify({
                "message":
                    "Supported images: JPG, JPEG, PNG, WEBP."
            }), 400

        # --------------------------------------------------
        # Save image
        # --------------------------------------------------

        save_path = os.path.join(
            app.config["IMAGE_FOLDER"],
            filename
        )

        image.save(
            save_path
        )

        print(
            f"\nImage uploaded: {filename}"
        )

        # --------------------------------------------------
        # Read image
        # --------------------------------------------------

        with open(
            save_path,
            "rb"
        ) as image_file:

            image_bytes = image_file.read()

        if not image_bytes:

            return jsonify({
                "message":
                    "The uploaded image is empty."
            }), 400

        # --------------------------------------------------
        # Base64
        # --------------------------------------------------

        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        print(
            "Image converted to Base64 successfully."
        )

        # --------------------------------------------------
        # Gemma Vision
        # --------------------------------------------------

        response = ollama.chat(

            model="gemma3",

            messages=[

                {
                    "role": "user",

                    "content": """
Analyze the uploaded image.

If it contains:

- text
- questions
- diagrams
- code
- mathematical problems
- charts
- educational content

explain it clearly and directly.

If there is a question in the image,
answer the question directly.

Give a concise but useful student-friendly
answer.

Do not invent information that cannot
be seen in the image.
""",

                    "images": [
                        image_base64
                    ]
                }

            ]

        )

        # --------------------------------------------------
        # Extract response
        # --------------------------------------------------

        reply = (
            response
            .get("message", {})
            .get("content", "")
        )

        if not reply:

            reply = (
                "I couldn't understand "
                "the uploaded image."
            )

        print(
            "Image analyzed successfully."
        )

        return jsonify({

            "reply":
                reply,

            "filename":
                filename

        })

    except Exception as e:

        print(
            "IMAGE ERROR:",
            repr(e)
        )

        return jsonify({

            "message":
                f"Image processing failed: {str(e)}"

        }), 500


# ==========================================================
# LIST PDFs
# ==========================================================

@app.route(
    "/pdfs",
    methods=["GET"]
)
def list_pdfs():

    try:

        return jsonify({

            "pdfs":
                rag_engine.list_pdfs()

        })

    except Exception as e:

        print(
            "PDF LIST ERROR:",
            repr(e)
        )

        return jsonify({

            "pdfs": [],

            "error":
                str(e)

        }), 500


# ==========================================================
# DELETE PDF
# ==========================================================

@app.route(
    "/delete_pdf/<path:filename>",
    methods=["DELETE"]
)
def delete_pdf(filename):

    try:

        # Delete from RAG
        rag_engine.delete_pdf(
            filename
        )

        # Secure filename
        safe_filename = secure_filename(
            filename
        )

        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            safe_filename
        )

        if os.path.exists(
            file_path
        ):

            os.remove(
                file_path
            )

        return jsonify({

            "message":
                f"{filename} removed."

        })

    except Exception as e:

        print(
            "DELETE PDF ERROR:",
            repr(e)
        )

        return jsonify({

            "message":
                f"Delete failed: {str(e)}"

        }), 500


# ==========================================================
# CLEAR ALL PDFs
# ==========================================================

@app.route(
    "/clear_pdfs",
    methods=["POST"]
)
def clear_pdfs():

    try:

        # Clear RAG
        rag_engine.clear()

        # Clear saved PDF text
        clear_pdf_text()

        # Delete PDF files
        for filename in os.listdir(
            app.config["UPLOAD_FOLDER"]
        ):

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            if (
                os.path.isfile(file_path)
                and filename.lower().endswith(".pdf")
            ):

                try:

                    os.remove(
                        file_path
                    )

                except Exception as e:

                    print(
                        "PDF DELETE WARNING:",
                        e
                    )

        return jsonify({

            "message":
                "All PDFs cleared."

        })

    except Exception as e:

        print(
            "CLEAR PDF ERROR:",
            repr(e)
        )

        return jsonify({

            "message":
                f"Clear failed: {str(e)}"

        }), 500


# ==========================================================
# NEW CHAT
# ==========================================================

@app.route(
    "/new_chat",
    methods=["POST"]
)
def new_chat():

    try:

        # Stop interview
        interview_state["active"] = False
        interview_state["subject"] = ""
        interview_state["question_number"] = 0
        interview_state["questions"] = []
        interview_state["scores"] = []

        # Stop notes / quiz / flashcard task
        try:

            reset_state()

        except Exception as e:

            print(
                "Conversation reset warning:",
                e
            )

        # Clear PDF memory
        clear_pdf_text()

        return jsonify({

            "status":
                "success",

            "message":
                "New chat started."

        })

    except Exception as e:

        print(
            "NEW CHAT ERROR:",
            repr(e)
        )

        return jsonify({

            "status":
                "error",

            "message":
                str(e)

        }), 500


# ==========================================================
# HEALTH
# ==========================================================

@app.route(
    "/health",
    methods=["GET"]
)
def health():

    try:

        return jsonify({

            "status":
                "running",

            "interview_active":
                interview_state["active"],

            "current_interview_subject":
                interview_state["subject"],

            "current_question":
                interview_state["question_number"],

            "active_task":
                conversation_state.get(
                    "active_task"
                ),

            "task_step":
                conversation_state.get(
                    "step"
                ),

            "indexed_chunks":
                rag_engine.total_chunks(),

            "uploaded_pdfs":
                rag_engine.list_pdfs()

        })

    except Exception as e:

        return jsonify({

            "status":
                "error",

            "message":
                str(e)

        }), 500


# ==========================================================
# RUN
# ==========================================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False,

        use_reloader=False

    )