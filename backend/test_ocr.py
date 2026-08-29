from pathlib import Path

from Document_Screening_app.ocr.extractor import extract_text
from Document_Screening_app.ocr.preprocessing import validate_image


# --------------------------------------------------
# TEST IMAGE
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

IMAGE_PATH = BASE_DIR / "test_images" / "passport.png"


# --------------------------------------------------
# CHECK IMAGE EXISTS
# --------------------------------------------------

if not IMAGE_PATH.exists():

    print("\nERROR: Image not found!")
    print(f"Expected image location:\n{IMAGE_PATH}")
    exit(1)


# --------------------------------------------------
# VALIDATE IMAGE
# --------------------------------------------------

if not validate_image(str(IMAGE_PATH)):

    print("\nERROR: The file is not a valid image.")
    print(f"Image: {IMAGE_PATH}")
    exit(1)


# --------------------------------------------------
# RUN OCR
# --------------------------------------------------

print("\n========================================")
print("        DOCUMENT OCR STARTED")
print("========================================")

print(f"\nImage: {IMAGE_PATH}")

try:

    result = extract_text(str(IMAGE_PATH))

except Exception as error:

    print("\nOCR ERROR:")
    print(error)
    exit(1)


# --------------------------------------------------
# DISPLAY RESULT
# --------------------------------------------------

print("\n========== OCR RESULT ==========\n")


if not result["text"]:

    print("No text detected.")

else:

    for text, confidence in zip(
        result["text"],
        result["confidence"]
    ):

        print(
            f"{text} | confidence: {confidence:.2f}"
        )


print("\n================================")
print("          OCR COMPLETED")
print("================================")