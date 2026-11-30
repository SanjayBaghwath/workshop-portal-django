import os
from django.core.exceptions import ValidationError

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB


def validate_profile_image(image):
    ext = os.path.splitext(image.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            "Unsupported image format. Please upload a JPG, JPEG, PNG, or WEBP file."
        )
    if image.size > MAX_IMAGE_SIZE_BYTES:
        raise ValidationError("Profile image must be 2 MB or smaller.")