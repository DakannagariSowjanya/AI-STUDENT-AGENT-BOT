from student_agent.pdf_tools import read_pdf

print("=" * 60)
print("TESTING PDF READER")
print("=" * 60)

text = read_pdf("uploads/sample.pdf")

print(text)