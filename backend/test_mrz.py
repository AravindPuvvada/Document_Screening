from pathlib import Path

from Document_Screening_app.ocr.extractor import extract_text
from Document_Screening_app.mrz.parser import parse_mrz_from_ocr


# =========================================================
# IMAGE LOCATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

IMAGE_PATH = (
    BASE_DIR
    / "test_images"
    / "passport.png"
)


# =========================================================
# START
# =========================================================

print("\n========================================")
print("          OCR + MRZ TEST")
print("========================================")


# =========================================================
# CHECK IMAGE
# =========================================================

if not IMAGE_PATH.exists():

    print("\nERROR: Passport image not found.")

    print(
        f"\nExpected location:\n{IMAGE_PATH}"
    )

    raise SystemExit(1)


print(
    f"\nImage:\n{IMAGE_PATH}"
)


# =========================================================
# OCR
# =========================================================

print("\nRunning PaddleOCR...")

try:

    ocr_result = extract_text(
        str(IMAGE_PATH)
    )

except Exception as error:

    print("\nOCR ERROR:")
    print(error)

    raise SystemExit(1)


print("\nOCR completed.")

print(
    f"Detected text lines: "
    f"{len(ocr_result['text'])}"
)


# =========================================================
# DISPLAY OCR TEXT
# =========================================================

print("\n========== RAW OCR TEXT ==========\n")

for index, text in enumerate(
    ocr_result["text"],
    start=1
):

    confidence = ocr_result["confidence"][
        index - 1
    ]

    print(
        f"{index:02d}. "
        f"{text} "
        f"| confidence: {confidence:.2f}"
    )


# =========================================================
# MRZ
# =========================================================

print("\nSearching for passport MRZ...")

mrz_result = parse_mrz_from_ocr(
    ocr_result["text"]
)


# =========================================================
# MRZ ERROR
# =========================================================

if not mrz_result["success"]:

    print("\n========== MRZ RESULT ==========")

    print(
        "\nMRZ ERROR:"
    )

    print(
        mrz_result["error"]
    )

    raise SystemExit(1)


# =========================================================
# MRZ DATA
# =========================================================

data = mrz_result["data"]


print("\n========== MRZ RESULT ==========\n")

print(
    f"Document Type   : "
    f"{data['document_type']}"
)

print(
    f"Issuing Country : "
    f"{data['issuing_country']}"
)

print(
    f"Passport Number : "
    f"{data['passport_number']}"
)

print(
    f"Surname         : "
    f"{data['surname']}"
)

print(
    f"Given Names     : "
    f"{data['given_names']}"
)

print(
    f"Nationality     : "
    f"{data['nationality']}"
)

print(
    f"Date of Birth   : "
    f"{data['date_of_birth']}"
)

print(
    f"Sex             : "
    f"{data['sex']}"
)

print(
    f"Date of Expiry  : "
    f"{data['date_of_expiry']}"
)

print(
    f"Personal Number : "
    f"{data['personal_number']}"
)


# =========================================================
# RAW MRZ
# =========================================================

print("\n---------- RAW MRZ ----------")

print(
    f"Line 1 : {data['raw_mrz'][0]}"
)

print(
    f"Line 2 : {data['raw_mrz'][1]}"
)


# =========================================================
# VALIDATION
# =========================================================

validation = data["validation"]


print("\n---------- VALIDATION ----------")

print(
    f"Passport Number : "
    f"{validation['passport_number_check']}"
)

print(
    f"Date of Birth   : "
    f"{validation['date_of_birth_check']}"
)

print(
    f"Date of Expiry  : "
    f"{validation['date_of_expiry_check']}"
)

print(
    f"Personal Number : "
    f"{validation['personal_number_check']}"
)

print(
    f"Final Check     : "
    f"{validation['final_check']}"
)

print(
    f"\nMRZ VALID       : "
    f"{validation['mrz_valid']}"
)


# =========================================================
# END
# =========================================================

print("\n========================================")
print("             TEST COMPLETED")
print("========================================")