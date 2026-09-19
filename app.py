from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    redirect,
    url_for,
    session
)

from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)

from werkzeug.utils import secure_filename
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import os
import base64
import secrets
import time
import ollama


# ==========================================================
# WARM UP OLLAMA MODEL
# ==========================================================

try:

    ollama.chat(
        model="gemma3",
        messages=[
            {
                "role": "user",
                "content": "Hello"
            }
        ],
        keep_alive="30m"
    )

    print(
        "Ollama model warmed up successfully!"
    )

except Exception as e:

    print(
        "Ollama warmup warning:",
        repr(e)
    )


# ==========================================================
# PROJECT IMPORTS
# ==========================================================

from database import get_db_connection

from student_agent.router import process_message

from student_agent.pdf_tools import (
    extract_pdf_text
)

from student_agent.pdf_memory import (
    save_pdf_text,
    clear_pdf_text
)

from student_agent.rag_manager import (
    rag_engine
)

from student_agent.handlers.interview_handler import (
    interview_state
)

from student_agent.conversation_manager import (
    conversation_state,
    reset_state
)


# ==========================================================
# APP
# ==========================================================

app = Flask(__name__)


app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "ai-student-assistant-secret-key"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ==========================================================
# FILE CONFIGURATION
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
# LOGIN MANAGER
# ==========================================================

login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "login"


@login_manager.unauthorized_handler
def unauthorized():

    api_routes = (
        "/chat",
        "/new_chat",
        "/upload",
        "/upload-image",
        "/pdfs",
        "/delete_pdf",
        "/clear_pdfs",
        "/auth/status"
    )


    if request.path.startswith(api_routes):

        return jsonify({
            "message": "Authentication required."
        }), 401


    return redirect(
        url_for("login")
    )


# ==========================================================
# USER MODEL
# ==========================================================

class User(UserMixin):

    def __init__(
        self,
        user_id,
        name,
        email,
        password_hash
    ):

        self.id = user_id

        self.name = name

        self.email = email

        self.password_hash = password_hash


# ==========================================================
# LOAD USER
# ==========================================================

@login_manager.user_loader
def load_user(user_id):

    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )


        row = cursor.fetchone()


        if row is None:

            return None


        return User(
            user_id=row[0],
            name=row[1],
            email=row[2],
            password_hash=row[3]
        )


    except Exception as e:

        print(
            "LOAD USER ERROR:",
            repr(e)
        )

        return None


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# CHAT SESSION HELPERS
# ==========================================================

def create_chat_session():

    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        for _ in range(20):

            chat_id = (
                secrets.randbelow(
                    2_000_000_000
                ) + 1
            )


            cursor.execute(
                """
                SELECT id
                FROM chat_sessions
                WHERE id = %s
                LIMIT 1
                """,
                (chat_id,)
            )


            existing_chat = cursor.fetchone()


            if existing_chat is not None:

                continue


            cursor.execute(
                """
                INSERT INTO chat_sessions
                (
                    id,
                    user_id
                )
                VALUES
                (
                    %s,
                    %s
                )
                """,
                (
                    chat_id,
                    current_user.id
                )
            )


            connection.commit()


            print(
                f"CHAT SESSION CREATED: "
                f"user={current_user.email}, "
                f"chat_id={chat_id}"
            )


            return chat_id


        raise RuntimeError(
            "Could not create a unique chat session."
        )


    except Exception:

        if connection:

            connection.rollback()

        raise


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# VERIFY CHAT SESSION
# ==========================================================

