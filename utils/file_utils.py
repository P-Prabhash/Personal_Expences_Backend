import os
import hashlib
from werkzeug.utils import secure_filename

# Supported document formats
ALLOWED_EXTENSIONS = {
    'xlsx',
    'pdf',
    'png',
    'jpg',
    'jpeg'
}


def allowed_file(filename: str) -> bool:
    """Validate uploaded file extension."""

    if not filename or '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS


def generate_safe_filename(
    original_filename: str,
    user_id: int
) -> str:
    """Generate a unique and safe filename."""

    clean_name = secure_filename(original_filename)

    ext = (
        clean_name.rsplit('.', 1)[1].lower()
        if '.' in clean_name
        else ''
    )

    filename_hash = hashlib.md5(
        f"{user_id}_{original_filename}_{os.urandom(8)}"
        .encode('utf-8')
    ).hexdigest()[:10]

    return (
        f"user_{user_id}_{filename_hash}.{ext}"
        if ext
        else f"user_{user_id}_{filename_hash}"
    )


def compute_file_hash(filepath: str) -> str:
    """Calculate SHA-256 hash for duplicate detection."""

    hasher = hashlib.sha256()

    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)

    return hasher.hexdigest()