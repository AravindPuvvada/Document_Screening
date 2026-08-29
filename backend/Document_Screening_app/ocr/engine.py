from paddleocr import PaddleOCR


# Load the pretrained PaddleOCR model once.
# This model performs text detection and text recognition.
ocr_engine = PaddleOCR(
    lang="en"
)