def chat_session_exists(chat_id):

    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT id
            FROM chat_sessions
            WHERE id = %s
              AND user_id = %s
            LIMIT 1
            """,
            (
                chat_id,
                current_user.id
            )
        )


        result = cursor.fetchone()


        return result is not None


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# GET CURRENT CHAT ID
# ==========================================================

def get_current_chat_id():

    chat_id = session.get(
        "chat_id"
    )


    if chat_id is not None:

        try:

            chat_id = int(chat_id)


            if chat_session_exists(chat_id):

                return chat_id


        except Exception as e:

            print(
                "CHAT SESSION CHECK WARNING:",
                repr(e)
            )


    chat_id = create_chat_session()


    session["chat_id"] = chat_id

    session.modified = True


    return chat_id


# ==========================================================
# START NEW CHAT
# ==========================================================

def start_new_chat_session():

    chat_id = create_chat_session()


    session["chat_id"] = chat_id

    session.modified = True


    return chat_id


# ==========================================================
# NO CACHE
# ==========================================================

@app.after_request
def add_no_cache_headers(response):

    if request.path in (
        "/",
        "/login",
        "/signup",
        "/register"
    ):

        response.headers["Cache-Control"] = (
            "no-store, no-cache, "
            "must-revalidate, max-age=0"
        )

        response.headers["Pragma"] = (
            "no-cache"
        )

        response.headers["Expires"] = "0"


    return response


# ==========================================================
# HOME
# ==========================================================

@app.route(
    "/",
    methods=["GET"]
)
def home():

    if not current_user.is_authenticated:

        print(
            "UNAUTHENTICATED USER -> LOGIN PAGE"
        )

        return redirect(
            url_for("login")
        )


    print(
        "OPENING CHAT FOR:",
        current_user.email
    )


    try:

        get_current_chat_id()


    except Exception as e:

        print(
            "CHAT SESSION WARNING:",
            repr(e)
        )


    return render_template(
        "index.html",
        user_id=current_user.id,
        user_name=current_user.name,
        user_email=current_user.email
    )


# ==========================================================
# SIGNUP
# ==========================================================

@app.route(
    "/signup",
    methods=[
        "GET",
        "POST"
    ]
)
def signup():

    if current_user.is_authenticated:

        return redirect(
            url_for("home")
        )


    if request.method == "GET":

        return render_template(
            "signup.html"
        )


    name = request.form.get(
        "name",
        ""
    ).strip()


    email = request.form.get(
        "email",
        ""
    ).strip().lower()


    password = request.form.get(
        "password",
        ""
    )


    confirm_password = request.form.get(
        "confirm_password",
        ""
    )


    if not name:

        return render_template(
            "signup.html",
            error="Please enter your name.",
            name=name,
            email=email
        )


    if not email:

        return render_template(
            "signup.html",
            error="Please enter your email.",
            name=name,
            email=email
        )


    if not password:

        return render_template(
            "signup.html",
            error="Please enter a password.",
            name=name,
            email=email
        )


    if len(password) < 6:

        return render_template(
            "signup.html",
            error=(
                "Password must contain "
                "at least 6 characters."
            ),
            name=name,
            email=email
        )


    if password != confirm_password:

        return render_template(
            "signup.html",
            error="Passwords do not match.",
            name=name,
            email=email
        )


    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE email = %s
            """,
            (email,)
        )


        if cursor.fetchone():

            return render_template(
                "signup.html",
                error=(
                    "An account with this email "
                    "already exists. Please login."
                ),
                name=name,
                email=email
            )


        password_hash = (
            generate_password_hash(
                password
            )
        )


        cursor.execute(
            """
            INSERT INTO users
            (
                name,
                email,
                password_hash
            )
            VALUES
            (
                %s,
                %s,
                %s
            )
            RETURNING id
            """,
            (
                name,
                email,
                password_hash
            )
        )


        user_id = cursor.fetchone()[0]


        connection.commit()


        user = User(
            user_id=user_id,
            name=name,
            email=email,
            password_hash=password_hash
        )


        login_user(user)


        start_new_chat_session()


        print(
            "NEW USER CREATED:",
            email
        )


        return redirect(
            url_for("home")
        )


    except Exception as e:

        if connection:

            connection.rollback()


        print(
            "SIGNUP ERROR:",
            repr(e)
        )


        return render_template(
            "signup.html",
            error=(
                "Unable to create account. "
                "Please try again."
            ),
            name=name,
            email=email
        )


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# REGISTER ALIAS
# ==========================================================

@app.route(
    "/register",
    methods=[
        "GET",
        "POST"
    ]
)
def register():

    return signup()


# ==========================================================
# LOGIN
# ==========================================================

