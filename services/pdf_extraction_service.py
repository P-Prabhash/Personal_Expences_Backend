import fitz  # PyMuPDF
import os
from services.receipt_ocr_service import ReceiptOCRService
from utils.logger import logger

class PDFExtractionService:
    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> str:
        """Extracts text from all pages of a PDF document using PyMuPDF, with OCR fallback for scanned PDFs."""
        extracted_text = []
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                if text and len(text.strip()) > 10:
                    extracted_text.append(text)
                else:
                    # Fallback to rendering page as image and running OCR
                    pix = page.get_pixmap(dpi=150)
                    img_path = f"{pdf_path}_page_{page_num}.png"
                    pix.save(img_path)
                    ocr_text = ReceiptOCRService.extract_text_from_image(img_path)
                    if os.path.exists(img_path):
                        os.remove(img_path)
                    if ocr_text:
                        extracted_text.append(ocr_text)
            doc.close()
            return "\n".join(extracted_text)
        except Exception as e:
            logger.error(f"PDF extraction failed for {pdf_path}: {str(e)}")
            return ""
