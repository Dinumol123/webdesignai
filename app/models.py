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


# ---------------------------------------------------------------- Phase 9A: student register
# Admin-only. Student names are NEVER shown on the public website (owner's rule).
# No fee amounts or fee calculations here: fees wait until the owner confirms the full rules.

STUDENT_STATUSES = ["Active", "Left"]
CLASS_TYPES = ["Group", "Individual"]
LEVELS = ["Beginner", "Advanced"]
CLASS_MODES = ["At the institute", "Online (India)", "Online (outside India)"]   # online fee differs (FEE-07, FEE-07b)


class Student(TimestampMixin, db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    parent_name = db.Column(db.String(120), default="")
    phone = db.Column(db.String(30), nullable=False, index=True)
    email = db.Column(db.String(160), default="")
    location = db.Column(db.String(160), default="")          # country / city for online students
    joined_on = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="Active", nullable=False, index=True)
    left_on = db.Column(db.Date, nullable=True)
    photo_permission = db.Column(db.Boolean, default=False, nullable=False)  # written parental permission on file
    notes = db.Column(db.Text, default="")
    enquiry_id = db.Column(db.Integer, db.ForeignKey("enquiries.id", ondelete="SET NULL"), nullable=True)

    enrolments = db.relationship("Enrolment", back_populates="student", cascade="all, delete-orphan",
                                 order_by="Enrolment.start_date")

    def age_on(self, day):
        if not self.date_of_birth:
            return None
        b = self.date_of_birth
        return day.year - b.year - ((day.month, day.day) < (b.month, b.day))

    @property
    def active_enrolments(self):
        return [e for e in self.enrolments if e.is_active]


class Enrolment(TimestampMixin, db.Model):
    """One course a student takes (a student can take several)."""
    __tablename__ = "enrolments"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    course_name = db.Column(db.String(120), nullable=False)   # kept if the course is deleted
    mode = db.Column(db.String(30), nullable=False)
    class_type = db.Column(db.String(20), nullable=False)
    level = db.Column(db.String(20), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)

    student = db.relationship("Student", back_populates="enrolments")
    course = db.relationship("Course")
    classes_held = db.relationship("ClassHeld", back_populates="enrolment", cascade="all, delete-orphan",
                                   order_by="ClassHeld.held_on")

    @property
    def is_active(self):
        return self.end_date is None

    @property
    def is_online(self):
        return self.mode.startswith("Online")

    def online_balance(self):
        """(classes paid, classes done, classes left). Paid = 4 per non-cancelled 4-class payment."""
        packs = FeePayment.query.filter_by(enrolment_id=self.id, kind=ONLINE_PACK_KIND, cancelled=False).count()
        paid = packs * ONLINE_PACK_CLASSES
        done = len(self.classes_held)
        return paid, done, paid - done


# ---------------------------------------------------------------- Phase 9B part 1: fee record book
# The owner TYPES every amount. Nothing here calculates a fee (owner's rule 6: the full fee table is not confirmed).
# Fee records are accounting records: they are never deleted (a mistake is "cancelled"), and they are kept
# if the student record is deleted (student_name text is kept).

ONLINE_PACK_CLASSES = 4   # owner, 11 Dec 2026: online students pay in advance for 4 classes at a time
ONLINE_PACK_KIND = "Online classes (4)"
FEE_KINDS = ["Monthly fee", ONLINE_PACK_KIND, "Admission fee", "Other"]
FEE_METHODS = ["Cash", "UPI", "Bank transfer", "Other"]
ONLINE_METHOD_TEST = "Razorpay (test)"     # paid by the parent on the website, Razorpay TEST mode


class FeePayment(TimestampMixin, db.Model):
    __tablename__ = "fee_payments"
    id = db.Column(db.Integer, primary_key=True)
    receipt_no = db.Column(db.String(20), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="SET NULL"), nullable=True, index=True)
    student_name = db.Column(db.String(120), nullable=False)       # kept if the student record is deleted
    enrolment_id = db.Column(db.Integer, db.ForeignKey("enrolments.id", ondelete="SET NULL"), nullable=True, index=True)
    course_name = db.Column(db.String(120), default="")
    kind = db.Column(db.String(20), nullable=False)
    month = db.Column(db.Date, nullable=True)                       # first day of the month the fee is for
    amount_paise = db.Column(db.Integer, nullable=False)            # typed by the owner; ₹1 = 100 paise
    method = db.Column(db.String(20), nullable=False)
    paid_on = db.Column(db.Date, nullable=False)
    reference = db.Column(db.String(80), default="")                # e.g. UPI reference
    notes = db.Column(db.Text, default="")
    cancelled = db.Column(db.Boolean, default=False, nullable=False)
    cancel_reason = db.Column(db.String(300), default="")

    student = db.relationship("Student")

    @property
    def amount_rupees(self):
        return self.amount_paise / 100

    @staticmethod
    def next_receipt_no(year):
        prefix = f"{year}-"
        n = FeePayment.query.filter(FeePayment.receipt_no.like(prefix + "%")).count()
        return f"{prefix}{n + 1:04d}"


# ---------------------------------------------------------------- Phase 9B part 2: fee rates (owner-confirmed 11 Dec 2026)

class FeeRate(db.Model):
    """One fee amount in whole rupees, editable by the owner under Fees → Fee rates.
    Keys: "admission", "online_india_per_class", "online_overseas_per_class",
    "course-<id>-Group", "course-<id>-Individual". Beginner and Advanced pay the same (owner)."""
    __tablename__ = "fee_rates"
    key = db.Column(db.String(64), primary_key=True)
    rupees = db.Column(db.Integer, nullable=False)


class ClassHeld(TimestampMixin, db.Model):
    """One online class given ("Class done"), used to know when the next 4-class payment is due."""
    __tablename__ = "classes_held"
    id = db.Column(db.Integer, primary_key=True)
    enrolment_id = db.Column(db.Integer, db.ForeignKey("enrolments.id", ondelete="CASCADE"), nullable=False, index=True)
    held_on = db.Column(db.Date, nullable=False)

    enrolment = db.relationship("Enrolment", back_populates="classes_held")



# ---------------------------------------------------------------- Pay Fees on the website (Razorpay TEST mode)

class FeeCheckout(TimestampMixin, db.Model):
    """Links a website payment (PaymentRequest) to the student fee it pays for.
    When the payment is verified as Paid, a FeePayment receipt is created once."""
    __tablename__ = "fee_checkouts"
    id = db.Column(db.Integer, primary_key=True)
    payment_request_id = db.Column(db.Integer, db.ForeignKey("payment_requests.id", ondelete="CASCADE"),
                                   unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="SET NULL"), nullable=True, index=True)
    enrolment_id = db.Column(db.Integer, db.ForeignKey("enrolments.id", ondelete="SET NULL"), nullable=True, index=True)
    kind = db.Column(db.String(20), nullable=False)
    month = db.Column(db.Date, nullable=True)
    fee_payment_id = db.Column(db.Integer, db.ForeignKey("fee_payments.id", ondelete="SET NULL"), nullable=True)

    payment_request = db.relationship("PaymentRequest")
    student = db.relationship("Student")
    enrolment = db.relationship("Enrolment")
    fee_payment = db.relationship("FeePayment")


class PayLookupAttempt(db.Model):
    """Failed "find my fees" lookups per IP, to stop people guessing names and numbers."""
    __tablename__ = "pay_lookup_attempts"
    id = db.Column(db.Integer, primary_key=True)
    ip = db.Column(db.String(64), index=True, nullable=False)
    attempted_at = db.Column(db.DateTime, default=utcnow, index=True, nullable=False)
