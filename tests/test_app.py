import io
from datetime import date, timedelta

from PIL import Image

from app.extensions import db
from app.models import Course, Enquiry, Event, GalleryItem, LoginAttempt

from .conftest import make_image

VALID_ENQUIRY = {
    "student_name": "Test Student", "student_age": "9", "parent_name": "Test Parent",
    "phone": "98470 12345", "email": "", "mode": "At the institute",
    "location": "", "message": "Interested in weekend classes", "consent": "y", "website": "",
}


def course_id(title):
    return str(Course.query.filter_by(title=title).first().id)


# ---------------------------------------------------------------- public pages

def test_public_pages_load(client):
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact"]:
        r = client.get(url)
        assert r.status_code == 200, url
        assert b"Mewije Music Academy" in r.data


def test_no_teacher_names_anywhere(client):
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact"]:
        body = client.get(url).data
        for name in (b"Joseph", b"Merlin", b"Santhosh"):
            assert name not in body, (url, name)


def test_prices_and_whatsapp(client):
    body = client.get("/courses").data.decode()
    assert "₹700" in body and "₹500" in body and "₹600" in body
    assert "https://wa.me/919074181913" in body


WA_MSG = "https://wa.me/919074181913?text=I%20want%20to%20know%20more%20about%20your%20course."


def test_whatsapp_prefilled_message_on_every_page(client):
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact"]:
        body = client.get(url).data.decode()
        assert WA_MSG in body, url                      # header link + floating button
        assert 'target="_blank" rel="noopener"' in body  # opens WhatsApp in a new tab/app


def test_whatsapp_course_buttons_name_the_course(client):
    body = client.get("/courses").data.decode()
    assert ("https://wa.me/919074181913?text=I%20want%20to%20know%20more%20about%20your%20"
            "Violin%20course.") in body
    assert "Keyboard%20%26%20Piano%20course." in body    # "&" is encoded safely


def test_whatsapp_number_typed_without_country_code(client, app):
    from app.utils import save_setting
    save_setting("whatsapp_number", "+91 90741 81913")
    db.session.commit()
    assert WA_MSG in client.get("/").data.decode()
    save_setting("whatsapp_number", "09074181913")
    db.session.commit()
    assert WA_MSG in client.get("/").data.decode()


MAP_EMBED = "https://maps.google.com/maps?q=10.552312,76.214304&amp;z="
DIRECTIONS = "https://www.google.com/maps/dir/?api=1&amp;destination=10.552312,76.214304"


def test_google_map_in_footer_on_every_page(client):
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact", "/thank-you"]:
        body = client.get(url).data.decode()
        assert 'class="foot-map"' in body, url
        assert MAP_EMBED in body and DIRECTIONS in body, url
        assert "allowfullscreen" in body and 'loading="lazy"' in body, url
        assert "MIT Linux" not in body, url        # never another business's map pin


def test_contact_page_map_and_directions(client):
    body = client.get("/contact").data.decode()
    assert body.count(MAP_EMBED) == 2              # big map + footer map
    assert body.count(DIRECTIONS) >= 3             # card button, map bar, footer
    assert "Open in Google Maps" in body


def test_map_follows_settings(client):
    from app.utils import save_setting
    save_setting("map_lat", "10.5")
    save_setting("map_lng", "76.2")
    db.session.commit()
    body = client.get("/contact").data.decode()
    assert "maps?q=10.5,76.2&amp;" in body and "destination=10.5,76.2" in body


def test_hidden_course_not_shown(client, app):
    c = Course.query.filter_by(title="Violin").first()
    c.is_published = False
    db.session.commit()
    body = client.get("/courses").data
    assert b'id="violin"' not in body
    assert b"<h2>Violin</h2>" not in body
    assert b"<h3>Violin</h3>" not in client.get("/").data


def test_404_page(client):
    r = client.get("/no-such-page")
    assert r.status_code == 404
    assert b"find that page" in r.data


# ---------------------------------------------------------------- enquiries

def test_valid_enquiry_saved_and_visible_to_admin(client):
    data = dict(VALID_ENQUIRY, course=course_id("Guitar"))
    r = client.post("/contact", data=data)
    assert r.status_code == 302 and r.headers["Location"].endswith("/thank-you")
    e = Enquiry.query.one()
    assert e.student_name == "Test Student" and e.course_name == "Guitar" and e.status == "New"
    thanks = client.get("/thank-you").data.decode()
    assert "Also send on WhatsApp" in thanks and "Guitar" in thanks
    assert "Test Student" not in thanks  # no student details in the WhatsApp link

    client.post("/admin/login", data={"username": "owner", "password": "correct-horse-battery"})
    lst = client.get("/admin/enquiries").data
    assert b"Test Student" in lst
    det = client.get(f"/admin/enquiries/{e.id}").data
    assert b"https://wa.me/919847012345" in det


def test_invalid_enquiry_rejected(client):
    r = client.post("/contact", data={"student_name": "", "phone": "abc", "consent": ""})
    assert r.status_code == 200
    body = r.data.decode()
    assert "Please enter the student" in body
    assert "valid phone number" in body
    assert "Please tick this box to agree" in body
    assert Enquiry.query.count() == 0


def test_spam_trap(client):
    data = dict(VALID_ENQUIRY, course=course_id("Dance"), website="http://spam")
    r = client.post("/contact", data=data)
    assert r.status_code == 302
    assert Enquiry.query.count() == 0


def test_enquiry_status_and_notes(admin_client):
    admin_client.post("/contact", data=dict(VALID_ENQUIRY, course="other"))
    e = Enquiry.query.one()
    r = admin_client.post(f"/admin/enquiries/{e.id}", data={"status": "Contacted", "admin_notes": "Called, visiting Saturday"})
    assert r.status_code == 302
    db.session.refresh(e)
    assert e.status == "Contacted" and "Saturday" in e.admin_notes
    assert b"Test Student" in admin_client.get("/admin/enquiries?status=Contacted").data
    assert b"Test Student" not in admin_client.get("/admin/enquiries?status=New").data


# ---------------------------------------------------------------- security

def test_admin_requires_login(client):
    for url in ["/admin/", "/admin/enquiries", "/admin/courses", "/admin/photos", "/admin/settings"]:
        r = client.get(url)
        assert r.status_code == 302 and "/admin/login" in r.headers["Location"], url


def test_wrong_password_and_lockout(client, app):
    for _ in range(5):
        r = client.post("/admin/login", data={"username": "owner", "password": "wrong"})
        assert b"Wrong username or password" in r.data
    r = client.post("/admin/login", data={"username": "owner", "password": "correct-horse-battery"})
    assert b"Too many wrong attempts" in r.data
    LoginAttempt.query.delete()
    db.session.commit()
    r = client.post("/admin/login", data={"username": "owner", "password": "correct-horse-battery"})
    assert r.status_code == 302


def test_login_next_redirect_is_safe(client):
    r = client.post("/admin/login?next=//evil.example.com", data={"username": "owner", "password": "correct-horse-battery"})
    assert r.headers["Location"] == "/admin/"


def _remove_admins():
    from app.models import Admin
    Admin.query.delete()
    db.session.commit()
    db.session.expunge_all()


def test_first_setup_creates_login(client, app):
    _remove_admins()
    assert client.get("/admin/login").headers["Location"].endswith("/admin/first-time-setup")
    r = client.post("/admin/first-time-setup", data={"username": "owner2", "password": "short", "confirm": "short"})
    assert b"at least 10 characters" in r.data
    r = client.post("/admin/first-time-setup", data={"username": "owner2", "password": "a-long-password", "confirm": "a-long-password"})
    assert r.status_code == 302
    assert client.get("/admin/").status_code == 200  # logged in straight away
    client.post("/admin/logout")
    assert client.get("/admin/first-time-setup").status_code == 404  # switched off once a login exists


def test_first_setup_blocked_when_admin_exists(client):
    assert client.get("/admin/first-time-setup").status_code == 404


def test_first_setup_blocked_from_internet(client, app):
    _remove_admins()
    r = client.get("/admin/first-time-setup", environ_base={"REMOTE_ADDR": "203.0.113.9"})
    assert r.status_code == 404


def test_first_setup_off_on_live_server(client, app):
    _remove_admins()
    app.config["BROWSER_FIRST_SETUP"] = False
    assert client.get("/admin/first-time-setup").status_code == 404


def test_logout(admin_client):
    assert admin_client.post("/admin/logout").status_code == 302
    assert admin_client.get("/admin/").status_code == 302