@app.route(
    "/login",
    methods=[
        "GET",
        "POST"
    ]
)
def login():

    if current_user.is_authenticated:

        return redirect(
            url_for("home")
        )


    if request.method == "GET":

        return render_template(
            "login.html"
        )


    email = request.form.get(
        "email",
        ""
    ).strip().lower()


    password = request.form.get(
        "password",
        ""
    )


    if not email or not password:

        return render_template(
            "login.html",
            error=(
                "Please enter both "
                "email and password."
            ),
            email=email
        )


    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash
            FROM users
            WHERE email = %s
            """,
            (email,)
        )


        row = cursor.fetchone()


        if row is None:

            return render_template(
                "login.html",
                error=(
                    "Invalid email or password."
                ),
                email=email
            )


        (
            user_id,
            name,
            user_email,
            password_hash
        ) = row


        if not check_password_hash(
            password_hash,
            password
        ):

            return render_template(
                "login.html",
                error=(
                    "Invalid email or password."
                ),
                email=email
            )


        user = User(
            user_id=user_id,
            name=name,
            email=user_email,
            password_hash=password_hash
        )


        login_user(user)


        start_new_chat_session()


        print(
            "USER LOGIN:",
            user_email
        )


        return redirect(
            url_for("home")
        )


    except Exception as e:

        print(
            "LOGIN ERROR:",
            repr(e)
        )


        return render_template(
            "login.html",
            error=(
                "Login failed. "
                "Please try again."
            ),
            email=email
        )


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# LOGOUT
# ==========================================================

@app.route(
    "/logout",
    methods=[
        "GET",
        "POST"
    ]
)
@login_required
def logout():

    print(
        "USER LOGOUT:",
        current_user.email
    )


    session.pop(
        "chat_id",
        None
    )


    logout_user()


    return redirect(
        url_for("login")
    )


# ==========================================================
# AUTH STATUS
# ==========================================================

@app.route(
    "/auth/status",
    methods=["GET"]
)
def auth_status():

    if current_user.is_authenticated:

        return jsonify({
            "authenticated": True,
            "user": {
                "id": current_user.id,
                "name": current_user.name,
                "email": current_user.email
            }
        })


    return jsonify({
        "authenticated": False,
        "user": None
    })


# ==========================================================
# TASK DETECTION
# ==========================================================

def is_new_task_command(message):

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
        "start computer networks interview"
    ]


    return any(
        command in msg
        for command in task_commands
    )


# ==========================================================
# RESET ACTIVE TASKS
# ==========================================================

def reset_active_tasks():

    interview_state["active"] = False

    interview_state["subject"] = ""

    interview_state["question_number"] = 0

    interview_state["questions"] = []

    interview_state["scores"] = []


    try:

        reset_state()


    except Exception as e:

        print(
            "TASK RESET WARNING:",
            repr(e)
        )


# ==========================================================
# CHAT
# ==========================================================

@app.route(
    "/chat",
    methods=["POST"]
)
@login_required
def chat():

    connection = None

    cursor = None


    try:

        data = request.get_json(
            silent=True
        )


        if not data:

            return jsonify({
                "reply": (
                    "Please send a message."
                )
            }), 400


        message = str(
            data.get(
                "message",
                ""
            )
        ).strip()


        if not message:

            return jsonify({
                "reply": (
                    "Please enter a message."
                )
            }), 400


        # --------------------------------------------------
        # GET ACTIVE CHAT SESSION
        # --------------------------------------------------

        chat_id = get_current_chat_id()


        print(
            f"\nUSER "
            f"[{current_user.email}] "
            f"[CHAT {chat_id}]: "
            f"{message}"
        )


        # --------------------------------------------------
        # TASK SWITCH
        # --------------------------------------------------

        if is_new_task_command(message):

            reset_active_tasks()


            print(
                "TASK SWITCH: "
                "previous task cleared."
            )


        # --------------------------------------------------
        # PROCESS MESSAGE
        # --------------------------------------------------

        start_time = time.time()


        try:

            reply = process_message(
                message
            )


            end_time = time.time()


            print(
                f"⏱ AI RESPONSE TIME: "
                f"{end_time - start_time:.2f} "
                f"seconds"
            )


        except Exception as agent_error:

            print(
                "AGENT ERROR:",
                repr(agent_error)
            )


            return jsonify({
                "reply": (
                    "The AI agent could not "
                    "generate a response."
                ),
                "message": (
                    "AI agent error. "
                    "Check the Flask terminal."
                ),
                "chat_id": chat_id
            }), 500


        # --------------------------------------------------
        # EMPTY RESPONSE CHECK
        # --------------------------------------------------

        if (
            reply is None
            or not str(reply).strip()
        ):

            reply = (
                "I couldn't generate a response. "
                "Please try again."
            )


        print(
            "BOT:",
            str(reply)[:300]
        )


        # --------------------------------------------------
        # SAVE CHAT HISTORY
        # --------------------------------------------------

        connection = get_db_connection()

        cursor = connection.cursor()


        # Verify that chat session exists

        cursor.execute(
            """
            SELECT id
            FROM chat_sessions
            WHERE id = %s
              AND user_id = %s
            LIMIT 1
            """,
            (
                chat_id,
                current_user.id
            )
        )


        chat_session = cursor.fetchone()


        if chat_session is None:

            raise RuntimeError(
                f"Chat session {chat_id} "
                "does not exist."
            )


        # --------------------------------------------------
        # SAVE USER MESSAGE
        # --------------------------------------------------

        cursor.execute(
            """
            INSERT INTO chat_history
            (
                user_id,
                role,
                message,
                chat_id
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                current_user.id,
                "user",
                message,
                chat_id
            )
        )


        # --------------------------------------------------
        # SAVE ASSISTANT MESSAGE
        # --------------------------------------------------

        cursor.execute(
            """
            INSERT INTO chat_history
            (
                user_id,
                role,
                message,
                chat_id
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                current_user.id,
                "assistant",
                str(reply),
                chat_id
            )
        )


        connection.commit()


        return jsonify({
            "reply": str(reply),
            "chat_id": chat_id
        })


    except Exception as e:

        if connection:

            connection.rollback()


        print(
            "CHAT ERROR:",
            repr(e)
        )


        return jsonify({
            "reply": (
                "❌ Server error. "
                "Please try again."
            ),
            "message": str(e)
        }), 500


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# UPLOAD PDF
# ==========================================================

@app.route(
    "/upload",
    methods=["POST"]
)
@login_required
def upload_pdf():

    try:

        if "pdf" not in request.files:

            return jsonify({
                "message": (
                    "No PDF selected."
                )
            }), 400


        pdf = request.files["pdf"]


        if pdf.filename == "":

            return jsonify({
                "message": (
                    "Please select a PDF."
                )
            }), 400


        filename = secure_filename(
            pdf.filename
        )


        if not filename.lower().endswith(
            ".pdf"
        ):

            return jsonify({
                "message": (
                    "Only PDF files are allowed."
                )
            }), 400


        save_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )


        pdf.save(
            save_path
        )


        print(
            "PDF uploaded:",
            filename
        )


        pdf_text = extract_pdf_text(
            save_path
        )


        if (
            not pdf_text
            or not pdf_text.strip()
        ):

            return jsonify({
                "message": (
                    "The PDF does not "
                    "contain readable text."
                )
            }), 400


        save_pdf_text(
            pdf_text
        )


        rag_engine.load_pdf(
            filename,
            pdf_text
        )


        print(
            filename,
            "indexed successfully."
        )


        connection = None

        cursor = None


        try:

            connection = get_db_connection()

            cursor = connection.cursor()


            cursor.execute(
                """
                INSERT INTO uploaded_files
                (
                    user_id,
                    filename,
                    file_type
                )
                VALUES
                (
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    current_user.id,
                    filename,
                    "pdf"
                )
            )


            connection.commit()


        except Exception as db_error:

            if connection:

                connection.rollback()


            print(
                "FILE DATABASE WARNING:",
                repr(db_error)
            )


        finally:

            if cursor:

                cursor.close()


            if connection:

                connection.close()


        return jsonify({
            "message": (
                f"{filename} uploaded "
                "and indexed successfully."
            )
        })


    except Exception as e:

        print(
            "PDF UPLOAD ERROR:",
            repr(e)
        )


        return jsonify({
            "message": (
                f"PDF upload failed: {str(e)}"
            )
        }), 500


