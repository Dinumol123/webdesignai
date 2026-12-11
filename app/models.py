from datetime import date, datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class Admin(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "admins"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class LoginAttempt(db.Model):
    __tablename__ = "login_attempts"
    id = db.Column(db.Integer, primary_key=True)
    ip = db.Column(db.String(64), index=True, nullable=False)
    attempted_at = db.Column(db.DateTime, default=utcnow, index=True, nullable=False)


class Setting(db.Model):
    """Editable website text and contact details (key/value)."""
    __tablename__ = "settings"
    key = db.Column(db.String(64), primary_key=True)
    value = db.Column(db.Text, nullable=False, default="")


class Course(TimestampMixin, db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    icon = db.Column(db.String(20), default="note", nullable=False)  # note | dance
    tags = db.Column(db.String(255), default="")  # comma separated, shown on cards
    description = db.Column(db.Text, default="")
    levels = db.Column(db.String(255), default="")
    exams = db.Column(db.String(255), default="")
    class_info = db.Column(db.String(255), default="")
    institute_timing = db.Column(db.String(255), default="")
    online_info = db.Column(db.String(255), default="")
    price_from = db.Column(db.Integer, nullable=True)
    image_filename = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, default=0, nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)

    @property
    def tag_list(self):
        return [t.strip() for t in (self.tags or "").split(",") if t.strip()]


class Achievement(TimestampMixin, db.Model):
    __tablename__ = "achievements"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    icon = db.Column(db.String(20), default="star", nullable=False)  # cert | award | star
    pending_note = db.Column(db.String(255), default="")  # "to be confirmed" note, admin-only
    image_filename = db.Column(db.String(255), nullable=True)
    show_on_home = db.Column(db.Boolean, default=True, nullable=False)
    sort_order = db.Column(db.Integer, default=0, nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)


class Event(TimestampMixin, db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    event_date = db.Column(db.Date, nullable=True, index=True)
    venue = db.Column(db.String(160), default="")
    description = db.Column(db.Text, default="")
    cover_image = db.Column(db.String(255), nullable=True)
    is_published = db.Column(db.Boolean, default=True, nullable=False)

    @property
    def is_upcoming(self):
        return self.event_date is not None and self.event_date >= date.today()


class GalleryItem(db.Model):
    __tablename__ = "gallery_items"
    id = db.Column(db.Integer, primary_key=True)
    image_filename = db.Column(db.String(255), nullable=False)
    caption = db.Column(db.String(255), default="")
    category = db.Column(db.String(40), default="Institute", nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


ENQUIRY_STATUSES = ["New", "Contacted", "Admitted", "Closed"]


class Enquiry(TimestampMixin, db.Model):
    __tablename__ = "enquiries"
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(120), nullable=False)
    student_age = db.Column(db.Integer, nullable=False)
    parent_name = db.Column(db.String(120), default="")
    phone = db.Column(db.String(30), nullable=False, index=True)
    email = db.Column(db.String(160), default="")
    # Keep the course name as text too, so history survives if a course is deleted.
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    course_name = db.Column(db.String(120), nullable=False)
    mode = db.Column(db.String(30), nullable=False)  # At the institute | Online
    location = db.Column(db.String(160), default="")
    message = db.Column(db.Text, default="")
    consent = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(20), default="New", nullable=False, index=True)
    admin_notes = db.Column(db.Text, default="")

    course = db.relationship("Course")


PAYMENT_STATUSES = ["Pending", "Paid", "Failed", "Cancelled"]


class PaymentRequest(TimestampMixin, db.Model):
    """A payment link the owner creates for one payer (Razorpay TEST mode).
    The owner types the amount; the website never calculates fees."""
    __tablename__ = "payment_requests"
    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(64), unique=True, nullable=False, index=True)  # secret part of the link
    payer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(160), default="")
    purpose = db.Column(db.String(160), nullable=False)     # e.g. "Keyboard – January fee"
    amount_paise = db.Column(db.Integer, nullable=False)    # ₹1 = 100 paise
    status = db.Column(db.String(20), default="Pending", nullable=False, index=True)
    test_mode = db.Column(db.Boolean, default=True, nullable=False)
    razorpay_order_id = db.Column(db.String(64), default="", index=True)
    razorpay_payment_id = db.Column(db.String(64), default="")
    razorpay_signature = db.Column(db.String(128), default="")
    payment_method = db.Column(db.String(30), default="")   # card / upi / netbanking ... (from Razorpay)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    last_error = db.Column(db.String(300), default="")
    paid_at = db.Column(db.DateTime, nullable=True)
    admin_notes = db.Column(db.Text, default="")

    @property
    def amount_rupees(self):
        return self.amount_paise / 100

    @property
    def can_pay(self):
        return self.status in ("Pending", "Failed")


DATA_REQUEST_STATUSES = ["New", "Completed", "Rejected"]


class DataRequest(TimestampMixin, db.Model):
    """A request to delete someone's personal data (DPDP Act right to erasure).
    Kept small on purpose: it is the record that we handled the request."""
    __tablename__ = "data_requests"
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(30), nullable=False, index=True)
    name = db.Column(db.String(120), default="")
    message = db.Column(db.String(1000), default="")
    status = db.Column(db.String(20), default="New", nullable=False, index=True)
    outcome = db.Column(db.String(500), default="")   # what was deleted / why rejected
    completed_at = db.Column(db.DateTime, nullable=True)
