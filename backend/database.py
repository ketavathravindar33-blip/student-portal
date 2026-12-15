import os

from dotenv import load_dotenv
from supabase import create_client


# Load environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))


# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")

SUPABASE_KEY = (
    os.getenv("SUPABASE_SECRET_KEY")
    or os.getenv("SUPABASE_KEY")
)


if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing from .env")


# Create Supabase client
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


def get_supabase_client():
    return supabase