def test_change_password(admin_client):
    r = admin_client.post("/admin/password", data={"current_password": "correct-horse-battery",
                                                   "new_password": "a-brand-new-pass", "confirm": "a-brand-new-pass"})
    assert r.status_code == 302
    admin_client.post("/admin/logout")
    r = admin_client.post("/admin/login", data={"username": "owner", "password": "a-brand-new-pass"})
    assert r.status_code == 302


# ---------------------------------------------------------------- content management

def test_admin_changes_course_price(admin_client):
    c = Course.query.filter_by(title="Violin").first()
    data = {f: getattr(c, f) or "" for f in ("title", "icon", "tags", "description", "levels", "exams",
                                              "class_info", "institute_timing", "online_info")}
    data.update(price_from="650", sort_order="3", is_published="y")
    r = admin_client.post(f"/admin/courses/{c.id}", data=data)
    assert r.status_code == 302
    assert "₹650" in admin_client.get("/courses").data.decode()


def test_admin_adds_course_with_photo(admin_client, app):
    r = admin_client.post("/admin/courses/new", data={
        "title": "Carnatic Vocal", "icon": "note", "price_from": "800", "sort_order": "5", "is_published": "y",
        "photo": (make_image(), "class.jpg")}, content_type="multipart/form-data")
    assert r.status_code == 302
    c = Course.query.filter_by(title="Carnatic Vocal").one()
    assert c.slug == "carnatic-vocal" and c.image_filename.startswith("courses/")
    saved = app.config["UPLOAD_FOLDER"] / c.image_filename
    assert saved.exists()
    assert max(Image.open(saved).size) <= 1600  # resized
    assert b"Carnatic Vocal" in admin_client.get("/courses").data


def test_delete_course_keeps_enquiries(admin_client):
    admin_client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar")))
    c = Course.query.filter_by(title="Guitar").first()
    admin_client.post(f"/admin/courses/{c.id}/delete")
    e = Enquiry.query.one()
    assert e.course_id is None and e.course_name == "Guitar"


def test_achievement_pending_note_removed(admin_client):
    r = admin_client.post("/admin/achievements/new", data={
        "title": "Kalolsavam 2027", "description": "A Grade in Bharatanatyam", "icon": "star",
        "pending_note": "", "sort_order": "1", "show_on_home": "y", "is_published": "y"})
    assert r.status_code == 302
    assert b"Kalolsavam 2027" in admin_client.get("/achievements").data


def test_events_upcoming_and_past(admin_client):
    future = (date.today() + timedelta(days=10)).isoformat()
    past = (date.today() - timedelta(days=10)).isoformat()
    for title, d in (("Annual Day", future), ("Onam Programme", past)):
        r = admin_client.post("/admin/events/new", data={"title": title, "event_date": d, "is_published": "y"})
        assert r.status_code == 302
    body = admin_client.get("/events").data.decode()
    up, past_part = body.split("Past Events")
    assert "Annual Day" in up and "Onam Programme" in past_part
    assert "Annual Day" in admin_client.get("/").data.decode()


def test_gallery_upload_requires_permission(admin_client):
    r = admin_client.post("/admin/photos", data={"caption": "Stage", "category": "Performances",
                                                 "photo": (make_image(), "a.jpg")}, content_type="multipart/form-data")
    assert r.status_code == 200 and b"confirm you have permission" in r.data
    assert GalleryItem.query.count() == 0


def test_gallery_upload_and_hide(admin_client):
    r = admin_client.post("/admin/photos", data={"caption": "Our classroom", "category": "Institute", "permission": "y",
                                                 "is_published": "y", "photo": (make_image("PNG"), "room.png")},
                          content_type="multipart/form-data")
    assert r.status_code == 302
    p = GalleryItem.query.one()
    assert b"Our classroom" in admin_client.get("/gallery").data
    admin_client.post(f"/admin/photos/{p.id}", data={f"p{p.id}-caption": "Our classroom", f"p{p.id}-category": "Institute"})
    assert b"Our classroom" not in admin_client.get("/gallery").data


def test_fake_image_rejected(admin_client):
    r = admin_client.post("/admin/photos", data={"category": "Institute", "permission": "y",
                                                 "photo": (io.BytesIO(b"not really a picture"), "evil.jpg")},
                          content_type="multipart/form-data")
    assert b"not a valid photo" in r.data
    r = admin_client.post("/admin/photos", data={"category": "Institute", "permission": "y",
                                                 "photo": (io.BytesIO(b"<script>"), "page.html")},
                          content_type="multipart/form-data")
    assert b"Only JPG, PNG or WEBP" in r.data
    assert GalleryItem.query.count() == 0


def test_settings_update(admin_client):
    r = admin_client.post("/admin/settings", data={"section": "text", "opens": "10:00", "closes": "19:00",
                                                   "hero_title": "Learn music with joy"})
    assert r.status_code == 302
    home = admin_client.get("/").data.decode()
    assert "10:00 AM – 7:00 PM" in home and "Learn music with joy" in home


def test_settings_html_is_escaped(admin_client):
    admin_client.post("/admin/settings", data={"section": "text", "hero_title": "<script>alert(1)</script>"})
    assert b"<script>alert(1)</script>" not in admin_client.get("/").data


# ---------------------------------------------------------------- Google / local SEO

def _business_data(body):
    import json
    import re
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', body, re.S)
    assert m, "business data block missing"
    return json.loads(m.group(1))


def test_google_business_data_matches_owner_details(client):
    data = _business_data(client.get("/").data.decode())
    assert data["@type"] == ["MusicSchool", "LocalBusiness"]
    assert data["name"] == "Mewije Music Academy"
    assert data["telephone"] == "+919074181913"
    addr = data["address"]
    assert addr["streetAddress"] == ("Chelappaden Memorial Building, Shornur Road, "
                                     "Near Companypadi Stop, P.O. Viyyur")
    assert (addr["addressLocality"], addr["postalCode"], addr["addressRegion"], addr["addressCountry"]) == \
        ("Thrissur", "680010", "Kerala", "IN")
    assert data["geo"] == {"@type": "GeoCoordinates", "latitude": 10.552312, "longitude": 76.214304}
    hours = data["openingHoursSpecification"][0]
    assert hours["dayOfWeek"] == ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    assert (hours["opens"], hours["closes"]) == ("09:30", "18:30")
    assert "Sunday" not in str(data)                      # never assume "closed on Sunday" either way
    assert data["hasMap"].endswith("query=10.552312,76.214304")
    assert data["sameAs"] == ["https://www.instagram.com/mewije_musicacademy/"]
    assert data["url"] == "http://localhost/"
    for name in ("Joseph", "Merlin", "Santhosh"):
        assert name not in str(data)


def test_same_details_on_website_and_for_google(client):
    """Name, address, phone and hours must match everywhere (most important local-search rule)."""
    for url in ["/", "/contact", "/courses"]:
        body = client.get(url).data.decode()
        assert ("Chelappaden Memorial Building, Shornur Road,<br>Near Companypadi Stop, P.O. Viyyur,"
                "<br>Thrissur – 680010, Kerala") in body, url
        assert "Monday – Saturday, 9:30 AM – 6:30 PM" in body, url
        assert "+91 90741 81913" in body, url


def test_changing_hours_in_settings_updates_website_and_google(admin_client):
    r = admin_client.post("/admin/settings", data={
        "section": "text", "open_days__shown": "1", "open_days": ["Mo", "We", "Fr"],
        "opens": "10:00", "closes": "17:00", "address_pin": "680010"})
    assert r.status_code == 302
    body = admin_client.get("/contact").data.decode()
    assert "Monday, Wednesday, Friday" in body and "10:00 AM – 5:00 PM" in body
    hours = _business_data(body)["openingHoursSpecification"][0]
    assert hours == {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Wednesday", "Friday"],
                     "opens": "10:00", "closes": "17:00"}


def test_bad_settings_are_not_saved(admin_client):
    from app.utils import get_settings
    bad = [("address_pin", "68001"), ("opens", "9.30"), ("map_lat", "north"),
           ("google_business_url", "https://example.com/fake"), ("institution_name", "")]
    for key, value in bad:
        r = admin_client.post("/admin/settings", data={"section": "text", key: value,
                                                       "hero_title": "Should not save"})
        assert r.status_code == 200, key
        assert "Nothing was saved yet" in r.data.decode(), key
    r = admin_client.post("/admin/settings", data={"section": "text", "open_days__shown": "1"})
    assert "Please tick at least one open day." in r.data.decode()
    s = get_settings()
    assert s["address_pin"] == "680010" and s["opens"] == "09:30" and s["hero_title"] != "Should not save"


