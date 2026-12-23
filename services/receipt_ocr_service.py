import pytesseract
from PIL import Image
from flask import current_app
from services.image_preprocessing_service import ImagePreprocessingService
from utils.logger import logger

class ReceiptOCRService:
    @staticmethod
    def extract_text_from_image(image_path: str) -> str:
        """Extracts text from receipt image using OpenCV preprocessing and Tesseract OCR."""
        try:
            tesseract_cmd = current_app.config.get('TESSERACT_CMD')
            if tesseract_cmd:
                pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

            # 1. Preprocess with OpenCV
            processed_img = ImagePreprocessingService.preprocess_image_for_ocr(image_path)

            if processed_img is not None:
                text = pytesseract.image_to_string(processed_img, config='--psm 6')
                if text and len(text.strip()) > 10:
                    return text.strip()

            # Fallback to direct Pillow image reading if OpenCV preprocessing produces empty result
            pil_img = Image.open(image_path)
            text = pytesseract.image_to_string(pil_img)
            return text.strip() if text else ""
        except Exception as e:
            logger.error(f"Tesseract OCR extraction failed for {image_path}: {str(e)}")
            return ""
