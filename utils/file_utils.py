import os
import hashlib
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_safe_filename(original_filename: str, user_id: int) -> str:
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    clean_name = secure_filename(original_filename)
    filename_hash = hashlib.md5(f"{user_id}_{original_filename}_{os.urandom(8)}".encode('utf-8')).hexdigest()[:10]
    return f"user_{user_id}_{filename_hash}.{ext}" if ext else f"user_{user_id}_{filename_hash}"

def compute_file_hash(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    return hasher.hexdigest()
