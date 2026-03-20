import pdfplumber
import io

class ResumeParser:
    @staticmethod
    def parse_pdf(file_bytes: bytes) -> str:
        """Extract text from a PDF file."""
        text = ""
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            raise e
        return text.strip()
        
resume_parser = ResumeParser()
