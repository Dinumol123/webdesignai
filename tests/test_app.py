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
    assert "Open larger map" in body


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
    assert "Please tick the box" in body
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
    r = admin_client.post("/admin/settings", data={"section": "text", "visiting_hours": "10:00 AM – 7:00 PM",
                                                   "hero_title": "Learn music with joy"})
    assert r.status_code == 302
    home = admin_client.get("/").data.decode()
    assert "10:00 AM – 7:00 PM" in home and "Learn music with joy" in home


def test_settings_html_is_escaped(admin_client):
    admin_client.post("/admin/settings", data={"section": "text", "hero_title": "<script>alert(1)</script>"})
    assert b"<script>alert(1)</script>" not in admin_client.get("/").data
