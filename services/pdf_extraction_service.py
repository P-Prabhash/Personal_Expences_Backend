import fitz  # PyMuPDF
from utils.logger import logger

class PDFExtractionService:
    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> str:
        """Extracts text from all pages of a PDF document using PyMuPDF."""
        extracted_text = []
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                if text:
                    extracted_text.append(text)
            doc.close()
            return "\n".join(extracted_text)
        except Exception as e:
            logger.error(f"PyMuPDF PDF extraction failed for {pdf_path}: {str(e)}")
            return ""
