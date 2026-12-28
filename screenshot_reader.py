import pytesseract
from PIL import Image, ImageOps, ImageStat


def read_screenshot(file):
    """Return the text that is visible in a screenshot."""
    image = ImageOps.exif_transpose(Image.open(file)).convert("L")   # black and white

    if ImageStat.Stat(image).mean[0] < 128:    # dark mode: turn it into dark text on white
        image = ImageOps.invert(image)

    if image.width < 1000:                     # small text is hard to read, so enlarge it
        image = image.resize((1000, round(image.height * 1000 / image.width)))

    return pytesseract.image_to_string(image).strip()