def test_google_profile_links_appear_once_added(admin_client):
    profile = "https://maps.app.goo.gl/AbCdEf123"
    review = "https://g.page/r/AbCdEf123/review"
    r = admin_client.post("/admin/settings", data={"section": "text", "google_business_url": profile,
                                                   "google_review_url": review})
    assert r.status_code == 302
    body = admin_client.get("/contact").data.decode()
    assert "See us on Google" in body and "Review us on Google" in body
    assert f'href="{profile}"' in body and f'href="{review}"' in body
    data = _business_data(body)
    assert data["hasMap"] == profile and profile in data["sameAs"]


def test_google_links_hidden_until_added(client):
    body = client.get("/contact").data.decode()
    assert "See us on Google" not in body and "Review us on Google" not in body


def test_sitemap_and_robots(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200 and r.mimetype == "application/xml"
    xml = r.data.decode()
    for path in ["/", "/courses", "/contact", "/achievements", "/events", "/gallery"]:
        assert f"<loc>http://localhost{path}</loc>" in xml, path
    assert "admin" not in xml and "thank-you" not in xml
    r = client.get("/robots.txt")
    assert r.status_code == 200 and r.mimetype == "text/plain"
    text = r.data.decode()
    assert "Disallow: /admin" in text and "Sitemap: http://localhost/sitemap.xml" in text


def test_search_engine_tags(client):
    home = client.get("/courses?utm=x").data.decode()
    assert '<link rel="canonical" href="http://localhost/courses">' in home
    assert '<meta name="robots" content="index, follow">' in home
    assert '<meta property="og:locale" content="en_IN">' in home
    thanks = client.get("/thank-you").data.decode()
    assert '<meta name="robots" content="noindex, follow">' in thanks
    login = client.get("/admin/login")
    assert login.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert b'<meta name="robots" content="noindex, nofollow">' in login.data
    assert "X-Robots-Tag" not in client.get("/").headers


def test_live_server_links_use_https_behind_proxy(tmp_path):
    from app import create_app
    from app.config import TestConfig

    class Cfg(TestConfig):
        UPLOAD_FOLDER = tmp_path / "uploads"
        BEHIND_PROXY = True

    proxied = create_app(Cfg)
    with proxied.app_context():
        db.create_all()
        r = proxied.test_client().get("/robots.txt", headers={
            "X-Forwarded-Proto": "https", "X-Forwarded-Host": "www.example.com"})
        assert "Sitemap: https://www.example.com/sitemap.xml" in r.data.decode()
        db.drop_all()


# ---------------------------------------------------------------- legal pages

def test_legal_pages_load_and_are_linked_from_every_page(client):
    for url in ["/privacy-policy", "/terms"]:
        r = client.get(url)
        assert r.status_code == 200, url
        body = r.data.decode()
        assert "Draft for review." in body                  # stays until owner + legal review approve
        assert "+91 90741 81913" in body and "680010" in body
        for name in ("Joseph", "Merlin", "Santhosh"):
            assert name not in body, (url, name)
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact", "/thank-you"]:
        body = client.get(url).data.decode()
        assert 'href="/privacy-policy"' in body and 'href="/terms"' in body, url


def test_privacy_policy_covers_dpdp_essentials(client):
    body = client.get("/privacy-policy").data.decode()
    for phrase in ["Digital Personal Data Protection Act, 2023", "Data Fiduciary", "withdraw your consent",
                   "under 18", "Data Protection Board of India", "Nominate", "Correct or update",
                   "Erase", "essential cookies", "Google Maps", "Student's age"]:
        assert phrase in body, phrase
    assert "Sunday" not in body                             # no assumed facts


def test_terms_keep_owner_rules(client):
    body = client.get("/terms").data.decode()
    assert "&#34;starting from&#34; prices" in body or '"starting from" prices' in body
    assert "online classes</strong> are given on request" in body
    assert "written permission" in body
    assert "laws of India" in body and "Consumer Protection Act, 2019" in body


def test_enquiry_consent_links_privacy_policy_and_terms(client):
    body = client.get("/contact").data.decode()
    assert 'I have read and agree to the <a href="/privacy-policy"' in body
    assert 'the <a href="/terms" target="_blank" rel="noopener">Terms &amp; Conditions</a>' in body
    assert "If the student is under 18, I am their parent or guardian." in body


def test_enquiry_not_saved_without_consent_tick(client, app):
    data = dict(VALID_ENQUIRY, course=course_id("Guitar"))
    data.pop("consent")
    r = client.post("/contact", data=data)
    assert r.status_code == 200
    assert "Please tick this box to agree to the Privacy Policy and Terms &amp; Conditions." in r.data.decode()
    assert Enquiry.query.count() == 0


def test_legal_pages_in_sitemap(client):
    xml = client.get("/sitemap.xml").data.decode()
    assert "<loc>http://localhost/privacy-policy</loc>" in xml and "<loc>http://localhost/terms</loc>" in xml


# ---------------------------------------------------------------- Razorpay (TEST mode only)

import hashlib  # noqa: E402
import hmac  # noqa: E402

import pytest  # noqa: E402

from app import payments  # noqa: E402
from app.models import PaymentRequest  # noqa: E402

FAKE_SECRET = "fake_test_secret"   # TestConfig's fake key secret (never the real one)


def _sign(order_id, payment_id, secret=FAKE_SECRET):
    return hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()


def _make_request(admin_client, **over):
    data = {"payer_name": "Test Parent", "phone": "98470 12345", "email": "", "purpose": "Keyboard – test fee",
            "amount": "700", "admin_notes": ""}
    data.update(over)
    r = admin_client.post("/admin/payments/new", data=data)
    assert r.status_code == 302, r.data.decode()[:500]
    return PaymentRequest.query.order_by(PaymentRequest.id.desc()).first()


@pytest.fixture
def fake_razorpay(monkeypatch):
    """Pretend to be Razorpay: records calls, never touches the network."""
    calls = {"orders": 0}

    def create_order(amount_paise, receipt, notes=None):
        calls["orders"] += 1
        calls["last"] = (amount_paise, receipt, notes)
        return {"id": f"order_TEST{calls['orders']}", "amount": amount_paise, "currency": "INR"}

    monkeypatch.setattr(payments, "create_order", create_order)
    return calls


def test_only_test_keys_enable_payments(app):
    assert payments.payments_enabled() and payments.setup_problem() is None
    app.config["RAZORPAY_KEY_ID"] = "rzp_live_ABCDEF123456"
    assert not payments.payments_enabled()
    assert "LIVE" in payments.setup_problem()
    with pytest.raises(payments.PaymentError):
        payments.create_order(70000, "x")              # live key: refused before any network call
    app.config["RAZORPAY_KEY_ID"] = ""
    app.config["RAZORPAY_KEY_SECRET"] = ""
    assert not payments.payments_enabled() and "not set" in payments.setup_problem()


def test_signature_check(app):
    assert payments.signature_is_valid("order_1", "pay_1", _sign("order_1", "pay_1"))
    assert not payments.signature_is_valid("order_1", "pay_1", _sign("order_1", "pay_2"))
    assert not payments.signature_is_valid("order_1", "pay_1", _sign("order_1", "pay_1", "other-secret"))
    assert not payments.signature_is_valid("order_1", "pay_1", "")


def test_admin_creates_payment_request(admin_client):
    pr = _make_request(admin_client, amount="700.50")
    assert pr.amount_paise == 70050 and pr.status == "Pending" and pr.test_mode and len(pr.token) >= 20
    page = admin_client.get(f"/admin/payments/{pr.id}").data.decode()
    assert f"/pay/{pr.token}" in page and "Send on WhatsApp" in page and "TEST" in page
    assert "Test Parent" in admin_client.get("/admin/payments").data.decode()


def test_payment_request_validation(admin_client):
    r = admin_client.post("/admin/payments/new", data={"payer_name": "", "phone": "abc", "purpose": "", "amount": "0"})
    body = r.data.decode()
    assert r.status_code == 200 and "Enter an amount from ₹1" in body and "valid phone number" in body
    assert PaymentRequest.query.count() == 0


def test_payments_admin_needs_login(client):
    assert client.get("/admin/payments").status_code == 302
    assert client.get("/admin/payments/new").status_code == 302


def test_pay_page_is_test_mode_and_never_shows_secret(admin_client, client, app):
    pr = _make_request(admin_client)
    body = client.get(f"/pay/{pr.token}").data.decode()
    assert "TEST MODE" in body and "₹700.00" in body and 'id="pay-btn"' in body
    assert "checkout.razorpay.com/v1/checkout.js" in body
    assert FAKE_SECRET not in body and app.config["RAZORPAY_KEY_SECRET"] not in body
    assert '<meta name="robots" content="noindex, nofollow">' in body
    assert client.get("/pay/not-a-real-token").status_code == 404


def test_order_created_once_with_amount_from_database(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client, amount="700")
    r = client.post(f"/pay/{pr.token}/order", json={"amount": 1})   # browser cannot change the amount
    data = r.get_json()
    assert r.status_code == 200 and data["order_id"] == "order_TEST1" and data["amount"] == 70000
    assert data["key"].startswith("rzp_test_") and "secret" not in str(data).lower()
    assert fake_razorpay["last"][0] == 70000 and fake_razorpay["last"][2] == {"payment_request": str(pr.id)}
    client.post(f"/pay/{pr.token}/order")
    assert fake_razorpay["orders"] == 1                       # retry reuses the same order


def test_order_with_wrong_amount_is_rejected(admin_client, client, monkeypatch):
    pr = _make_request(admin_client, amount="700")
    monkeypatch.setattr(payments, "create_order", lambda *a, **k: {"id": "order_X", "amount": 100})
    r = client.post(f"/pay/{pr.token}/order")
    assert r.status_code == 502 and db.session.get(PaymentRequest, pr.id).razorpay_order_id == ""


def test_successful_payment_is_verified_and_saved(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client)
    client.post(f"/pay/{pr.token}/order")
    r = client.post(f"/pay/{pr.token}/verify", json={
        "razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_TEST1",
        "razorpay_signature": _sign("order_TEST1", "pay_TEST1")})
    assert r.status_code == 200 and r.get_json()["ok"] is True
    pr = db.session.get(PaymentRequest, pr.id)
    assert pr.status == "Paid" and pr.razorpay_payment_id == "pay_TEST1" and pr.paid_at is not None
    result = client.get(f"/pay/{pr.token}/result").data.decode()
    assert "Payment successful" in result and "pay_TEST1" in result
    assert "already been received" in client.get(f"/pay/{pr.token}").data.decode()
    assert client.post(f"/pay/{pr.token}/order").status_code == 409      # cannot pay twice
    client.post(f"/pay/{pr.token}/failed", json={"description": "late failure"})
    assert db.session.get(PaymentRequest, pr.id).status == "Paid"        # never downgraded


def test_forged_or_mismatched_payment_is_not_marked_paid(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client)
    client.post(f"/pay/{pr.token}/order")
    r = client.post(f"/pay/{pr.token}/verify", json={
        "razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_FAKE", "razorpay_signature": "0" * 64})
    assert r.status_code == 400
    pr = db.session.get(PaymentRequest, pr.id)
    assert pr.status == "Failed" and pr.razorpay_payment_id == "" and "could not be verified" in pr.last_error
    # a genuine signature for a DIFFERENT order must not count either
    r = client.post(f"/pay/{pr.token}/verify", json={
        "razorpay_order_id": "order_OTHER", "razorpay_payment_id": "pay_2",
        "razorpay_signature": _sign("order_OTHER", "pay_2")})
    assert r.status_code == 400 and db.session.get(PaymentRequest, pr.id).status == "Failed"


def test_failed_payment_is_recorded_and_can_be_retried(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client)
    client.post(f"/pay/{pr.token}/order")
    r = client.post(f"/pay/{pr.token}/failed", json={
        "code": "BAD_REQUEST_ERROR", "description": "<script>alert(1)</script> Payment declined"})
    assert r.get_json()["redirect"] == f"/pay/{pr.token}/result"
    pr = db.session.get(PaymentRequest, pr.id)
    assert pr.status == "Failed" and pr.attempts == 1 and "BAD_REQUEST_ERROR" in pr.last_error
    result = client.get(f"/pay/{pr.token}/result").data.decode()
    assert "Payment not completed" in result and "Try again" in result
    assert "<script>alert(1)</script>" not in result                      # shown safely
    assert 'id="pay-btn"' in client.get(f"/pay/{pr.token}").data.decode() # retry allowed


def test_cancelled_link_cannot_be_paid(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client)
    admin_client.post(f"/admin/payments/{pr.id}/cancel")
    assert db.session.get(PaymentRequest, pr.id).status == "Cancelled"
    assert client.post(f"/pay/{pr.token}/order").status_code == 409
    assert "cancelled" in client.get(f"/pay/{pr.token}").data.decode()


def test_admin_check_with_razorpay_marks_paid(admin_client, client, fake_razorpay, monkeypatch):
    pr = _make_request(admin_client)
    client.post(f"/pay/{pr.token}/order")
    monkeypatch.setattr(payments, "order_payments", lambda oid: [
        {"id": "pay_LATE1", "status": "captured", "amount": 70000, "method": "upi"}])
    admin_client.post(f"/admin/payments/{pr.id}/check")
    pr = db.session.get(PaymentRequest, pr.id)
    assert pr.status == "Paid" and pr.razorpay_payment_id == "pay_LATE1" and pr.payment_method == "upi"


def test_paid_payment_cannot_be_deleted(admin_client, client, fake_razorpay):
    pr = _make_request(admin_client)
    client.post(f"/pay/{pr.token}/order")
    client.post(f"/pay/{pr.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_1",
                                                 "razorpay_signature": _sign("order_TEST1", "pay_1")})
    admin_client.post(f"/admin/payments/{pr.id}/delete")
    assert db.session.get(PaymentRequest, pr.id) is not None
    pending = _make_request(admin_client)
    admin_client.post(f"/admin/payments/{pending.id}/delete")
    assert db.session.get(PaymentRequest, pending.id) is None


