import time
import ollama

from .memory import add_message, get_history
from .rag_manager import rag_engine
from .mcp.server import mcp_server

from .tools import (
    current_time,
    motivation,
    study_plan,
    read_pdf,
)

from .handlers.quiz_handler import handle_quiz
from .handlers.notes_handler import handle_notes
from .handlers.flashcard_handler import handle_flashcards
from .handlers.coding_handler import handle_coding

from .handlers.interview_handler import (
    handle_interview,
    interview_state,
)

from .conversation_manager import (
    reset_state,
    conversation_state,
)


# ==========================================================
# CONFIGURATION
# ==========================================================

OLLAMA_MODEL = "llama3.2:1b"


FAST_OLLAMA_OPTIONS = {
    "temperature": 0.2,
    "num_ctx": 4096,
    "num_predict": 500,
}


FULL_OLLAMA_OPTIONS = {
    "temperature": 0.2,
    "num_ctx": 8192,
    "num_predict": 1000,
}


# ==========================================================
# RESPONSE CONTINUATION CONFIGURATION
# ==========================================================

MAX_CONTINUATIONS = 5


# ==========================================================
# ENTIRE PDF STATE
# ==========================================================

entire_pdf_state = {
    "active": False,
    "document": "",
    "position": 0,
    "part_number": 0,
    "pdf_name": "",
}


# ==========================================================
# COMMAND DETECTION
# ==========================================================

def is_notes_command(msg):

    return any(
        command in msg
        for command in [
            "create notes",
            "generate notes",
            "make notes",
            "write notes",
        ]
    )


def is_quiz_command(msg):

    return any(
        command in msg
        for command in [
            "create quiz",
            "generate quiz",
            "make quiz",
            "start quiz",
        ]
    )


def is_flashcard_command(msg):

    return any(
        command in msg
        for command in [
            "create flashcards",
            "generate flashcards",
            "make flashcards",
        ]
    )


def is_study_plan_command(msg):

    return any(
        command in msg
        for command in [
            "study plan",
            "give me a study plan",
            "make a study plan",
        ]
    )


def is_coding_command(msg):

    return any(
        command in msg
        for command in [
            "coding help",
            "help me with coding",
        ]
    )