# ==========================================================
# IMAGE UPLOAD
# ==========================================================

@app.route(
    "/upload-image",
    methods=["POST"]
)
@login_required
def upload_image():

    try:

        if "image" not in request.files:

            return jsonify({
                "message": (
                    "No image selected."
                )
            }), 400


        image = request.files["image"]


        if image.filename == "":

            return jsonify({
                "message": (
                    "Please select an image."
                )
            }), 400


        filename = secure_filename(
            image.filename
        )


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
                "message": (
                    "Supported images: "
                    "JPG, JPEG, PNG, WEBP."
                )
            }), 400


        save_path = os.path.join(
            app.config["IMAGE_FOLDER"],
            filename
        )


        image.save(
            save_path
        )


        with open(
            save_path,
            "rb"
        ) as image_file:

            image_bytes = (
                image_file.read()
            )


        if not image_bytes:

            return jsonify({
                "message": (
                    "The uploaded image is empty."
                )
            }), 400


        image_base64 = (
            base64.b64encode(
                image_bytes
            ).decode(
                "utf-8"
            )
        )


        response = ollama.chat(
            model="gemma3",
            messages=[
                {
                    "role": "user",
                    "content": """
Analyze the uploaded image.

If it contains text, questions, diagrams, code,
mathematical problems, charts, or educational content,
explain it clearly and directly.

If there is a question in the image, answer it directly.

Give a concise but useful student-friendly answer.

Do not invent information that cannot be seen in the image.
""",
                    "images": [
                        image_base64
                    ]
                }
            ]
        )


        reply = (
            response
            .get(
                "message",
                {}
            )
            .get(
                "content",
                ""
            )
        )


        if not reply:

            reply = (
                "I couldn't understand "
                "the uploaded image."
            )


        return jsonify({
            "reply": reply,
            "filename": filename
        })


    except Exception as e:

        print(
            "IMAGE ERROR:",
            repr(e)
        )


        return jsonify({
            "message": (
                "Image processing failed: "
                f"{str(e)}"
            )
        }), 500


