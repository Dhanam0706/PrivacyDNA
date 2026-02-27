from PyPDF2 import PdfReader
from reportlab.pdfgen import canvas
import io


def extract_text_from_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text


def create_safe_txt(text):
    return text.encode("utf-8")


def create_safe_pdf(text):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(50, 800, text)
    c.save()
    buffer.seek(0)
    return buffer