def test_payment_pages_hidden_from_google(client):
    text = client.get("/robots.txt").data.decode()
    assert "Disallow: /pay/" in text
    assert "/pay/" not in client.get("/sitemap.xml").data.decode()


def test_legal_pages_cover_online_payments(client):
    privacy = client.get("/privacy-policy").data.decode()
    assert "Razorpay" in privacy and "never see or store your full card number" in privacy
    assert "razorpay.com/privacy" in privacy
    terms = client.get("/terms").data.decode()
    assert "Paying online" in terms and "TEST MODE" in terms and "Payment successful" in terms


# ---------------------------------------------------------------- data deletion requests + refund policy

from app.models import DataRequest  # noqa: E402

DR_VALID = {"phone": "+91 98470 12345", "name": "Test Parent", "message": "Please delete", "confirm": "y", "website": ""}


def test_data_request_page_saves_request(client):
    body = client.get("/delete-my-data").data.decode()
    assert "Request Data Deletion" in body and 'name="website"' in body
    r = client.post("/delete-my-data", data=DR_VALID)
    assert r.status_code == 302 and r.headers["Location"].endswith("/delete-my-data?sent=1")
    dr = DataRequest.query.one()
    assert dr.status == "New" and dr.phone == "+91 98470 12345"
    assert "Request received" in client.get("/delete-my-data?sent=1").data.decode()


def test_data_request_validation_and_spam_trap(client):
    r = client.post("/delete-my-data", data={"phone": "abc", "confirm": ""})
    body = r.data.decode()
    assert r.status_code == 200 and "valid phone number" in body and "Please tick this box" in body
    client.post("/delete-my-data", data=dict(DR_VALID, website="http://spam"))
    assert DataRequest.query.count() == 0


def test_data_request_page_does_not_reveal_if_data_exists(client):
    """Anyone can type any number, so the reply must be the same either way."""
    client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar")))
    a = client.post("/delete-my-data", data=DR_VALID).headers["Location"]
    b = client.post("/delete-my-data", data=dict(DR_VALID, phone="90000 00000")).headers["Location"]
    assert a == b


