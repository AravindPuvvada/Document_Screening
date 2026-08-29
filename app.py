import json
import shutil
import traceback
from pathlib import Path

from ai.ocr.ocr_pipeline import OCRPipeline
from ai.extraction.mrz_extraction import parse_mrz
from ai.document_validation.passport_detector import detect_passport


PASSPORT_FOLDER = Path("test_data/passports")
RESULTS_FOLDER = Path("results")


def get_image_for_processing(source_path: str) -> Path:
    """
    If the image is already inside test_data/passports,
    use it directly.

    Otherwise, copy it into test_data/passports.
    """

    source = Path(source_path)

    if not source.exists():
        raise FileNotFoundError(
            f"Image not found: {source}"
        )

    allowed_extensions = [
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".webp"
    ]

    if source.suffix.lower() not in allowed_extensions:
        raise ValueError(
            f"Unsupported image format: {source.suffix}"
        )

    PASSPORT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    source = source.resolve()
    destination_folder = PASSPORT_FOLDER.resolve()

    # Already inside passport folder
    if source.parent == destination_folder:
        print(f"\nUsing existing image: {source}")
        return source

    # Copy from another location
    destination = destination_folder / source.name

    shutil.copy2(source, destination)

    print(f"\nImage copied to: {destination}")

    return destination


def main():

    print("\n" + "=" * 50)
    print("      AI DOCUMENT SCREENING SYSTEM")
    print("=" * 50)

    image_path = input(
        "\nEnter document image path: "
    ).strip().strip('"')

    try:

        # ==========================================
        # IMAGE
        # ==========================================

        saved_image = get_image_for_processing(
            image_path
        )

        # ==========================================
        # OCR
        # ==========================================

        print("\nRunning OCR...")

        ocr_pipeline = OCRPipeline()

        ocr_result = ocr_pipeline.process(
            str(saved_image)
        )

        print("\n" + "=" * 50)
        print("             OCR RESULT")
        print("=" * 50)

        print(
            f"\nStatus     : "
            f"{ocr_result['status']}"
        )

        print(
            f"Confidence : "
            f"{ocr_result['confidence'] * 100:.2f}%"
        )

        print("\nExtracted Text:")
        print("-" * 50)

        print(
            ocr_result["text"]
        )

        print("-" * 50)

        # ==========================================
        # DOCUMENT TYPE DETECTION
        # ==========================================

        print("\n" + "=" * 50)
        print("       DOCUMENT TYPE DETECTION")
        print("=" * 50)

        document_result = detect_passport(
            ocr_result["text"]
        )

        print(
            f"\nDocument Type : "
            f"{document_result['document_type']}"
        )

        print(
            f"Confidence    : "
            f"{document_result['confidence'] * 100:.2f}%"
        )

        print(
            f"Status        : "
            f"{document_result['status']}"
        )

        print("\nDetection Reasons:")

        if document_result["reasons"]:

            for reason in document_result["reasons"]:
                print(f"  - {reason}")

        else:
            print("  - No passport indicators found")

        # ==========================================
        # MRZ
        # ==========================================

        print("\n" + "=" * 50)
        print("             MRZ RESULT")
        print("=" * 50)

        if document_result["is_passport"]:

            mrz_result = parse_mrz(
                ocr_result["text"]
            )

            if mrz_result["status"] == "success":

                print(
                    f"\nPassport Number : "
                    f"{mrz_result['passport_number']}"
                )

                print(
                    f"Surname         : "
                    f"{mrz_result['surname']}"
                )

                print(
                    f"Given Names     : "
                    f"{mrz_result['given_names']}"
                )

                print(
                    f"Nationality     : "
                    f"{mrz_result['nationality']}"
                )

                print(
                    f"Date of Birth   : "
                    f"{mrz_result['date_of_birth']}"
                )

                print(
                    f"Sex             : "
                    f"{mrz_result['sex']}"
                )

                print(
                    f"Date of Expiry  : "
                    f"{mrz_result['date_of_expiry']}"
                )

                print("\nMRZ Validation:")
                print("-" * 50)

                for key, value in mrz_result["validation"].items():

                    print(
                        f"{key:20}: {value}"
                    )

            else:

                print(
                    f"\nMRZ extraction failed: "
                    f"{mrz_result['message']}"
                )

        else:

            mrz_result = {
                "status": "not_applicable",
                "message": (
                    "Document is not identified "
                    "as a passport"
                )
            }

            print(
                "\nMRZ processing skipped."
            )

        # ==========================================
        # SAVE RESULT
        # ==========================================

        final_result = {
            "image": str(saved_image),
            "document_detection": document_result,
            "ocr": ocr_result,
            "mrz": mrz_result
        }

        RESULTS_FOLDER.mkdir(
            parents=True,
            exist_ok=True
        )

        output_file = (
            RESULTS_FOLDER /
            f"{saved_image.stem}_result.json"
        )

        with open(
            output_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                final_result,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nFinal result saved to: "
            f"{output_file}"
        )

    except Exception as e:

        print("\n" + "=" * 50)
        print("              ERROR")
        print("=" * 50)

        print(
            f"\nError message: {e}"
        )

        print("\nFULL TRACEBACK:")
        print("-" * 50)

        traceback.print_exc()

        print("-" * 50)


if __name__ == "__main__":
    main()