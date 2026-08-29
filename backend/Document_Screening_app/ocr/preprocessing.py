from PIL import Image


def validate_image(image_path):
    """
    Check whether the supplied file is a valid image.
    """

    try:
        image = Image.open(image_path)
        image.verify()
        return True

    except Exception:
        return False