def test_admin_completes_deletion_for_matching_phone_only(admin_client, client, fake_razorpay):
    # two enquiries from the same parent typed differently, one from someone else
    client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar"), phone="98470 12345"))
    client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Violin"), phone="+91-9847012345"))
    client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Violin"), phone="90000 11111"))
    unpaid = _make_request(admin_client, phone="09847012345")
    paid = _make_request(admin_client, phone="98470 12345", purpose="Paid fee")
    client.post(f"/pay/{paid.token}/order")
    client.post(f"/pay/{paid.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_9",
                                                   "razorpay_signature": _sign("order_TEST1", "pay_9")})
    client.post("/delete-my-data", data=DR_VALID)
    dr = DataRequest.query.one()

    page = admin_client.get(f"/admin/data-requests/{dr.id}").data.decode()
    assert "Enquiries (2)" in page and "Payment links (2)" in page and "kept: needed for accounts" in page

    r = admin_client.post(f"/admin/data-requests/{dr.id}/complete", data={})   # must confirm first
    assert Enquiry.query.count() == 3 and db.session.get(DataRequest, dr.id).status == "New"

    admin_client.post(f"/admin/data-requests/{dr.id}/complete", data={"c-verified": "y"})
    dr = db.session.get(DataRequest, dr.id)
    assert dr.status == "Completed" and dr.completed_at is not None and dr.message == ""
    assert "Deleted 2 enquiries and 1 unpaid payment link." in dr.outcome and "Kept 1 paid" in dr.outcome
    assert [e.phone for e in Enquiry.query.all()] == ["90000 11111"]            # other person untouched
    assert db.session.get(PaymentRequest, unpaid.id) is None
    assert db.session.get(PaymentRequest, paid.id).status == "Paid"             # kept for accounts
    admin_client.post(f"/admin/data-requests/{dr.id}/reject", data={"r-reason": "x"})
    assert db.session.get(DataRequest, dr.id).status == "Completed"            # cannot be changed after


def test_admin_rejects_request_without_deleting(admin_client, client):
    client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar")))
    client.post("/delete-my-data", data=dict(DR_VALID, phone="98470 12345"))
    dr = DataRequest.query.one()
    admin_client.post(f"/admin/data-requests/{dr.id}/reject", data={"r-reason": "Person said they did not send it"})
    dr = db.session.get(DataRequest, dr.id)
    assert dr.status == "Rejected" and Enquiry.query.count() == 1


def test_data_requests_admin_needs_login_and_shows_badge(client, admin_client):
    client.post("/delete-my-data", data=DR_VALID)
    assert 'title="New data deletion requests">1<' in admin_client.get("/admin/data-requests").data.decode()
    admin_client.post("/admin/logout")
    assert client.get("/admin/data-requests").status_code == 302


def test_refund_policy_page_and_footer_links(client):
    r = client.get("/refund-policy")
    body = r.data.decode()
    assert r.status_code == 200 and "Refund &amp; Cancellation Policy" in body and "Draft for review." in body
    assert "same card, UPI account or bank account" in body and "Consumer Protection Act, 2019" in body
    assert "TBC" in body                                    # owner's refund rules not invented
    for url in ["/", "/contact", "/courses", "/privacy-policy"]:
        page = client.get(url).data.decode()
        for link in ['href="/privacy-policy"', 'href="/terms"', 'href="/refund-policy"', 'href="/delete-my-data"']:
            assert link in page, (url, link)
    assert 'href="/refund-policy"' in client.get("/terms").data.decode()
    assert 'href="/delete-my-data"' in client.get("/privacy-policy").data.decode()
    assert "<loc>http://localhost/refund-policy</loc>" in client.get("/sitemap.xml").data.decode()


def test_refund_policy_has_owner_answers(client):
    body = client.get("/refund-policy").data.decode()
    assert "admission fee is <strong>not refundable</strong>" in body
    assert "<strong>fee for that month is not refunded</strong>" in body
    assert "<strong>make-up class</strong>" in body and "<strong>substitute class</strong>" in body
    assert "<strong>tell us before</strong> the student stops attending" in body
    assert "days' notice" not in body and "days notice" not in body      # no invented notice period


def test_refund_policy_second_round_answers(client):
    body = client.get("/refund-policy").data.decode()
    assert "fees already paid for future months are <strong>not refunded</strong>" in body
    assert "the monthly fee is <strong>still payable</strong> during a break" in body
    assert "We do <strong>not charge any fee</strong> for processing a refund." in body
    assert "Method – TBC." in body          # cash refund method: owner chose to decide later


# ---------------------------------------------------------------- Phase 9A: student register (admin only, no fees)

def _student_data(**over):
    d = {"name": "Anu Test", "date_of_birth": "2016-05-20", "parent_name": "Test Parent", "phone": "98470 12345",
         "email": "", "location": "", "joined_on": date.today().isoformat(), "status": "Active", "left_on": "",
         "notes": "", "course": course_id("Keyboard & Piano"), "mode": "At the institute", "class_type": "Group",
         "level": "Beginner"}
    d.update(over)
    return {k: v for k, v in d.items() if v is not None}


def test_students_need_login(client):
    assert client.get("/admin/students").status_code == 302
    assert client.get("/admin/students/new").status_code == 302


def test_add_student_with_first_course(admin_client):
    from app.models import Enrolment, Student
    r = admin_client.post("/admin/students/new", data=_student_data())
    assert r.status_code == 302
    s = Student.query.one()
    assert s.name == "Anu Test" and s.status == "Active" and s.photo_permission is False
    en = Enrolment.query.one()
    assert en.course_name == "Keyboard & Piano" and en.class_type == "Group" and en.level == "Beginner"
    assert en.start_date == s.joined_on and en.is_active
    lst = admin_client.get("/admin/students").data.decode()
    assert "Anu Test" in lst and "Keyboard &amp; Piano" in lst
    assert "Active students" in admin_client.get("/admin/").data.decode()


def test_student_form_validation(admin_client):
    from app.models import Student
    future = (date.today() + timedelta(days=3)).isoformat()
    r = admin_client.post("/admin/students/new", data=_student_data(name="", phone="abc", joined_on=future, course=""))
    body = r.data.decode()
    assert r.status_code == 200 and Student.query.count() == 0
    assert "Please enter the student" in body and "valid phone number" in body
    assert "cannot be in the future" in body and "Please choose a course" in body
    r = admin_client.post("/admin/students/new", data=_student_data(status="Left"))
    assert "Please enter the date the student left" in r.data.decode() and Student.query.count() == 0


def test_add_student_from_enquiry_marks_admitted(admin_client):
    from app.models import Student
    admin_client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar")))
    e = Enquiry.query.one()
    assert "Add as student" in admin_client.get(f"/admin/enquiries/{e.id}").data.decode()
    form = admin_client.get(f"/admin/students/new?enquiry={e.id}").data.decode()
    assert 'value="Test Student"' in form and 'value="98470 12345"' in form
    admin_client.post(f"/admin/students/new?enquiry={e.id}",
                      data=_student_data(name="Test Student", course=course_id("Guitar")))
    s = Student.query.one()
    assert s.enquiry_id == e.id and db.session.get(Enquiry, e.id).status == "Admitted"
    assert "Open student record" in admin_client.get(f"/admin/enquiries/{e.id}").data.decode()
    again = admin_client.post(f"/admin/students/new?enquiry={e.id}", data=_student_data(name="Test Student"))
    assert again.status_code == 302 and Student.query.count() == 1          # no duplicate
    # deleting the enquiry keeps the student
    admin_client.post(f"/admin/enquiries/{e.id}/delete")
    assert db.session.get(Student, s.id).enquiry_id is None


def test_second_course_finish_course_and_leaving(admin_client):
    from app.models import Enrolment, Student
    start = (date.today() - timedelta(days=60)).isoformat()
    admin_client.post("/admin/students/new", data=_student_data(joined_on=start))
    s = Student.query.one()
    admin_client.post(f"/admin/students/{s.id}/courses",
                      data={"en-course": course_id("Violin"), "en-start_date": date.today().isoformat(),
                            "en-mode": "Online (outside India)", "en-class_type": "Individual", "en-level": "Advanced"})
    assert len(db.session.get(Student, s.id).active_enrolments) == 2
    kb = Enrolment.query.filter_by(course_name="Keyboard & Piano").one()
    admin_client.post(f"/admin/students/{s.id}/courses/{kb.id}/end",
                      data={"end-end_date": (date.today() - timedelta(days=1)).isoformat()})
    assert not db.session.get(Enrolment, kb.id).is_active
    # mark as Left: running courses end on the leaving date
    d = _student_data(joined_on=start, status="Left", left_on=date.today().isoformat())
    admin_client.post(f"/admin/students/{s.id}/edit", data=d)
    s = db.session.get(Student, s.id)
    assert s.status == "Left" and s.active_enrolments == []
    assert "Anu Test" not in admin_client.get("/admin/students").data.decode()        # default list = Active
    assert "Anu Test" in admin_client.get("/admin/students?status=Left").data.decode()


