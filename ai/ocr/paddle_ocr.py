import json

from paddleocr import PaddleOCR


class PaddleOCRExtractor:

    def __init__(self):

        self.ocr = PaddleOCR(
            lang="en"
        )

    def extract_text(self, image_path: str):

        results = self.ocr.predict(
            image_path
        )

        extracted = []

        for result in results:

            result_data = result.json

            if callable(result_data):
                result_data = result_data()

            if isinstance(result_data, str):
                result_data = json.loads(
                    result_data
                )

            if (
                isinstance(result_data, dict)
                and "res" in result_data
            ):
                result_data = result_data["res"]

            texts = result_data.get(
                "rec_texts",
                []
            )

            scores = result_data.get(
                "rec_scores",
                []
            )

            for text, score in zip(
                texts,
                scores
            ):

                extracted.append({
                    "text": str(text),
                    "confidence": float(score)
                })

        return extracted