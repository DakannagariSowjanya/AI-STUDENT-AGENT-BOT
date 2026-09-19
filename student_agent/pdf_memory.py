"""
Stores the currently uploaded PDF text.
"""

pdf_text = ""


def save_pdf_text(text):
    global pdf_text
    pdf_text = text


def get_pdf_text():
    return pdf_text


def clear_pdf_text():
    global pdf_text
    pdf_text = ""