def test_delete_course_keeps_student_enrolment(admin_client):
    from app.models import Enrolment
    admin_client.post("/admin/students/new", data=_student_data())
    c = Course.query.filter_by(title="Keyboard & Piano").first()
    admin_client.post(f"/admin/courses/{c.id}/delete")
    en = Enrolment.query.one()
    assert en.course_id is None and en.course_name == "Keyboard & Piano"


def test_delete_student_removes_enrolments(admin_client):
    from app.models import Enrolment, Student
    admin_client.post("/admin/students/new", data=_student_data())
    s = Student.query.one()
    admin_client.post(f"/admin/students/{s.id}/delete")
    assert Student.query.count() == 0 and Enrolment.query.count() == 0


def test_student_names_never_public(admin_client, client):
    admin_client.post("/admin/students/new", data=_student_data(name="Zebulon Uniquename"))
    admin_client.post("/admin/logout")
    for url in ["/", "/courses", "/achievements", "/events", "/gallery", "/contact", "/sitemap.xml"]:
        assert "Uniquename" not in client.get(url).data.decode(), url


def test_data_request_shows_students_but_does_not_delete_them(admin_client, client):
    from app.models import DataRequest, Student
    admin_client.post("/contact", data=dict(VALID_ENQUIRY, course=course_id("Guitar")))
    e = Enquiry.query.one()
    admin_client.post(f"/admin/students/new?enquiry={e.id}", data=_student_data(phone="+91 98470 12345"))
    client.post("/delete-my-data", data=DR_VALID)
    dr = DataRequest.query.one()
    page = admin_client.get(f"/admin/data-requests/{dr.id}").data.decode()
    assert "Student records (1)" in page and "Anu Test" in page
    admin_client.post(f"/admin/data-requests/{dr.id}/complete", data={"c-verified": "y"})
    s = Student.query.one()
    assert Enquiry.query.count() == 0 and s.enquiry_id is None


# ---------------------------------------------------------------- Phase 9B part 1: fee record book (owner types amounts)

def _student_with_course(admin_client, **over):
    from app.models import Student
    admin_client.post("/admin/students/new", data=_student_data(**over))
    s = Student.query.order_by(Student.id.desc()).first()
    return s, s.enrolments[0]


def _fee(en, **over):
    d = {"kind": "Monthly fee", "enrolment": str(en.id), "month": date.today().strftime("%Y-%m"), "amount": "1200",
         "method": "UPI", "paid_on": date.today().isoformat(), "reference": "UPI123", "notes": ""}
    d.update(over)
    return d


def test_fees_need_login(client):
    for url in ["/admin/fees", "/admin/fees/not-paid", "/admin/students/1/fees/new", "/admin/fees/1"]:
        assert client.get(url).status_code == 302, url


def test_record_fee_makes_receipt(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    p = FeePayment.query.one()
    assert r.status_code == 302 and r.headers["Location"].endswith(f"/admin/fees/{p.id}")
    assert p.amount_paise == 120000 and p.receipt_no == f"{date.today().year}-0001"
    assert p.month == date.today().replace(day=1) and p.course_name == "Keyboard & Piano" and p.student_name == "Anu Test"
    receipt = admin_client.get(f"/admin/fees/{p.id}").data.decode()
    assert p.receipt_no in receipt and "₹1,200.00" in receipt and "Send on WhatsApp" in receipt
    assert "Anu Test" in admin_client.get(f"/admin/students/{s.id}").data.decode()
    assert "₹1,200" in admin_client.get("/admin/fees").data.decode()
    assert "₹1,200" in admin_client.get("/admin/").data.decode()
    # second receipt number
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind="Admission fee", month="", amount="500"))
    assert FeePayment.query.count() == 2 and FeePayment.query.order_by(FeePayment.id.desc()).first().receipt_no.endswith("-0002")


def test_fee_form_validation(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    future = (date.today() + timedelta(days=2)).isoformat()
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, enrolment="", month="", amount="0", paid_on=future))
    body = r.data.decode()
    assert r.status_code == 200 and FeePayment.query.count() == 0
    assert "which course this monthly fee is for" in body and "choose the month" in body
    assert "from ₹1 to ₹1,00,000" in body and "cannot be in the future" in body
    other, other_en = _student_with_course(admin_client, name="Other Kid")
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(other_en))   # another student's course
    assert "choose a course from the list" in r.data.decode() and FeePayment.query.count() == 0


def test_same_month_twice_needs_confirmation(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    assert "already recorded" in r.data.decode() and FeePayment.query.count() == 1
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, confirm_again="1"))
    assert FeePayment.query.count() == 2


def test_not_paid_list(admin_client):
    s, en = _student_with_course(admin_client)
    month = date.today().strftime("%Y-%m")
    page = admin_client.get(f"/admin/fees/not-paid?month={month}").data.decode()
    assert "Anu Test" in page and "Remind" in page
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    assert "Anu Test" not in admin_client.get(f"/admin/fees/not-paid?month={month}").data.decode()
    # a month before the student joined: not listed
    before = (date.today().replace(day=1) - timedelta(days=40)).strftime("%Y-%m")
    assert "Anu Test" not in admin_client.get(f"/admin/fees/not-paid?month={before}").data.decode()


def test_cancel_receipt_keeps_it_and_leaves_totals(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    p = FeePayment.query.one()
    admin_client.post(f"/admin/fees/{p.id}/cancel", data={})                      # reason required
    assert not db.session.get(FeePayment, p.id).cancelled
    admin_client.post(f"/admin/fees/{p.id}/cancel", data={"reason": "Typed wrong amount"})
    p = db.session.get(FeePayment, p.id)
    assert p.cancelled and FeePayment.query.count() == 1
    assert "CANCELLED" in admin_client.get(f"/admin/fees/{p.id}").data.decode()
    assert "₹0" in admin_client.get("/admin/fees").data.decode()
    assert "Anu Test" in admin_client.get("/admin/fees/not-paid").data.decode()    # cancelled = not paid


def test_deleting_student_keeps_fee_receipts(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    admin_client.post(f"/admin/students/{s.id}/delete")
    p = FeePayment.query.one()
    assert p.student_id is None and p.enrolment_id is None and p.student_name == "Anu Test"
    assert admin_client.get(f"/admin/fees/{p.id}").status_code == 200


def test_fee_amount_is_never_filled_in_without_the_owner(admin_client):
    # Suggestions are shown, but the amount box stays empty until the owner chooses.
    s, en = _student_with_course(admin_client)
    form = admin_client.get(f"/admin/students/{s.id}/fees/new").data.decode()
    import re
    amount_input = re.search(r'<input[^>]*name="amount"[^>]*>', form).group(0)
    assert 'value="' not in amount_input or 'value=""' in amount_input


def test_receipt_shows_institute_phone(admin_client):
    from app.models import FeePayment
    s, en = _student_with_course(admin_client)
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en))
    assert "+91 90741 81913" in admin_client.get(f"/admin/fees/{FeePayment.query.one().id}").data.decode()



# ---------------------------------------------------------------- Phase 9B part 2: suggested amounts (owner's worked examples, 11 Dec 2026)

def _join(admin_client, course, class_type, mode, joined, name="Example Kid"):
    from app.models import Student
    admin_client.post("/admin/students/new", data=_student_data(
        name=name, course=course_id(course), class_type=class_type, mode=mode, joined_on=joined.isoformat()))
    s = Student.query.filter_by(name=name).one()
    return s, s.enrolments[0]


def _suggest(admin_client, s, en, kind, month=None):
    q = {"enrolment": en.id, "kind": kind}
    if month:
        q["month"] = month.strftime("%Y-%m")
    return admin_client.get(f"/admin/students/{s.id}/fees/suggest", query_string=q).get_json()


def _past(day):
    """A date this year or last year with the given day of month, never in the future."""
    t = date.today()
    d = t.replace(day=day) if t.day >= day else (t.replace(day=1) - timedelta(days=1)).replace(day=day)
    return d


def test_example_1_guitar_group_joins_early(admin_client):
    joined = _past(5)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    assert _suggest(admin_client, s, en, "Admission fee", joined)["amount"] == 500
    assert _suggest(admin_client, s, en, "Monthly fee", joined)["amount"] == 700          # 500 + 700 = 1,200


