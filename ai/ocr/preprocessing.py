from pathlib import Path

import cv2


MAX_WIDTH = 2500
MAX_HEIGHT = 2500


def preprocess_image(image_path: str) -> str:
    """
    Resize very large images before OCR.

    Keeps the original aspect ratio.
    Returns the path of the processed image.
    """

    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    image = cv2.imread(str(path))

    if image is None:
        raise ValueError(
            f"Unable to read image: {image_path}"
        )

    height, width = image.shape[:2]

    print(f"\nOriginal image size: {width} x {height}")

    # Check whether resizing is required
    if width <= MAX_WIDTH and height <= MAX_HEIGHT:
        print("Image size is suitable for OCR.")
        return str(path)

    # Calculate scale while keeping aspect ratio
    scale = min(
        MAX_WIDTH / width,
        MAX_HEIGHT / height
    )

    new_width = int(width * scale)
    new_height = int(height * scale)

    resized = cv2.resize(
        image,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )

    # Save processed image
    processed_dir = Path("results/processed")
    processed_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    processed_path = (
        processed_dir /
        f"{path.stem}_processed.png"
    )

    cv2.imwrite(
        str(processed_path),
        resized
    )

    print(
        f"Resized image: "
        f"{new_width} x {new_height}"
    )

    print(
        f"Processed image saved to: "
        f"{processed_path}"
    )

    return str(processed_path)