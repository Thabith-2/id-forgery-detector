import io

from PIL import Image, UnidentifiedImageError


async def validate_image(file):
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise ValueError("Invalid file type")

    contents = await file.read()

    try:
        image = Image.open(io.BytesIO(contents))
        image.load()
        return image
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValueError("Corrupted image") from None