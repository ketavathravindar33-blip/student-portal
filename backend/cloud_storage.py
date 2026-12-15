import os
import uuid

from dotenv import load_dotenv
from supabase import create_client


# -------------------------
# ENVIRONMENT CONFIGURATION
# -------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL")

# Support either variable name
SUPABASE_KEY = (
    os.getenv("SUPABASE_SECRET_KEY")
    or os.getenv("SUPABASE_KEY")
)

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing from .env")


# -------------------------
# SUPABASE CONNECTION
# -------------------------

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# -------------------------
# STORAGE CONFIGURATION
# -------------------------

BUCKET_NAME = "study-materials"

ALLOWED_EXTENSIONS = {
    "pdf",
    "mp4",
    "mov",
    "avi"
}


# -------------------------
# UPLOAD FILE
# -------------------------

def upload_file(file, folder="notes"):

    if not file or not file.filename:
        raise ValueError("Please select a file")

    extension = file.filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type")

    filename = f"{uuid.uuid4()}.{extension}"

    file_path = f"{folder}/{filename}"

    content_type = (
        file.mimetype
        or "application/octet-stream"
    )

    file_data = file.read()

    if not file_data:
        raise ValueError("The selected file is empty")

    supabase.storage.from_(BUCKET_NAME).upload(
        path=file_path,
        file=file_data,
        file_options={
            "content-type": content_type
        }
    )

    return file_path


# -------------------------
# GET SIGNED FILE URL
# -------------------------

def get_file_url(file_path):

    if not file_path:
        raise ValueError("File path is required")

    result = (
        supabase.storage
        .from_(BUCKET_NAME)
        .create_signed_url(
            file_path,
            3600
        )
    )

    signed_url = (
        result.get("signedURL")
        or result.get("signedUrl")
    )

    if not signed_url:
        raise ValueError("Could not generate file URL")

    return signed_url


# -------------------------
# DELETE FILE
# -------------------------

def delete_file(file_path):

    if not file_path:
        raise ValueError("File path is required")

    return (
        supabase.storage
        .from_(BUCKET_NAME)
        .remove([file_path])
    )