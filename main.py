from student_agent.pdf_tools import extract_pdf_text

pdf_path = "uploads/sample.pdf"

text = extract_pdf_text(pdf_path)

print("=" * 60)
print("TESTING PDF READER")
print("=" * 60)
print(text)