# ==========================================================
# LIST PDFs
# ==========================================================

@app.route(
    "/pdfs",
    methods=["GET"]
)
@login_required
def list_pdfs():

    try:

        return jsonify({
            "pdfs": rag_engine.list_pdfs()
        })


    except Exception as e:

        print(
            "PDF LIST ERROR:",
            repr(e)
        )


        return jsonify({
            "pdfs": [],
            "error": str(e)
        }), 500


# ==========================================================
# DELETE PDF
# ==========================================================

@app.route(
    "/delete_pdf/<path:filename>",
    methods=["DELETE"]
)
@login_required
def delete_pdf(filename):

    try:

        rag_engine.delete_pdf(
            filename
        )


        safe_filename = secure_filename(
            filename
        )


        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            safe_filename
        )


        if os.path.exists(file_path):

            os.remove(
                file_path
            )


        return jsonify({
            "message": (
                f"{filename} removed."
            )
        })


    except Exception as e:

        print(
            "DELETE PDF ERROR:",
            repr(e)
        )


        return jsonify({
            "message": (
                f"Delete failed: {str(e)}"
            )
        }), 500


# ==========================================================
# CLEAR PDFs
# ==========================================================

@app.route(
    "/clear_pdfs",
    methods=["POST"]
)
@login_required
def clear_pdfs():

    try:

        rag_engine.clear()


        clear_pdf_text()


        for filename in os.listdir(
            app.config["UPLOAD_FOLDER"]
        ):

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )


            if (
                os.path.isfile(file_path)
                and filename.lower().endswith(
                    ".pdf"
                )
            ):

                try:

                    os.remove(
                        file_path
                    )


                except Exception as e:

                    print(
                        "PDF DELETE WARNING:",
                        repr(e)
                    )


        return jsonify({
            "message": (
                "All PDFs cleared."
            )
        })


    except Exception as e:

        print(
            "CLEAR PDF ERROR:",
            repr(e)
        )


        return jsonify({
            "message": (
                f"Clear failed: {str(e)}"
            )
        }), 500


# ==========================================================
# CHAT SESSIONS
# ==========================================================

