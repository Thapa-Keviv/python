from PyPDF2 import PdfReader
from gtts import gTTS
from transformers import pipeline

# Load summarizer once (so it doesn’t reload every request)
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def get_text_from_pdf(pdf_path):
    text = ""
    reader = PdfReader(pdf_path)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def create_summary(text, length="medium"):
    if length == "short":
        min_len, max_len = 50, 100
    elif length == "long":
        min_len, max_len = 200, 400
    else:
        min_len, max_len = 100, 200

    # Handle long text (truncate if too large)
    if len(text) > 3000:
        text = text[:3000]

    summary = summarizer(text, max_length=max_len, min_length=min_len, do_sample=False)
    return summary[0]['summary_text']

def save_as_audio(text, file_name, lang="en"):
    tts = gTTS(text=text, lang=lang)
    tts.save(file_name)
