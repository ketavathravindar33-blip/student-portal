import os

from datetime import timedelta
from dotenv import load_dotenv

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect


# -------------------------
# ENVIRONMENT CONFIGURATION
# -------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))


# -------------------------
# FLASK APPLICATION
# -------------------------

app = Flask(__name__)


# Secret key
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "SECRET_KEY is missing from environment variables"
    )


# -------------------------
# SESSION CONFIGURATION
# -------------------------

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv(
        "SESSION_COOKIE_SECURE",
        "true" if os.getenv("RENDER") else "false"
    ).lower() == "true"
)

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.permanent_session_lifetime = timedelta(minutes=30)


# -------------------------
# FILE UPLOAD CONFIGURATION
# -------------------------

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -------------------------
# CSRF PROTECTION
# -------------------------

csrf = CSRFProtect(app)


# -------------------------
# IMPORT BLUEPRINTS
# -------------------------

from auth import auth_bp
from admin import admin_bp
from students import students_bp
from materials import materials_bp
from progress import progress_bp
from static_files import static_bp


# -------------------------
# REGISTER BLUEPRINTS
# -------------------------

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(students_bp)
app.register_blueprint(materials_bp)
app.register_blueprint(progress_bp)

# Keep static files last
app.register_blueprint(static_bp)


# -------------------------
# HOME PAGE
# -------------------------

@app.route("/")
def home():
    return render_template("login.html")


@app.route("/register")
def register_page():
    return render_template("register.html")


@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/btech")
def btech_page():
    return render_template("btech.html")


# -------------------------
# RUN APPLICATION
# -------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=False
    )