import re
import secrets
from datetime import timedelta
from urllib.parse import quote

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError

from .extensions import db
from .models import Setting

# ---------------------------------------------------------------- settings

DEFAULT_SETTINGS = {
    "institution_name": "Mewije Music Academy",
    "tagline": "Music & Dance · Viyyur, Thrissur",
    "phone_display": "+91 90741 81913",
    "phone_dial": "+919074181913",
    "whatsapp_number": "919074181913",
    "address": "Chelappaden Memorial Building, Shornur Road,\nNear Companypadi Stop, P.O. Viyyur,\nThrissur – 680010, Kerala",
    "visiting_days": "Monday – Saturday",
    "visiting_hours": "9:30 AM – 6:30 PM",
    "instagram_handle": "mewije_musicacademy",
    "map_lat": "10.552312",
    "map_lng": "76.214304",
    "hero_eyebrow": "Music & Dance Classes in Thrissur",
    "hero_title": "Discover the joy of music and dance at Mewije",
    "hero_text": "Keyboard, Piano, Guitar, Violin and Dance for all ages. Learn at our institute in Viyyur, or online from anywhere in the world.",
    "visit_note": "No appointment needed. Come, meet us and see the institute.",
    "online_title": "Learn online, from anywhere in the world",
    "online_text": "One-to-one Keyboard, Piano, Guitar and Violin classes on Google Meet or Zoom, between 9:30 AM and 9:30 PM (India time). Students across India and abroad are welcome.",
    "courses_intro": "One-hour classes once a week. Group and individual classes, from beginner to advanced.",
    "price_note": "Prices shown are starting prices. Please contact us for the exact fee for your course, level and class type.",
    "whatsapp_greeting": "Hello Mewije Music Academy, I saw your website and would like to know about classes.",
    "logo_image": "",
    "hero_image": "",
}

# Labels and help text for the admin "Website Settings" screen.
SETTING_FIELDS = [
    ("Institute", [
        ("institution_name", "Institute name", "line"),
        ("tagline", "Short line under the name", "line"),
    ]),
    ("Contact details", [
        ("phone_display", "Phone number (as shown to visitors)", "line"),
        ("phone_dial", "Phone number for the Call button (with +91, no spaces)", "line"),
        ("whatsapp_number", "WhatsApp number (country code + number, digits only, e.g. 919074181913)", "line"),
        ("address", "Address (press Enter for a new line)", "text"),
        ("visiting_days", "Visiting days", "line"),
        ("visiting_hours", "Visiting hours", "line"),
        ("instagram_handle", "Instagram name (without @)", "line"),
        ("map_lat", "Map location – latitude", "line"),
        ("map_lng", "Map location – longitude", "line"),
    ]),
    ("Home page text", [
        ("hero_eyebrow", "Small heading above the main title", "line"),
        ("hero_title", "Main title", "line"),
        ("hero_text", "Welcome text", "text"),
        ("visit_note", "Visiting note (gold strip)", "line"),
        ("online_title", "Online classes – heading", "line"),
        ("online_text", "Online classes – text", "text"),
        ("courses_intro", "Courses – introduction line", "text"),
        ("price_note", "Note under course prices", "text"),
        ("whatsapp_greeting", "Ready-made WhatsApp message", "text"),
    ]),
]


def get_settings():
    rows = {s.key: s.value for s in Setting.query.all()}
    merged = dict(DEFAULT_SETTINGS)
    merged.update(rows)
    return merged


def save_setting(key, value):
    row = db.session.get(Setting, key)
    if row is None:
        row = Setting(key=key, value=value)
        db.session.add(row)
    else:
        row.value = value


IST_OFFSET = timedelta(hours=5, minutes=30)


def to_ist(dt):
    """Database times are stored in UTC; show them in India time."""
    return dt + IST_OFFSET if dt else dt


def wa_phone(phone):
    """Turn a phone number typed by a parent into WhatsApp format.
    10-digit Indian numbers get the 91 country code added."""
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10:
        digits = "91" + digits
    return digits


def wa_link(number, text=""):
    number = re.sub(r"\D", "", number or "")
    url = f"https://wa.me/{number}"
    if text:
        url += "?text=" + quote(text)
    return url


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s or "item"


# ---------------------------------------------------------------- images

class ImageError(ValueError):
    pass


def save_image(file_storage, subfolder):
    """Validate, resize and save an uploaded photo. Returns the stored path
    relative to static/uploads (e.g. 'gallery/ab12cd.jpg').
    Photo details such as GPS location are removed for privacy."""
    if not file_storage or not file_storage.filename:
        raise ImageError("Please choose a photo.")
    ext = file_storage.filename.rsplit(".", 1)[-1].lower() if "." in file_storage.filename else ""
    if ext not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        raise ImageError("Only JPG, PNG or WEBP photos can be uploaded.")
    try:
        img = Image.open(file_storage.stream)
        img.verify()
        file_storage.stream.seek(0)
        img = Image.open(file_storage.stream)
        img = ImageOps.exif_transpose(img)
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ImageError("This file is not a valid photo.")

    max_side = current_app.config["IMAGE_MAX_SIDE"]
    img.thumbnail((max_side, max_side))

    folder = current_app.config["UPLOAD_FOLDER"] / subfolder
    folder.mkdir(parents=True, exist_ok=True)
    if img.mode in ("RGBA", "LA", "P"):
        name = f"{secrets.token_hex(8)}.png"
        img.save(folder / name, "PNG", optimize=True)
    else:
        img = img.convert("RGB")
        name = f"{secrets.token_hex(8)}.jpg"
        img.save(folder / name, "JPEG", quality=85, optimize=True)
    return f"{subfolder}/{name}"


def delete_image(rel_path):
    if not rel_path:
        return
    base = current_app.config["UPLOAD_FOLDER"].resolve()
    target = (base / rel_path).resolve()
    if base in target.parents and target.exists():
        target.unlink()
