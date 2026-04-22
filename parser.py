import PyPDF2
import docx

def extract_text(file):
    text = ""

    try:
        # 📄 PDF Handling
        if file.type == "application/pdf":
            pdf = PyPDF2.PdfReader(file)
            
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:  # avoid NoneType error
                    text += page_text + "\n"

        # 📄 DOCX Handling
        
        elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            doc = docx.Document(file)
            text = "\n".join([para.text for para in doc.paragraphs if para.text])

        else:
            return "Unsupported file format"

    except Exception as e:
        return f"Error reading file: {str(e)}"

    return text.strip()