def test_example_2_violin_individual_joins_on_20th_half_fee(admin_client):
    joined = _past(20)
    s, en = _join(admin_client, "Violin", "Individual", "At the institute", joined)
    assert _suggest(admin_client, s, en, "Admission fee", joined)["amount"] == 500
    first = _suggest(admin_client, s, en, "Monthly fee", joined)
    assert first["amount"] == 600 and "Half fee" in first["text"]                        # 500 + 600 = 1,100
    next_month = (joined.replace(day=28) + timedelta(days=4)).replace(day=1)
    assert _suggest(admin_client, s, en, "Monthly fee", next_month)["amount"] == 1200     # full fee after


def test_example_3_keyboard_and_dance_two_admissions(admin_client):
    joined = _past(3)
    s, kb = _join(admin_client, "Keyboard & Piano", "Group", "At the institute", joined)
    admin_client.post(f"/admin/students/{s.id}/courses",
                      data={"en-course": course_id("Dance"), "en-start_date": joined.isoformat(),
                            "en-mode": "At the institute", "en-class_type": "Group", "en-level": "Beginner"})
    dance = [e for e in s.enrolments if e.course_name == "Dance"][0]
    total = sum(_suggest(admin_client, s, e, k, joined)["amount"] for e in (kb, dance)
                for k in ("Admission fee", "Monthly fee"))
    assert total == 2300                                                                 # 1,000 + 700 + 600


PACK = "Online classes (4)"


def test_example_4_overseas_online_pays_4_classes_in_advance(admin_client):
    joined = _past(5)
    s, en = _join(admin_client, "Violin", "Individual", "Online (outside India)", joined)
    assert _suggest(admin_client, s, en, "Admission fee", joined)["amount"] is None       # no admission online
    assert _suggest(admin_client, s, en, PACK)["amount"] == 4000                        # 4 × ₹1,000
    assert "4 classes in advance" in _suggest(admin_client, s, en, "Monthly fee", joined)["text"]


def test_example_5_online_inside_india_pays_4_classes_in_advance(admin_client):
    joined = _past(5)
    s, en = _join(admin_client, "Guitar", "Group", "Online (India)", joined)
    assert _suggest(admin_client, s, en, PACK)["amount"] == 2000                        # 4 × ₹500


def _main(html):
    """Only the visible page content (not the <title> in <head>)."""
    return html.split("<main", 1)[1]


def _class_done(admin_client, s, en, day=None, follow=False):
    return admin_client.post(f"/admin/students/{s.id}/courses/{en.id}/class-done",
                             data={"cd-held_on": (day or date.today()).isoformat()}, follow_redirects=follow)


def test_online_4_classes_cycle(admin_client):
    from app.models import Enrolment
    joined = _past(1)
    s, en = _join(admin_client, "Guitar", "Group", "Online (India)", joined)
    due = _main(admin_client.get("/admin/fees/not-paid").data.decode())
    assert "next 4 classes to pay" in due and "Example Kid" in due.split("next 4 classes to pay")[1]   # pay before class 1
    # the form opens on "Online classes (4)" for an online course
    form = admin_client.get(f"/admin/students/{s.id}/fees/new?enrolment={en.id}").data.decode()
    assert 'value="Online classes (4)" selected' in form or 'selected value="Online classes (4)"' in form
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind=PACK, month="", amount="2000"))
    assert db.session.get(Enrolment, en.id).online_balance() == (4, 0, 4)
    assert "Example Kid" not in _main(admin_client.get("/admin/fees/not-paid").data.decode()).split("next 4 classes to pay")[1]
    for _ in range(2):
        _class_done(admin_client, s, en, joined)
    assert "1 paid class left" in _class_done(admin_client, s, en, joined, follow=True).data.decode()
    assert "used all paid classes" in _class_done(admin_client, s, en, joined, follow=True).data.decode()
    en = db.session.get(Enrolment, en.id)
    assert en.online_balance() == (4, 4, 0)
    assert "Example Kid" in _main(admin_client.get("/admin/fees/not-paid").data.decode()).split("next 4 classes to pay")[1]
    # second payment covers classes 5 to 8
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind=PACK, month="", amount="2000"))
    from app.models import FeePayment
    second = FeePayment.query.order_by(FeePayment.id.desc()).first()
    assert "classes 5 to 8" in admin_client.get(f"/admin/fees/{second.id}").data.decode()
    assert db.session.get(Enrolment, en.id).online_balance() == (8, 4, 4)
    # undo removes the last class
    admin_client.post(f"/admin/students/{s.id}/courses/{en.id}/class-undo")
    assert db.session.get(Enrolment, en.id).online_balance() == (8, 3, 5)


def test_class_done_checks(admin_client):
    joined = _past(1)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    assert _class_done(admin_client, s, en).status_code == 404                          # only online courses
    o, oen = _join(admin_client, "Guitar", "Group", "Online (India)", joined, name="Online Kid")
    page = _class_done(admin_client, o, oen, date.today() + timedelta(days=2), follow=True).data.decode()
    assert "cannot be in the future" in page and oen.classes_held == []
    page = _class_done(admin_client, o, oen, joined - timedelta(days=1), follow=True).data.decode()
    assert "before the course start date" in page
    assert "Online Kid" in admin_client.get("/admin/online-classes").data.decode()
    assert "Example Kid" not in admin_client.get("/admin/online-classes").data.decode()


def test_4_class_payment_only_for_online_courses(admin_client):
    from app.models import FeePayment
    joined = _past(1)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind=PACK, month="", amount="2000"))
    assert "only for online courses" in r.data.decode() and FeePayment.query.count() == 0
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind=PACK, enrolment="", month="", amount="2000"))
    assert "choose the online course" in r.data.decode() and FeePayment.query.count() == 0


def test_beginner_and_advanced_pay_the_same(admin_client):
    joined = _past(2)
    s, en = _join(admin_client, "Keyboard & Piano", "Individual", "At the institute", joined)
    en.level = "Advanced"; db.session.commit()
    assert _suggest(admin_client, s, en, "Monthly fee", joined)["amount"] == 1200


def test_suggest_checks_the_student(admin_client):
    joined = _past(2)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    other, _ = _join(admin_client, "Guitar", "Group", "At the institute", joined, name="Other Kid")
    r = admin_client.get(f"/admin/students/{other.id}/fees/suggest", query_string={"enrolment": en.id, "kind": "Monthly fee"})
    assert r.status_code == 404


def test_fee_rates_page_changes_suggestions(admin_client):
    from app.models import FeeRate
    joined = _past(2)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    key = f"course-{en.course_id}-Group"
    page = admin_client.get("/admin/fees/rates").data.decode()
    assert 'name="admission"' in page and f'name="{key}"' in page and 'value="700"' in page
    data = {k.key: str(k.rupees) for k in FeeRate.query.all()}
    r = admin_client.post("/admin/fees/rates", data=dict(data, **{key: "abc"}))
    assert "Nothing was saved" in r.data.decode() and db.session.get(FeeRate, key).rupees == 700
    admin_client.post("/admin/fees/rates", data=dict(data, **{key: "750"}))
    assert _suggest(admin_client, s, en, "Monthly fee", joined)["amount"] == 750
    admin_client.post("/admin/fees/rates", data=dict(data, **{key: ""}))                 # empty = no fee set
    assert "No group fee is set" in _suggest(admin_client, s, en, "Monthly fee", joined)["text"]


def test_fee_rates_never_on_public_site(client):
    for url in ["/", "/courses", "/contact"]:
        body = client.get(url).data.decode()
        assert "1,200" not in body and "1200" not in body, url
        assert "Contact us for online fees" in body or url == "/contact"


def test_not_paid_list_shows_usual_fee(admin_client):
    joined = _past(5)
    _join(admin_client, "Guitar", "Group", "At the institute", joined)
    page = admin_client.get(f"/admin/fees/not-paid?month={joined.strftime('%Y-%m')}").data.decode()
    assert "Usual fee" in page and "₹700" in page



def test_fee_pages_have_clean_titles_and_script_in_page(admin_client):
    import re
    joined = _past(1)
    s, en = _join(admin_client, "Guitar", "Group", "Online (India)", joined)
    for url in ["/admin/fees", "/admin/fees/not-paid", "/admin/online-classes", "/admin/fees/rates",
                f"/admin/students/{s.id}", f"/admin/students/{s.id}/fees/new"]:
        html = admin_client.get(url).data.decode()
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        assert "<" not in title and len(title) < 120, url
    form = _main(admin_client.get(f"/admin/students/{s.id}/fees/new").data.decode())
    assert "fetch(f.dataset.suggest" in form and "Online students: next 4 classes to pay" in _main(
        admin_client.get("/admin/fees/not-paid").data.decode())



