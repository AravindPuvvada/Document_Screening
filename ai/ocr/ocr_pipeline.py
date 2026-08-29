from .preprocessing import preprocess_image
from .paddle_ocr import PaddleOCRExtractor


class OCRPipeline:

    def __init__(self):
        self.extractor = PaddleOCRExtractor()

    def process(self, image_path: str) -> dict:

        # -----------------------------
        # PREPROCESS / RESIZE
        # -----------------------------

        processed_image = preprocess_image(
            image_path
        )

        # -----------------------------
        # OCR
        # -----------------------------

        results = self.extractor.extract_text(
            processed_image
        )

        if not results:

            return {
                "status": "failed",
                "image": image_path,
                "processed_image": processed_image,
                "text": "",
                "confidence": 0.0,
                "detections": []
            }

        full_text = "\n".join(
            item["text"]
            for item in results
        )

        average_confidence = (
            sum(
                item["confidence"]
                for item in results
            )
            / len(results)
        )

        return {
            "status": "success",
            "image": image_path,
            "processed_image": processed_image,
            "text": full_text,
            "confidence": round(
                average_confidence,
                4
            ),
            "detections": results
        }