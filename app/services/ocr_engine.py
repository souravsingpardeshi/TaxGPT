import pdfplumber

class OCREngine:
    @staticmethod
    def extract_text(file_path: str) -> str:
        text_content = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text_content.append(page.extract_text() or "")
            return "\n".join(text_content)
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
