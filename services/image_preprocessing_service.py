import cv2
import numpy as np
from PIL import Image
from utils.logger import logger

class ImagePreprocessingService:
    @staticmethod
    def preprocess_image_for_ocr(image_path: str) -> np.ndarray | None:
        """Applies grayscale conversion, thresholding, and noise reduction using OpenCV for Tesseract OCR."""
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                logger.error(f"Failed to read image at {image_path}")
                return None

            # 1. Grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # 2. Denoising
            denoised = cv2.fastNlMeansDenoising(gray, h=10)

            # 3. Adaptive Thresholding / Otsu
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            return thresh
        except Exception as e:
            logger.error(f"Image preprocessing exception for {image_path}: {str(e)}")
            return None