@app.route(
    "/chat/sessions",
    methods=["GET"]
)
@login_required
def chat_sessions():

    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT
                s.id AS chat_id,
                s.created_at AS started_at,
                MAX(h.created_at) AS last_message_at,
                COUNT(h.id) AS message_count,
                (
                    SELECT h2.message
                    FROM chat_history h2
                    WHERE h2.user_id = s.user_id
                      AND h2.chat_id = s.id
                      AND h2.role = 'user'
                    ORDER BY
                        h2.created_at ASC,
                        h2.id ASC
                    LIMIT 1
                ) AS title
            FROM chat_sessions s
            LEFT JOIN chat_history h
                ON h.chat_id = s.id
            WHERE s.user_id = %s
            GROUP BY
                s.id,
                s.user_id,
                s.created_at
            HAVING COUNT(h.id) > 0
            ORDER BY
                MAX(h.created_at) DESC
            """,
            (current_user.id,)
        )


        rows = cursor.fetchall()


        sessions = []


        for row in rows:

            (
                chat_id,
                started_at,
                last_message_at,
                message_count,
                title
            ) = row


            sessions.append({
                "chat_id": chat_id,
                "title": (
                    title
                    or "New Chat"
                ),
                "started_at": (
                    started_at.isoformat()
                    if started_at
                    else None
                ),
                "last_message_at": (
                    last_message_at.isoformat()
                    if last_message_at
                    else None
                ),
                "message_count": message_count
            })


        return jsonify({
            "sessions": sessions,
            "active_chat_id": (
                get_current_chat_id()
            )
        })


    except Exception as e:

        print(
            "CHAT SESSIONS ERROR:",
            repr(e)
        )


        return jsonify({
            "sessions": [],
            "message": str(e)
        }), 500


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# LOAD CHAT HISTORY
# ==========================================================

@app.route(
    "/chat/history/<int:chat_id>",
    methods=["GET"]
)
@login_required
def chat_history(chat_id):

    connection = None

    cursor = None


    try:

        connection = get_db_connection()

        cursor = connection.cursor()


        cursor.execute(
            """
            SELECT
                id,
                role,
                message,
                created_at
            FROM chat_history
            WHERE user_id = %s
              AND chat_id = %s
            ORDER BY
                created_at ASC,
                id ASC
            """,
            (
                current_user.id,
                chat_id
            )
        )


        rows = cursor.fetchall()


        if not rows:

            return jsonify({
                "message": (
                    "Chat session not found."
                ),
                "history": []
            }), 404


        session["chat_id"] = chat_id

        session.modified = True


        history = []


        for row in rows:

            history.append({
                "id": row[0],
                "role": row[1],
                "message": row[2],
                "created_at": (
                    row[3].isoformat()
                    if row[3]
                    else None
                )
            })


        return jsonify({
            "chat_id": chat_id,
            "history": history
        })


    except Exception as e:

        print(
            "CHAT HISTORY ERROR:",
            repr(e)
        )


        return jsonify({
            "message": (
                "Could not load chat history."
            ),
            "error": str(e)
        }), 500


    finally:

        if cursor:

            cursor.close()


        if connection:

            connection.close()


# ==========================================================
# NEW CHAT
# ==========================================================

@app.route(
    "/new_chat",
    methods=["POST"]
)
@login_required
def new_chat():

    try:

        interview_state["active"] = False

        interview_state["subject"] = ""

        interview_state["question_number"] = 0

        interview_state["questions"] = []

        interview_state["scores"] = []


        try:

            reset_state()


        except Exception as e:

            print(
                "CONVERSATION RESET WARNING:",
                repr(e)
            )


        clear_pdf_text()


        new_chat_id = (
            start_new_chat_session()
        )


        print(
            f"NEW CHAT: "
            f"user={current_user.email}, "
            f"chat_id={new_chat_id}"
        )


        return jsonify({
            "status": "success",
            "message": (
                "New chat started."
            ),
            "chat_id": new_chat_id
        })


    except Exception as e:

        print(
            "NEW CHAT ERROR:",
            repr(e)
        )


        return jsonify({
            "status": "error",
            "message": str(e)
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

            "status": "running",

            "authenticated": (
                current_user.is_authenticated
            ),

            "user": (
                {
                    "id": current_user.id,
                    "name": current_user.name,
                    "email": current_user.email
                }
                if current_user.is_authenticated
                else None
            ),

            "interview_active": (
                interview_state["active"]
            ),

            "current_interview_subject": (
                interview_state["subject"]
            ),

            "current_question": (
                interview_state["question_number"]
            ),

            "active_task": (
                conversation_state.get(
                    "active_task"
                )
            ),

            "task_step": (
                conversation_state.get(
                    "step"
                )
            ),

            "indexed_chunks": (
                rag_engine.total_chunks()
            ),

            "uploaded_pdfs": (
                rag_engine.list_pdfs()
            )
        })


    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ==========================================================
# START APPLICATION
# ==========================================================

if __name__ == "__main__":

    print(
        "\n🎓 AI STUDENT ASSISTANT"
    )

    print(
        "Starting server..."
    )

    print(
        "Open: http://127.0.0.1:5000"
    )

    print("")


    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )