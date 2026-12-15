import os
import uuid

from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing from .env")

# Connect to Supabase
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

BUCKET_NAME = "study-materials"


def upload_file(file, folder="notes"):

    if not file or not file.filename:
        raise ValueError("Please select a file")

    extension = file.filename.rsplit(".", 1)[-1].lower()

    allowed_extensions = ["pdf", "mp4", "mov", "avi"]

    if extension not in allowed_extensions:
        raise ValueError("Unsupported file type")

    filename = f"{uuid.uuid4()}.{extension}"

    file_path = f"{folder}/{filename}"

    content_type = file.mimetype or "application/octet-stream"

    supabase.storage.from_(BUCKET_NAME).upload(
        path=file_path,
        file=file.read(),
        file_options={
            "content-type": content_type
        }
    )

    return file_path


def get_file_url(file_path):

    result = supabase.storage.from_(BUCKET_NAME).create_signed_url(
        file_path,
        3600
    )

    return result["signedURL"]