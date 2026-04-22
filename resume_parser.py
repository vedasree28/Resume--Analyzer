from pdfminer.high_level import extract_text

def extract_resume_text(uploaded_file):
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())
    
    text = extract_text("temp.pdf")
    return text