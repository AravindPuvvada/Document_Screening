from .engine import ocr_engine


def extract_text(image_path):
    """
    Extract text from an image using the pretrained PaddleOCR model.

    Args:
        image_path (str): Path to the input image.

    Returns:
        dict:
            text: list of detected text
            confidence: list of confidence scores
    """

    results = ocr_engine.predict(image_path)

    extracted_text = []
    confidence_scores = []

    for result in results:

        # PaddleOCR result contains recognized text
        texts = result["rec_texts"]

        # PaddleOCR result contains confidence scores
        scores = result["rec_scores"]

        for text, score in zip(texts, scores):

            extracted_text.append(str(text))
            confidence_scores.append(float(score))

    return {
        "text": extracted_text,
        "confidence": confidence_scores
    }