def test_online_course_cannot_be_saved_as_monthly_fee(admin_client):
    # Found when the owner tried it: ₹2,000 for an online course was saved as a "Monthly fee".
    from app.models import FeePayment
    s, en = _join(admin_client, "Guitar", "Individual", "Online (India)", _past(1))
    form = _main(admin_client.get(f"/admin/students/{s.id}/fees/new").data.decode())   # opened from the student page
    assert f'value="{en.id}" selected' in form or f'selected value="{en.id}"' in form      # only course chosen
    assert 'value="Online classes (4)" selected' in form or 'selected value="Online classes (4)"' in form
    assert f'data-online="{en.id}"' in form
    r = admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind="Monthly fee", amount="2000"))
    assert "online classes are paid 4 at a time" in r.data.decode() and FeePayment.query.count() == 0
    admin_client.post(f"/admin/students/{s.id}/fees/new", data=_fee(en, kind=PACK, month="", amount="2000"))
    assert db.session.get(type(en), en.id).online_balance()[0] == 4



# ---------------------------------------------------------------- Pay Fees on the website (Razorpay TEST mode)

def _find(client, name="Example Kid", phone="98470 12345", **over):
    data = {"student_name": name, "phone": phone, "website": ""}
    data.update(over)
    return client.post("/pay-fees", data=data)


def _start(client, s, item_enrolment, kind, month=""):
    return client.post("/pay-fees/start", data={"csrf_token": "", "student": s.id, "enrolment": item_enrolment.id,
                                                "kind": kind, "month": month})


def test_pay_fees_page_in_menu_and_sitemap(client):
    home = client.get("/").data.decode()
    assert 'href="/pay-fees"' in home and "Pay Fees" in home
    page = client.get("/pay-fees").data.decode()
    assert "TEST MODE" in page and "Find my fees" in page
    assert "/pay-fees" in client.get("/sitemap.xml").data.decode()


def test_parent_pays_monthly_fee_on_website(admin_client, client, fake_razorpay):
    from app.models import FeePayment, PaymentRequest
    joined = _past(3)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    admin_client.post("/admin/logout")
    r = _find(client, name="  example   KID ", phone="+91 98470 12345")      # spacing, case and +91 do not matter
    assert r.status_code == 302 and r.headers["Location"].endswith("/pay-fees/choose")
    choose = client.get("/pay-fees/choose").data.decode()
    month = date.today().replace(day=1)
    assert "Example Kid" in choose and f"Guitar: {month.strftime('%B %Y')} fee" in choose and "Pay ₹700" in choose
    r = _start(client, s, en, "Monthly fee", month.isoformat())
    pr = PaymentRequest.query.one()
    assert r.headers["Location"].endswith(f"/pay/{pr.token}") and pr.amount_paise == 70000
    assert "Example Kid" not in pr.purpose                                    # child's name not sent to Razorpay
    client.post(f"/pay/{pr.token}/order")
    client.post(f"/pay/{pr.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_W1",
                                                 "razorpay_signature": _sign("order_TEST1", "pay_W1")})
    fp = FeePayment.query.one()
    assert fp.kind == "Monthly fee" and fp.month == month and fp.amount_paise == 70000
    assert fp.method == "Razorpay (test)" and fp.reference == "pay_W1" and fp.student_id == s.id
    assert fp.receipt_no in client.get(f"/pay/{pr.token}/result").data.decode()
    # this month is now paid: next offer is next month (paid in advance)
    nxt = (month.replace(day=28) + timedelta(days=4)).replace(day=1)
    assert f"Guitar: {nxt.strftime('%B %Y')} fee" in client.get("/pay-fees/choose").data.decode()
    # verifying again does not make a second receipt
    client.post(f"/pay/{pr.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_W1",
                                                 "razorpay_signature": _sign("order_TEST1", "pay_W1")})
    assert FeePayment.query.count() == 1


def test_parent_pays_4_online_classes(admin_client, client, fake_razorpay):
    from app.models import Enrolment, PaymentRequest
    s, en = _join(admin_client, "Violin", "Individual", "Online (outside India)", _past(1))
    admin_client.post("/admin/logout")
    _find(client)
    choose = client.get("/pay-fees/choose").data.decode()
    assert "Violin: next 4 online classes" in choose and "Pay ₹4,000" in choose and "No paid classes left" in choose
    _start(client, s, en, "Online classes (4)")
    pr = PaymentRequest.query.one()
    client.post(f"/pay/{pr.token}/order")
    client.post(f"/pay/{pr.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_W2",
                                                 "razorpay_signature": _sign("order_TEST1", "pay_W2")})
    assert db.session.get(Enrolment, en.id).online_balance() == (4, 0, 4)
    assert "4 paid classes left" in client.get("/pay-fees/choose").data.decode()


def test_pay_fees_amount_never_from_browser(admin_client, client, fake_razorpay):
    from app.models import PaymentRequest
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", _past(3))
    other, oen = _join(admin_client, "Guitar", "Group", "At the institute", _past(3), name="Other Kid")
    admin_client.post("/admin/logout")
    _find(client)
    month = date.today().replace(day=1).isoformat()
    client.post("/pay-fees/start", data={"student": s.id, "enrolment": en.id, "kind": "Monthly fee",
                                         "month": month, "amount": "1"})      # extra amount field is ignored
    assert PaymentRequest.query.one().amount_paise == 70000
    r = _start(client, other, oen, "Monthly fee", month)                     # not the student that was found
    assert r.headers["Location"].endswith("/pay-fees") and PaymentRequest.query.count() == 1
    r = _start(client, s, en, "Admission fee")                                # admission is not offered online
    assert PaymentRequest.query.count() == 1


def test_pay_fees_wrong_details_and_limits(admin_client, client, app):
    from app.models import PaymentRequest
    _join(admin_client, "Guitar", "Group", "At the institute", _past(3))
    admin_client.post("/admin/logout")
    assert "could not find a student" in _find(client, phone="90000 00000").data.decode()
    assert "could not find a student" in _find(client, name="Someone Else").data.decode()
    assert "could not find a student" in _find(client, name="Exam").data.decode()     # part of a name is not enough
    assert client.get("/pay-fees/choose").status_code == 302                  # nothing found: no access
    assert "could not find" in _find(client, website="http://spam").data.decode()   # spam trap
    first_name_only = app.test_client()
    assert _find(first_name_only, name="example").status_code == 302          # first name alone is enough
    from app import online_fees
    for _ in range(online_fees.MAX_LOOKUPS):
        _find(client, name="Wrong Name")
    assert "Too many tries" in _find(client).data.decode()                    # even correct details are paused
    assert PaymentRequest.query.count() == 0


def test_left_students_cannot_pay_online(admin_client, client):
    joined = _past(3)
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", joined)
    d = _student_data(name="Example Kid", course=course_id("Guitar"), joined_on=joined.isoformat(), status="Left",
                      left_on=joined.isoformat())
    admin_client.post(f"/admin/students/{s.id}/edit", data=d)
    admin_client.post("/admin/logout")
    assert "could not find a student" in _find(client).data.decode()


def test_admin_sees_website_payment_and_receipt(admin_client, client, fake_razorpay):
    from app.models import FeePayment, PaymentRequest
    s, en = _join(admin_client, "Guitar", "Group", "At the institute", _past(3))
    _find(client)
    _start(client, s, en, "Monthly fee", date.today().replace(day=1).isoformat())
    pr = PaymentRequest.query.one()
    client.post(f"/pay/{pr.token}/order")
    client.post(f"/pay/{pr.token}/verify", json={"razorpay_order_id": "order_TEST1", "razorpay_payment_id": "pay_W3",
                                                 "razorpay_signature": _sign("order_TEST1", "pay_W3")})
    fp = FeePayment.query.one()
    page = admin_client.get(f"/admin/payments/{pr.id}").data.decode()
    assert "Pay Fees page" in page and fp.receipt_no in page
    assert "TEST MODE" in admin_client.get(f"/admin/fees/{fp.id}").data.decode()
    assert "₹0" in admin_client.get("/admin/").data.decode().split("Fees recorded this month")[0][-200:]   # test money not counted
