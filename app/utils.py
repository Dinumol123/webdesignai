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
    # Address in parts (Google needs it this way). The full address shown on
    # the website is built from these, so the website and Google always match.
    "address_line1": "Chelappaden Memorial Building, Shornur Road",
    "address_line2": "Near Companypadi Stop, P.O. Viyyur",
    "address_city": "Thrissur",
    "address_pin": "680010",
    "address_state": "Kerala",
    # Opening hours = the owner-confirmed visiting days and hours.
    "open_days": "Mo,Tu,We,Th,Fr,Sa",
    "opens": "09:30",
    "closes": "18:30",
    # Google Business Profile links (the owner fills these in once Google has verified the profile).
    "google_business_url": "",
    "google_review_url": "",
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
    "whatsapp_greeting": "I want to know more about your course.",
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
        ("instagram_handle", "Instagram name (without @)", "line"),
    ]),
    ("Address, opening hours and map (Google uses these too)", [
        ("address_line1", "Building and street", "line"),
        ("address_line2", "Landmark / area / post office", "line"),
        ("address_city", "Town or city", "line"),
        ("address_pin", "PIN code (6 digits)", "line"),
        ("address_state", "State", "line"),
        ("open_days", "Open days", "days"),
        ("opens", "Opening time", "time"),
        ("closes", "Closing time", "time"),
        ("map_lat", "Map location – latitude (e.g. 10.552312)", "line"),
        ("map_lng", "Map location – longitude (e.g. 76.214304)", "line"),
    ]),
    ("Google Business Profile", [
        ("google_business_url", "Link to your Google Business Profile (leave empty until Google has verified it)", "line"),
        ("google_review_url", "Google review link (the \"Ask for reviews\" link from your profile)", "line"),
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


DAYS = [("Mo", "Monday"), ("Tu", "Tuesday"), ("We", "Wednesday"), ("Th", "Thursday"),
        ("Fr", "Friday"), ("Sa", "Saturday"), ("Su", "Sunday")]
DAY_CODES = [c for c, _ in DAYS]
DAY_NAMES = dict(DAYS)
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
GOOGLE_LINK_RE = re.compile(
    r"^https://((www\.|maps\.|business\.|search\.)?google\.[a-z.]+|g\.page|maps\.app\.goo\.gl|goo\.gl|g\.co)/")


def parse_days(value):
    """'Mo,Tu,We' -> ['Mo', 'Tu', 'We'] in week order; unknown codes are ignored."""
    chosen = {d.strip() for d in (value or "").split(",")}
    return [c for c in DAY_CODES if c in chosen]


def days_text(codes):
    """['Mo'..'Sa'] -> 'Monday – Saturday'; with gaps -> 'Monday, Wednesday, Friday'."""
    if not codes:
        return ""
    idx = [DAY_CODES.index(c) for c in codes]
    if len(idx) >= 3 and idx == list(range(idx[0], idx[-1] + 1)):
        return f"{DAY_NAMES[codes[0]]} – {DAY_NAMES[codes[-1]]}"
    return ", ".join(DAY_NAMES[c] for c in codes)


def time_text(hhmm):
    """'18:30' -> '6:30 PM'."""
    if not TIME_RE.match(hhmm or ""):
        return hhmm or ""
    h, m = map(int, hhmm.split(":"))
    return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def add_derived(s):
    """Build the display address and opening hours from their parts, so every
    page and the data Google reads show exactly the same business details."""
    s["address"] = (f"{s['address_line1']},\n{s['address_line2']},\n"
                    f"{s['address_city']} – {s['address_pin']}, {s['address_state']}")
    s["street_address"] = f"{s['address_line1']}, {s['address_line2']}"
    s["open_day_codes"] = parse_days(s["open_days"])
    s["open_day_names"] = [DAY_NAMES[c] for c in s["open_day_codes"]]
    s["visiting_days"] = days_text(s["open_day_codes"])
    s["visiting_hours"] = f"{time_text(s['opens'])} – {time_text(s['closes'])}"
    return s


def validate_setting(key, value):
    """Return a friendly error message, or None if the value is fine."""
    if key in ("opens", "closes") and not TIME_RE.match(value):
        return "Please choose a time, for example 09:30."
    if key == "open_days" and not parse_days(value):
        return "Please tick at least one open day."
    if key == "address_pin" and not re.fullmatch(r"\d{6}", value):
        return "The PIN code must be 6 digits."
    if key in ("map_lat", "map_lng"):
        try:
            num = float(value)
        except ValueError:
            return "Please enter a number, for example 10.552312."
        limit = 90 if key == "map_lat" else 180
        if not -limit <= num <= limit:
            return "This number is outside the possible range."
    if key in ("google_business_url", "google_review_url") and value and not GOOGLE_LINK_RE.match(value):
        return "Please paste the link exactly as Google gives it (it starts with https://)."
    if key in ("institution_name", "phone_display", "phone_dial", "address_line1",
               "address_city", "address_state") and not value:
        return "This cannot be empty."
    return None


def maps_place_url(s):
    """Where 'the business on Google Maps' points: the verified Google Business
    Profile once the owner adds it, otherwise the map pin at the saved location."""
    return s.get("google_business_url") or (
        f"https://www.google.com/maps/search/?api=1&query={s['map_lat']},{s['map_lng']}")


def business_schema(s, home_url, logo_url=None, photo_url=None):
    """schema.org data that tells Google the business name, address, phone,
    opening hours and map location (the same details shown on the website)."""
    def as_float(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return v

    same_as = [f"https://www.instagram.com/{s['instagram_handle']}/"] if s.get("instagram_handle") else []
    if s.get("google_business_url"):
        same_as.append(s["google_business_url"])
    data = {
        "@context": "https://schema.org",
        "@type": ["MusicSchool", "LocalBusiness"],
        "@id": home_url + "#business",
        "name": s["institution_name"],
        "url": home_url,
        "telephone": s["phone_dial"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": s["street_address"],
            "addressLocality": s["address_city"],
            "postalCode": s["address_pin"],
            "addressRegion": s["address_state"],
            "addressCountry": "IN",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": as_float(s["map_lat"]),
                "longitude": as_float(s["map_lng"])},
        "hasMap": maps_place_url(s),
        "areaServed": {"@type": "City", "name": s["address_city"]},
    }
    if s["open_day_names"] and TIME_RE.match(s["opens"]) and TIME_RE.match(s["closes"]):
        data["openingHoursSpecification"] = [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": s["open_day_names"],
            "opens": s["opens"],
            "closes": s["closes"],
        }]
    images = [u for u in (photo_url, logo_url) if u]
    if images:
        data["image"] = images
    if logo_url:
        data["logo"] = logo_url
    if same_as:
        data["sameAs"] = same_as
    return data


def get_settings():
    rows = {s.key: s.value for s in Setting.query.all()}
    merged = dict(DEFAULT_SETTINGS)
    merged.update(rows)
    return add_derived(merged)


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
        url += "?text=" + quote(text, safe="")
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