def is_interview_command(msg):

    return any(
        command in msg
        for command in [
            "start interview",
            "begin interview",
            "mock interview",
            "practice interview",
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
    )


# ==========================================================
# ENTIRE PDF REQUEST DETECTION
# ==========================================================

def is_entire_pdf_request(message):

    msg = message.lower().strip()

    entire_keywords = [
        "explain my entire pdf",
        "explain entire pdf",
        "explain the entire pdf",
        "explain my full pdf",
        "explain full pdf",
        "explain the full pdf",
        "explain complete pdf",
        "explain the complete pdf",
        "explain my uploaded pdf",
        "explain the uploaded pdf",
        "explain entire document",
        "explain full document",
        "explain my entire document",
        "explain complete document",
        "complete explanation of pdf",
        "full explanation of pdf",
        "explain my whole pdf",
        "explain whole pdf",
        "explain this entire pdf",
        "explain everything from the pdf",
        "explain everything from pdf",
        "explain everything from the uploaded pdf",
        "explain everything from the document",
        "explain the whole document",
        "entire pdf explanation",
        "full pdf explanation",
    ]

    return any(
        keyword in msg
        for keyword in entire_keywords
    )


# ==========================================================
# CONTINUE REQUEST DETECTION
# ==========================================================

def is_continue_request(message):

    msg = message.lower().strip()

    continue_words = [
        "continue",
        "continue pdf",
        "continue explanation",
        "next",
        "next part",
        "next section",
        "go ahead",
        "go on",
        "yes continue",
        "continue please",
        "show next",
        "proceed",
    ]

    return msg in continue_words


# ==========================================================
# PDF QUESTION DETECTION
# ==========================================================

def should_use_rag(message):

    msg = message.lower().strip()

    explicit_pdf_keywords = [
        "from the pdf",
        "from pdf",
        "from the uploaded pdf",
        "from uploaded pdf",
        "in the pdf",
        "in this pdf",
        "according to the pdf",
        "according to pdf",
        "from the document",
        "from document",
        "from the uploaded document",
        "in the document",
        "in this document",
        "according to the document",
        "uploaded pdf",
        "uploaded document",
        "uploaded file",
        "based on the pdf",
        "based on the document",
        "my pdf",
        "this pdf",
        "my document",
        "this document",
        "the uploaded pdf",
        "the uploaded document",
        "the file i uploaded",
    ]

    if any(
        keyword in msg
        for keyword in explicit_pdf_keywords
    ):
        return True

    explain_words = [
        "explain",
        "briefly explain",
        "explain briefly",
        "summarize",
        "summary",
        "what does it say",
        "what is explained",
    ]

    uploaded_reference_words = [
        "uploaded",
        "pdf",
        "document",
        "file",
    ]

    has_explain_intent = any(
        word in msg
        for word in explain_words
    )

    has_uploaded_reference = any(
        word in msg
        for word in uploaded_reference_words
    )

    return (
        has_explain_intent
        and has_uploaded_reference
    )


# ==========================================================
# CHECK WHETHER PDF EXISTS
# ==========================================================

def has_uploaded_documents():

    try:

        total_chunks = rag_engine.total_chunks()

        return total_chunks > 0

    except Exception as e:

        print(
            "RAG STATUS ERROR:",
            repr(e)
        )

        return False


# ==========================================================
# GET ACTIVE PDF SAFELY
# ==========================================================

def get_active_pdf():

    try:

        if hasattr(
            rag_engine,
            "get_active_pdf"
        ):

            active_pdf = (
                rag_engine.get_active_pdf()
            )

            return active_pdf or ""

    except Exception as e:

        print(
            "ACTIVE PDF ERROR:",
            repr(e)
        )

    return ""


# ==========================================================
# STOP ENTIRE PDF
# ==========================================================

def stop_entire_pdf():

    entire_pdf_state["active"] = False

    entire_pdf_state["document"] = ""

    entire_pdf_state["position"] = 0

    entire_pdf_state["part_number"] = 0

    entire_pdf_state["pdf_name"] = ""


# ==========================================================
# STOP INTERVIEW
# ==========================================================

def stop_interview():

    interview_state["active"] = False

    interview_state["subject"] = ""

    interview_state["question_number"] = 0

    interview_state["questions"] = []

    interview_state["scores"] = []


# ==========================================================
# STOP PREVIOUS TASK
# ==========================================================

def stop_previous_task():

    stop_interview()

    stop_entire_pdf()

    try:

        reset_state()

    except Exception as e:

        print(
            "STATE RESET WARNING:",
            repr(e)
        )


# ==========================================================
# SAVE CONVERSATION
# ==========================================================

def save_conversation(
    user_message,
    assistant_reply
):

    try:

        add_message(
            "user",
            user_message
        )

        add_message(
            "assistant",
            assistant_reply
        )

    except Exception as e:

        print(
            "MEMORY SAVE ERROR:",
            repr(e)
        )


# ==========================================================
# GET RECENT HISTORY
# ==========================================================

def get_recent_history():

    try:

        history = get_history()

        if not history:

            return []

        return history[-8:]

    except Exception as e:

        print(
            "MEMORY ERROR:",
            repr(e)
        )

        return []


# ==========================================================
# BUILD NORMAL CHAT HISTORY
# ==========================================================

def build_chat_messages(
    history,
    message
):

    messages = [
        {
            "role": "system",
            "content": """
You are a helpful AI Student Assistant.

Rules:

1. Answer clearly and directly.

2. Use the previous conversation when the
user asks a follow-up question.

3. Do not ignore important context from
recent messages.

4. Do not invent facts.

5. If you are uncertain about a current
or time-sensitive fact, say that you may
not have current information instead of
guessing.

6. Use simple student-friendly language.

7. Do not unnecessarily refuse harmless
questions about public figures, politics,
education, technology, or general knowledge.

8. Keep simple answers concise, but explain
when the user asks for an explanation.
""",
        }
    ]

    for item in history:

        role = str(
            item.get(
                "role",
                ""
            )
        )

        content = str(
            item.get(
                "content",
                ""
            )
        ).strip()

        if role not in [
            "user",
            "assistant",
        ]:
            continue

        if not content:
            continue

        # Prevent a huge previous PDF answer
        # from filling the context window.
        if len(content) > 1200:

            content = (
                content[:1200]
                + "\n[Previous message shortened]"
            )

        messages.append(
            {
                "role": role,
                "content": content,
            }
        )

    messages.append(
        {
            "role": "user",
            "content": message,
        }
    )

    return messages


# ==========================================================
# OLLAMA RESPONSE HELPER
#
# Automatically continues if generation stops
# because the model reaches its output limit.
# ==========================================================

def generate_with_continuation(
    messages,
    options,
    label="OLLAMA"
):

    complete_reply = ""

    current_messages = list(messages)

    for attempt in range(
        MAX_CONTINUATIONS + 1
    ):

        try:

            response = ollama.chat(

                model=OLLAMA_MODEL,

                messages=current_messages,

                options=options,

                keep_alive="30m",
            )

        except Exception as e:

            print(
                f"{label} ERROR:",
                repr(e)
            )

            if complete_reply.strip():

                return complete_reply.strip()

            return ""

        message_data = (
            response.get(
                "message",
                {}
            )
        )

        piece = (
            message_data
            .get(
                "content",
                ""
            )
            .strip()
        )

        if piece:

            if complete_reply:

                complete_reply += "\n\n"

            complete_reply += piece

        done_reason = (
            response.get(
                "done_reason",
                ""
            )
        )

        print(
            f"{label} DONE REASON:",
            done_reason
        )

        # Normal completion
        if done_reason != "length":

            break

        # Safety check
        if attempt >= MAX_CONTINUATIONS:

            break

        print(
            f"{label} >>> CONTINUING RESPONSE"
        )

        current_messages.append(
            {
                "role": "assistant",
                "content": piece,
            }
        )

        current_messages.append(
            {
                "role": "user",
                "content": """
Continue exactly from where you stopped.

Do not repeat previous content.

Finish the explanation naturally.

Continue only the same topic.
""",
            }
        )

    return complete_reply.strip()


# ==========================================================
# FAST NORMAL CHAT
# ==========================================================

def fast_chat(message):

    start_time = time.time()

    print(
        "⚡ FAST CHAT >>> LLAMA"
    )

    history = get_recent_history()

    messages = build_chat_messages(
        history,
        message
    )

    reply = generate_with_continuation(

        messages=messages,

        options=FAST_OLLAMA_OPTIONS,

        label="FAST CHAT",
    )

    end_time = time.time()

    print(
        f"⚡ FAST CHAT TIME: "
        f"{end_time - start_time:.2f} seconds"
    )

    if not reply:

        return (
            "Sorry, I couldn't generate "
            "a response. Please try again."
        )

    return reply


# ==========================================================
# BUILD RAG QUERY
# ==========================================================

def build_rag_query(
    history,
    message
):

    parts = []

    # Keep the RAG query focused.
    # Only recent USER context is important.

    for item in history[-4:]:

        role = str(
            item.get(
                "role",
                ""
            )
        )

        content = str(
            item.get(
                "content",
                ""
            )
        ).strip()

        if not content:
            continue

        if len(content) > 600:

            content = content[:600]

        parts.append(
            f"{role}: {content}"
        )

    parts.append(
        f"user: {message}"
    )

    return "\n".join(parts)


# ==========================================================
# RETRIEVE PDF CONTEXT
# ==========================================================

def get_pdf_context(
    message,
    history
):

    if not has_uploaded_documents():

        print(
            "RAG >>> NO DOCUMENTS"
        )

        return ""

    start_time = time.time()

    try:

        print(
            "RAG >>> RETRIEVING"
        )

        rag_query = build_rag_query(
            history,
            message
        )

        active_pdf = get_active_pdf()

        print(
            f"RAG >>> ACTIVE PDF: "
            f"{active_pdf}"
        )

        context = ""

        # Try filename-aware retrieval first.

        if active_pdf:

            try:

                context = rag_engine.retrieve(

                    rag_query,

                    filename=active_pdf,

                    top_k=5,
                )

            except TypeError:

                print(
                    "RAG >>> filename parameter "
                    "not supported"
                )

        # Fallback retrieval

        if not context:

            try:

                context = rag_engine.retrieve(
                    rag_query
                )

            except TypeError:

                context = rag_engine.retrieve(
                    rag_query,
                    top_k=5,
                )

        end_time = time.time()

        print(
            f"⏱ RAG TIME: "
            f"{end_time - start_time:.2f} seconds"
        )

        return context or ""

    except Exception as e:

        print(
            "RAG ERROR:",
            repr(e)
        )

        return ""


# ==========================================================
# PDF QUESTION CHAT
# ==========================================================

def full_chat(
    message,
    context
):

    start_time = time.time()

    if not context.strip():

        return (
            "I found that you are asking about "
            "the uploaded document, but I could not "
            "retrieve relevant content from it. "
            "Please try uploading the document again "
            "or ask the question with a specific topic "
            "from the document."
        )

    messages = [

        {
            "role": "system",

            "content": """
You are an AI Student Assistant.

The user is asking about an uploaded PDF or
document.

You MUST answer using ONLY the PDF context
provided below.

STRICT RULES:

1. Do not invent another document.

2. Do not assume the PDF is about a different
project or subject.

3. Do not use unrelated general knowledge as
if it came from the PDF.

4. If the answer is missing from the retrieved
context, clearly say:
"The requested information was not found in
the retrieved document content."

5. Preserve the actual terminology and topic
of the uploaded document.

6. Explain in simple student-friendly language.

7. If the user asks for a brief explanation,
give a brief explanation.

8. Do not say that you cannot access the PDF
when PDF context has been provided.

9. Never hallucinate document titles, project
names, authors, or sections.
""",
        },

        {
            "role": "system",

            "content": (
                "UPLOADED DOCUMENT CONTEXT:\n\n"
                + context
            ),
        },

        {
            "role": "user",

            "content": message,
        },
    ]

    print(
        "📄 OLLAMA >>> PDF RESPONSE"
    )

    reply = generate_with_continuation(

        messages=messages,

        options=FULL_OLLAMA_OPTIONS,

        label="PDF CHAT",
    )

    end_time = time.time()

    print(
        f"📄 PDF CHAT TIME: "
        f"{end_time - start_time:.2f} seconds"
    )

    if not reply:

        return (
            "Sorry, I couldn't generate "
            "the PDF response."
        )

    return reply


# ==========================================================
# GET ENTIRE PDF DOCUMENT
#
# This version DOES NOT depend only on one method.
# It tries multiple possible methods from rag_manager.
# ==========================================================

def get_entire_pdf_document():

    active_pdf = get_active_pdf()

    print(
        f"ENTIRE PDF >>> ACTIVE PDF: "
        f"{active_pdf}"
    )

    try:

        # --------------------------------------------------
        # Method 1
        # --------------------------------------------------

        if hasattr(
            rag_engine,
            "get_full_document"
        ):

            try:

                if active_pdf:

                    document = (
                        rag_engine.get_full_document(
                            active_pdf
                        )
                    )

                else:

                    document = (
                        rag_engine.get_full_document()
                    )

                if document:

                    return str(document)

            except Exception as e:

                print(
                    "get_full_document ERROR:",
                    repr(e)
                )

        # --------------------------------------------------
        # Method 2
        # --------------------------------------------------

        if hasattr(
            rag_engine,
            "get_document_text"
        ):

            try:

                if active_pdf:

                    document = (
                        rag_engine.get_document_text(
                            active_pdf
                        )
                    )

                else:

                    document = (
                        rag_engine.get_document_text()
                    )

                if document:

                    return str(document)

            except Exception as e:

                print(
                    "get_document_text ERROR:",
                    repr(e)
                )

        # --------------------------------------------------
        # Method 3
        # Look for chunks stored inside the engine
        # --------------------------------------------------

        possible_attributes = [

            "chunks",

            "documents",

            "document_chunks",

            "texts",

            "all_chunks",
        ]

        for attribute in possible_attributes:

            if not hasattr(
                rag_engine,
                attribute
            ):
                continue

            try:

                data = getattr(
                    rag_engine,
                    attribute
                )

                if isinstance(
                    data,
                    dict
                ):

                    if (
                        active_pdf
                        and active_pdf in data
                    ):

                        data = data[active_pdf]

                    else:

                        # Combine dictionary values
                        data = list(
                            data.values()
                        )

                if not data:
                    continue

                collected = []

                if isinstance(
                    data,
                    str
                ):

                    return data

                for item in data:

                    if isinstance(
                        item,
                        str
                    ):

                        collected.append(
                            item
                        )

                    elif isinstance(
                        item,
                        dict
                    ):

                        # Filter by filename when available

                        item_filename = (
                            item.get(
                                "filename",
                                ""
                            )
                        )

                        if (
                            active_pdf
                            and item_filename
                            and item_filename != active_pdf
                        ):

                            continue

                        text = (
                            item.get("text")
                            or item.get("content")
                            or item.get("page_content")
                            or ""
                        )

                        if text:

                            collected.append(
                                str(text)
                            )

                    else:

                        # LangChain-style document

                        if hasattr(
                            item,
                            "page_content"
                        ):

                            collected.append(
                                str(
                                    item.page_content
                                )
                            )

                if collected:

                    document = "\n\n".join(
                        collected
                    )

                    if document.strip():

                        return document

            except Exception as e:

                print(
                    f"ATTRIBUTE ERROR {attribute}:",
                    repr(e)
                )

        # --------------------------------------------------
        # Method 4
        # Last fallback: retrieve a very broad context
        # --------------------------------------------------

        try:

            if active_pdf:

                document = rag_engine.retrieve(

                    "Give all available document content "
                    "in order.",

                    filename=active_pdf,

                    top_k=100,
                )

            else:

                document = rag_engine.retrieve(
                    "Give all available document content.",
                    top_k=100,
                )

            if document:

                return str(document)

        except Exception as e:

            print(
                "FULL RETRIEVAL FALLBACK ERROR:",
                repr(e)
            )

    except Exception as e:

        print(
            "FULL PDF ERROR:",
            repr(e)
        )

    return ""


# ==========================================================
# FIND SAFE PDF BREAK POINT
#
# Prevents splitting in the middle of a sentence.
# ==========================================================

def get_pdf_chunk_end(
    document,
    start_position,
    chunk_size
):

    target = min(
        start_position + chunk_size,
        len(document)
    )

    if target >= len(document):

        return len(document)

    search_start = max(
        start_position,
        target - 1500
    )

    break_characters = [

        "\n\n",

        "\n",

        ". ",

        "? ",

        "! ",
    ]

    best_position = -1

    for separator in break_characters:

        position = document.rfind(
            separator,
            search_start,
            target
        )

        if position > best_position:

            best_position = position

    if best_position > start_position:

        return (
            best_position + 1
        )

    return target


# ==========================================================
# EXPLAIN ONE PDF PART
# ==========================================================

def explain_pdf_part():

    if not entire_pdf_state["active"]:

        return (
            "There is no active PDF explanation. "
            "Please ask me to explain your entire "
            "uploaded PDF first."
        )

    document = (
        entire_pdf_state["document"]
    )

    position = (
        entire_pdf_state["position"]
    )

    if position >= len(document):

        stop_entire_pdf()

        return (
            "🎉 The entire uploaded document "
            "has already been explained."
        )

    # Smaller chunks are more reliable
    # for llama3.2:1b.

    CHUNK_SIZE = 4000

    end_position = get_pdf_chunk_end(

        document,

        position,

        CHUNK_SIZE
    )

    document_part = document[
        position:end_position
    ].strip()

    if not document_part:

        entire_pdf_state[
            "position"
        ] = end_position

        return explain_pdf_part()

    entire_pdf_state[
        "part_number"
    ] += 1

    part_number = (
        entire_pdf_state[
            "part_number"
        ]
    )

    print(
        f"\n📚 ENTIRE PDF >>> PART "
        f"{part_number}"
    )

    print(
        f"📚 PDF CHARACTERS: "
        f"{len(document_part)}"
    )

    messages = [

        {
            "role": "system",

            "content": """
You are explaining ONE PART of an uploaded
PDF for a student.

Explain ONLY the PDF content supplied below.

Rules:

1. Cover all important concepts present in
this section.

2. Do not change the subject.

3. Do not invent content from another document.

4. Use clear headings.

5. Use simple student-friendly language.

6. Explain definitions clearly.

7. Explain processes step by step when present.

8. Explain comparisons when present.

9. Give short examples only when useful.

10. Do not skip the final sentences of the
provided section.

11. Finish the current section naturally.

12. Do not ask unnecessary questions.

13. Do not mention that you cannot access
the PDF.

14. If the answer becomes long, continue
explaining until this entire supplied section
is covered.
""",
        },

        {
            "role": "user",

            "content": (
                f"PDF PART {part_number}\n\n"
                "Explain the following content "
                "completely and clearly:\n\n"
                "--------------------------------\n\n"
                + document_part
            ),
        },
    ]

    start_time = time.time()

    reply = generate_with_continuation(

        messages=messages,

        options=FULL_OLLAMA_OPTIONS,

        label=f"PDF PART {part_number}",
    )

    end_time = time.time()

    print(
        f"📚 PDF PART TIME: "
        f"{end_time - start_time:.2f} seconds"
    )

    if not reply:

        return (
            "I couldn't generate this PDF section. "
            "Please type CONTINUE to try again."
        )

    # Only move after successful explanation.

    entire_pdf_state[
        "position"
    ] = end_position

    if end_position < len(document):

        reply += (

            "\n\n---\n\n"

            f"📖 **Part {part_number} completed.**\n\n"

            "Type **CONTINUE** to get "
            "the next part."
        )

    else:

        reply += (

            "\n\n---\n\n"

            "🎉 **Final part completed.**\n\n"

            "The entire uploaded document "
            "has now been covered."
        )

        stop_entire_pdf()

    return reply


# ==========================================================
# START ENTIRE PDF EXPLANATION
# ==========================================================

def start_entire_pdf_explanation():

    print(
        "\n📚 ENTIRE PDF MODE >>> ACTIVATED"
    )

    if not has_uploaded_documents():

        return (
            "❌ Please upload a PDF or document first.\n\n"
            "Then ask me:\n"
            "**Explain everything from the uploaded PDF**"
        )

    active_pdf = get_active_pdf()

    document = get_entire_pdf_document()

    if not document.strip():

        return (
            "❌ I detected an uploaded document, but "
            "I could not extract the complete text from "
            "the RAG system.\n\n"
            "Your rag_manager needs to expose the stored "
            "document text or chunks for complete PDF "
            "explanation."
        )

    entire_pdf_state["active"] = True

    entire_pdf_state["document"] = document

    entire_pdf_state["position"] = 0

    entire_pdf_state["part_number"] = 0

    entire_pdf_state["pdf_name"] = (
        active_pdf or ""
    )

    print(
        f"📚 ACTIVE PDF: {active_pdf}"
    )

    print(
        f"📚 TOTAL PDF SIZE: "
        f"{len(document)} characters"
    )

    return explain_pdf_part()


# ==========================================================
# ACTIVE TASK CHECK
# ==========================================================

def has_active_task():

    try:

        return bool(
            conversation_state.get(
                "active_task"
            )
        )

    except Exception:

        return False


# ==========================================================
# HANDLE ACTIVE TASKS
# ==========================================================

def handle_active_task(message):

    notes = handle_notes(
        message
    )

    if notes is not None:

        return notes

    quiz = handle_quiz(
        message
    )

    if quiz is not None:

        return quiz

    flashcards = handle_flashcards(
        message
    )

    if flashcards is not None:

        return flashcards

    coding = handle_coding(
        message
    )

    if coding is not None:

        return coding

    return None


# ==========================================================
# SMALL FACTUAL OVERRIDES
#
# This protects known common local questions that
# llama3.2:1b was repeatedly answering incorrectly.
# ==========================================================

def handle_known_facts(message):

    msg = message.lower().strip()

    kcr_questions = [

        "who is kcr",

        "who is kcr?",

        "who is k chandrashekar rao",

        "who is k chandrasekhar rao",
    ]

    if msg in kcr_questions:

        return (
            "KCR stands for **K. Chandrashekar Rao**. "
            "He is an Indian politician and the former "
            "Chief Minister of Telangana. He served as "
            "Telangana's Chief Minister from 2014 to 2023."
        )

    telangana_cm_questions = [

        "chief minister of telangana",

        "who is the chief minister of telangana",

        "telangana chief minister",

        "chief minister of telanagana",

        "chief minister of telengana",
    ]

    if msg in telangana_cm_questions:

        return (
            "The Chief Minister of Telangana is "
            "**A. Revanth Reddy**."
        )

    return None


# ==========================================================
# MAIN ROUTER
# ==========================================================

def process_message(message):

    total_start_time = time.time()

    msg = message.lower().strip()

    # ======================================================
    # EMPTY
    # ======================================================

    if not msg:

        return (
            "Please enter a message."
        )

    # ======================================================
    # GREETING
    # ======================================================

    greetings = [

        "hi",
        "hello",
        "hey",
        "hii",
        "heyy",
        "good morning",
        "good afternoon",
        "good evening",
    ]

    if msg in greetings:

        reply = """
👋 Hello!

I'm your AI Student Assistant.

I can help you with:

📘 Notes
❓ Quizzes
📄 PDF Questions
📚 Complete PDF Explanation
📇 Flashcards
📅 Study Plans
💻 Coding
🎯 Interview Preparation
🧠 AI & Machine Learning
🖼 Image Questions

Feel free to ask me anything!
""".strip()

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # KNOWN FACTUAL QUESTIONS
    # ======================================================

    known_fact = handle_known_facts(
        message
    )

    if known_fact is not None:

        save_conversation(
            message,
            known_fact
        )

        return known_fact

    # ======================================================
    # CONTINUE ENTIRE PDF
    # ======================================================

    if (
        entire_pdf_state["active"]
        and is_continue_request(message)
    ):

        print(
            "ROUTER >>> CONTINUE PDF"
        )

        reply = explain_pdf_part()

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # ENTIRE PDF
    # ======================================================

    if is_entire_pdf_request(message):

        print(
            "ROUTER >>> ENTIRE PDF REQUEST"
        )

        stop_previous_task()

        reply = (
            start_entire_pdf_explanation()
        )

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # NEW INTERVIEW
    # ======================================================

    if is_interview_command(msg):

        print(
            "ROUTER >>> NEW INTERVIEW"
        )

        stop_previous_task()

        return handle_interview(
            message
        )

    # ======================================================
    # NEW NOTES
    # ======================================================

    if is_notes_command(msg):

        print(
            "ROUTER >>> NEW NOTES"
        )

        stop_previous_task()

        result = handle_notes(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # NEW QUIZ
    # ======================================================

    if is_quiz_command(msg):

        print(
            "ROUTER >>> NEW QUIZ"
        )

        stop_previous_task()

        result = handle_quiz(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # NEW FLASHCARDS
    # ======================================================

    if is_flashcard_command(msg):

        print(
            "ROUTER >>> NEW FLASHCARDS"
        )

        stop_previous_task()

        result = handle_flashcards(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # STUDY PLAN
    # ======================================================

    if is_study_plan_command(msg):

        print(
            "ROUTER >>> STUDY PLAN"
        )

        stop_previous_task()

        subject = msg

        subject = subject.replace(
            "give me a study plan",
            ""
        )

        subject = subject.replace(
            "make a study plan",
            ""
        )

        subject = subject.replace(
            "study plan",
            ""
        )

        subject = subject.strip()

        if subject.startswith("for "):

            subject = subject[4:].strip()

        if not subject:

            subject = "General"

        return study_plan(
            subject
        )

    # ======================================================
    # CODING
    # ======================================================

    if is_coding_command(msg):

        print(
            "ROUTER >>> NEW CODING TASK"
        )

        stop_previous_task()

        result = handle_coding(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # ACTIVE INTERVIEW
    # ======================================================

    if interview_state["active"]:

        print(
            "ROUTER >>> INTERVIEW ANSWER"
        )

        result = handle_interview(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # ACTIVE TASK
    # ======================================================

    if has_active_task():

        print(
            "ROUTER >>> ACTIVE TASK"
        )

        result = handle_active_task(
            message
        )

        if result is not None:

            return result

    # ======================================================
    # CALCULATOR
    # ======================================================

    math_operators = [

        "+",
        "-",
        "*",
        "/",
        "%",
        "**",
    ]

    has_digit = any(
        char.isdigit()
        for char in message
    )

    if (
        has_digit
        and any(
            operator in message
            for operator in math_operators
        )
    ):

        try:

            result = mcp_server.execute(

                "calculator",

                message
            )

            if result.get("status") == "success":

                reply = (
                    f"Answer: "
                    f"{result.get('result')}"
                )

                save_conversation(
                    message,
                    reply
                )

                return reply

            return result.get(
                "message",
                "Unable to calculate."
            )

        except Exception as e:

            print(
                "CALCULATOR ERROR:",
                repr(e)
            )

    # ======================================================
    # CURRENT TIME
    # ======================================================

    if (
        msg == "time"
        or "current time" in msg
        or "what time" in msg
    ):

        reply = current_time()

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # MOTIVATION
    # ======================================================

    if (
        "motivate" in msg
        or "motivation" in msg
    ):

        reply = motivation()

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # DIRECT PDF COMMAND
    # ======================================================

    if ".pdf" in msg:

        return read_pdf(
            message
        )

    # ======================================================
    # NORMAL PDF / DOCUMENT QUESTION
    # ======================================================

    if should_use_rag(message):

        print(
            "ROUTER >>> PDF QUESTION"
        )

        if not has_uploaded_documents():

            reply = (
                "I couldn't find an uploaded document. "
                "Please upload a PDF or document first."
            )

            save_conversation(
                message,
                reply
            )

            return reply

        recent_history = (
            get_recent_history()
        )

        context = get_pdf_context(

            message,

            recent_history
        )

        reply = full_chat(

            message,

            context
        )

        save_conversation(
            message,
            reply
        )

        return reply

    # ======================================================
    # FAST NORMAL CHAT
    # ======================================================

    reply = fast_chat(
        message
    )

    save_conversation(
        message,
        reply
    )

    total_end_time = time.time()

    print(
        f"⚡ TOTAL RESPONSE TIME: "
        f"{total_end_time - total_start_time:.2f} seconds"
    )

    return reply