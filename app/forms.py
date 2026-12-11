from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms.fields import MonthField
from wtforms import (BooleanField, DateField, DecimalField, IntegerField, PasswordField,
                     SelectField, StringField, TextAreaField)
from wtforms.validators import (DataRequired, Email, EqualTo, InputRequired, Length, NumberRange, Optional,
                                Regexp)

from .models import (CLASS_MODES, CLASS_TYPES, ENQUIRY_STATUSES, FEE_KINDS, FEE_METHODS, LEVELS, ONLINE_PACK_KIND,
                     STUDENT_STATUSES)

PHOTO = FileField("Photo", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG or WEBP photos.")])


# ------------------------------------------------------------------ public

class EnquiryForm(FlaskForm):
    student_name = StringField("Student's name", validators=[DataRequired("Please enter the student's name."), Length(max=120)])
    student_age = IntegerField("Student's age", validators=[DataRequired("Please enter the student's age."),
                                                            NumberRange(min=2, max=100, message="Please enter a valid age.")])
    parent_name = StringField("Parent's name (for children)", validators=[Optional(), Length(max=120)])
    phone = StringField("Phone / WhatsApp number", validators=[
        DataRequired("Please enter a phone number."),
        Regexp(r"^\+?[0-9\s\-]{8,20}$", message="Please enter a valid phone number (digits only, you may start with +)."),
    ])
    email = StringField("Email", validators=[Optional(), Email("Please enter a valid email address."), Length(max=160)])
    course = SelectField("Course interested in", validators=[DataRequired("Please choose a course.")])
    mode = SelectField("Online or at the institute?", choices=[("", "Please choose"), ("At the institute", "At the institute"), ("Online", "Online")],
                       validators=[DataRequired("Please choose online or at the institute.")])
    location = StringField("Country / city (for online students)", validators=[Optional(), Length(max=160)])
    message = TextAreaField("Message", validators=[Optional(), Length(max=2000)])
    consent = BooleanField("I have read and agree to the Privacy Policy and the Terms & Conditions, and I agree that "
                           "Mewije Music Academy may use these details to reply to this enquiry. If the student is "
                           "under 18, I am their parent or guardian.",
                           validators=[DataRequired("Please tick this box to agree to the Privacy Policy and Terms & Conditions. "
                                                    "We cannot send your enquiry without it.")])
    website = StringField("Leave this empty")  # spam trap, hidden from people


# ------------------------------------------------------------------ admin

# ------------------------------------------------------------------ Phase 9A: students (admin only)

def _not_future(form, field):
    from datetime import date
    from wtforms.validators import ValidationError
    if field.data and field.data > date.today():
        raise ValidationError("This date cannot be in the future.")


class EnrolmentForm(FlaskForm):
    course = SelectField("Course", validators=[DataRequired("Please choose a course.")])
    mode = SelectField("Where", choices=[("", "Please choose")] + [(m, m) for m in CLASS_MODES],
                       validators=[DataRequired("Please choose where the classes are.")])
    class_type = SelectField("Class type", choices=[(c, c) for c in CLASS_TYPES])
    level = SelectField("Level", choices=[(lv, lv) for lv in LEVELS])
    start_date = DateField("Start date", validators=[DataRequired("Please choose the start date.")])


class StudentForm(FlaskForm):
    name = StringField("Student's name", validators=[DataRequired("Please enter the student's name."), Length(max=120)])
    date_of_birth = DateField("Date of birth (optional)", validators=[Optional(), _not_future])
    parent_name = StringField("Parent's / guardian's name", validators=[Optional(), Length(max=120)])
    phone = StringField("Phone / WhatsApp", validators=[
        DataRequired("Please enter a phone number."),
        Regexp(r"^\+?[0-9\s\-]{8,20}$", message="Please enter a valid phone number (digits only, you may start with +)."),
    ])
    email = StringField("Email (optional)", validators=[Optional(), Email("Please enter a valid email address."), Length(max=160)])
    location = StringField("Country / city (for online students)", validators=[Optional(), Length(max=160)])
    joined_on = DateField("Joined on", validators=[DataRequired("Please choose the joining date."), _not_future])
    status = SelectField("Status", choices=[(s, s) for s in STUDENT_STATUSES])
    left_on = DateField("Left on (if the student has left)", validators=[Optional()])
    photo_permission = BooleanField("Written parental permission for photos is on file")
    notes = TextAreaField("Your notes (private)", validators=[Optional(), Length(max=4000)])

    def validate(self, extra_validators=None):
        # Checked here, not in validate_left_on: Optional() skips field validators when the box is empty.
        ok = super().validate(extra_validators)
        left = self.left_on.data
        if self.status.data == "Left" and not left and not self.left_on.errors:
            self.left_on.errors = list(self.left_on.errors) + ["Please enter the date the student left."]
            ok = False
        if left and self.joined_on.data and left < self.joined_on.data:
            self.left_on.errors = list(self.left_on.errors) + ["The leaving date cannot be before the joining date."]
            ok = False
        return ok


class NewStudentForm(StudentForm):
    """New student + their first course in one go."""
    course = SelectField("First course", validators=[DataRequired("Please choose a course.")])
    mode = SelectField("Where", choices=[("", "Please choose")] + [(m, m) for m in CLASS_MODES],
                       validators=[DataRequired("Please choose where the classes are.")])
    class_type = SelectField("Class type", choices=[(c, c) for c in CLASS_TYPES])
    level = SelectField("Level", choices=[(lv, lv) for lv in LEVELS])


class EndEnrolmentForm(FlaskForm):
    end_date = DateField("Last class date", validators=[DataRequired("Please choose the date.")])


class FeePaymentForm(FlaskForm):
    """The owner types the amount. Nothing is calculated (fee rules not fully confirmed)."""
    kind = SelectField("What is it for?", choices=[(k, k) for k in FEE_KINDS])
    enrolment = SelectField("Course", choices=[], validate_choice=False)
    month = MonthField("Month", validators=[Optional()])
    amount = DecimalField("Amount received (₹)", places=2, validators=[
        InputRequired("Please enter the amount."),
        NumberRange(min=1, max=100000, message="Enter an amount from ₹1 to ₹1,00,000."),
    ])
    method = SelectField("Paid by", choices=[(m, m) for m in FEE_METHODS])
    paid_on = DateField("Date received", validators=[DataRequired("Please choose the date."), _not_future])
    reference = StringField("Reference (optional)", validators=[Optional(), Length(max=80)])
    notes = TextAreaField("Your notes (private)", validators=[Optional(), Length(max=2000)])

    def validate(self, extra_validators=None):
        ok = super().validate(extra_validators)
        valid_ids = {v for v, _ in self.enrolment.choices if v}
        if self.enrolment.data and self.enrolment.data not in valid_ids:
            self.enrolment.errors = list(self.enrolment.errors) + ["Please choose a course from the list."]
            ok = False
        if self.kind.data == ONLINE_PACK_KIND and not self.enrolment.data:
            self.enrolment.errors = list(self.enrolment.errors) + ["Please choose the online course these 4 classes are for."]
            ok = False
        if self.kind.data == "Monthly fee":
            if not self.enrolment.data:
                self.enrolment.errors = list(self.enrolment.errors) + ["Please choose which course this monthly fee is for."]
                ok = False
            if not self.month.data and not self.month.errors:
                self.month.errors = list(self.month.errors) + ["Please choose the month this fee is for."]
                ok = False
        return ok


class ClassDoneForm(FlaskForm):
    held_on = DateField("Class date", validators=[DataRequired("Please choose the class date."), _not_future])


class FeeCancelForm(FlaskForm):
    reason = StringField("Why are you cancelling this receipt?", validators=[
        DataRequired("Please give a short reason."), Length(max=300)])


class PayFeesLookupForm(FlaskForm):
    """Public 'Pay Fees' page: find the student's fees with details we already have."""
    student_name = StringField("Student's name", validators=[
        DataRequired("Please enter the student's name."), Length(max=120)])
    phone = StringField("Phone number you gave us", validators=[
        DataRequired("Please enter the phone number you gave us."),
        Regexp(r"^\+?[0-9\s\-]{8,20}$", message="Please enter a valid phone number (digits only, you may start with +)."),
    ])
    website = StringField("Leave this empty")  # spam trap, hidden from people


class DataRequestForm(FlaskForm):
    """Public 'Request data deletion' form (DPDP Act right to erasure)."""
    phone = StringField("Phone / WhatsApp number you used", validators=[
        DataRequired("Please enter the phone number you gave us."),
        Regexp(r"^\+?[0-9\s\-]{8,20}$", message="Please enter a valid phone number (digits only, you may start with +)."),
    ])
    name = StringField("Your name (optional)", validators=[Optional(), Length(max=120)])
    message = TextAreaField("Anything we should know? (optional)", validators=[Optional(), Length(max=1000)])
    confirm = BooleanField("This is my own data, or my child's data and I am their parent or guardian.",
                           validators=[DataRequired("Please tick this box to confirm the data is yours or your child's.")])
    website = StringField("Leave this empty")  # spam trap, hidden from people


class DataRequestCompleteForm(FlaskForm):
    verified = BooleanField("I have confirmed with this person (for example by calling the number) that the request is genuine.",
                            validators=[DataRequired("Please confirm you have checked the request is genuine.")])


class DataRequestRejectForm(FlaskForm):
    reason = StringField("Reason (only you can see this)", validators=[DataRequired("Please give a short reason."), Length(max=300)])


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=64)])
    password = PasswordField("Password", validators=[DataRequired()])


class FirstSetupForm(FlaskForm):
    username = StringField("Choose a username", validators=[DataRequired("Please choose a username."), Length(min=3, max=64)])
    password = PasswordField("Choose a password", validators=[DataRequired(), Length(min=10, message="Use at least 10 characters.")])
    confirm = PasswordField("Type the password again", validators=[DataRequired(), EqualTo("password", "The two passwords do not match.")])


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Current password", validators=[DataRequired()])
    new_password = PasswordField("New password", validators=[DataRequired(), Length(min=10, message="Use at least 10 characters.")])
    confirm = PasswordField("Type the new password again", validators=[DataRequired(), EqualTo("new_password", "The two passwords do not match.")])


class CourseForm(FlaskForm):
    title = StringField("Course name", validators=[DataRequired(), Length(max=120)])
    icon = SelectField("Picture symbol (when no photo)", choices=[("note", "Music note"), ("dance", "Dancer")])
    tags = StringField("Short labels on the card (separate with commas)", validators=[Optional(), Length(max=255)],
                       description="e.g. Beginner–Advanced, ABRSM & RSL exams, Online too")
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    levels = StringField("Levels / styles", validators=[Optional(), Length(max=255)])
    exams = StringField("Grade exams", validators=[Optional(), Length(max=255)])
    class_info = StringField("Class details", validators=[Optional(), Length(max=255)])
    institute_timing = StringField("At the institute", validators=[Optional(), Length(max=255)])
    online_info = StringField("Online", validators=[Optional(), Length(max=255)])
    price_from = IntegerField("Starting price per month (₹) – leave empty to hide", validators=[Optional(), NumberRange(min=0, max=1000000)])
    photo = PHOTO
    remove_photo = BooleanField("Remove the current photo")
    sort_order = IntegerField("Position in the list (1 = first)", default=1, validators=[Optional()])
    is_published = BooleanField("Show this course on the website", default=True)


class AchievementForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=160)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)],
                                description="Do not include student names without parents' written permission.")
    icon = SelectField("Symbol", choices=[("star", "Star"), ("award", "Award medal"), ("cert", "Certificate")])
    pending_note = StringField("Still to confirm (shown as a yellow label – clear it when confirmed)", validators=[Optional(), Length(max=255)])
    photo = PHOTO
    remove_photo = BooleanField("Remove the current photo")
    show_on_home = BooleanField("Also show on the Home page", default=True)
    sort_order = IntegerField("Position in the list (1 = first)", default=1, validators=[Optional()])
    is_published = BooleanField("Show on the website", default=True)


class EventForm(FlaskForm):
    title = StringField("Event name", validators=[DataRequired(), Length(max=160)])
    event_date = DateField("Date", validators=[Optional()])
    venue = StringField("Venue", validators=[Optional(), Length(max=160)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=4000)])
    photo = PHOTO
    remove_photo = BooleanField("Remove the current photo")
    is_published = BooleanField("Show on the website", default=True)


GALLERY_CATEGORIES = ["Institute", "Classes", "Performances", "Events"]


class GalleryUploadForm(FlaskForm):
    photo = FileField("Photo", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG or WEBP photos.")])
    caption = StringField("Caption", validators=[Optional(), Length(max=255)])
    category = SelectField("Category", choices=[(c, c) for c in GALLERY_CATEGORIES])
    permission = BooleanField("I have permission to publish this photo (written parent permission if children are recognisable).",
                              validators=[DataRequired("Please confirm you have permission to publish this photo.")])
    is_published = BooleanField("Show on the website", default=True)


class GalleryEditForm(FlaskForm):
    caption = StringField("Caption", validators=[Optional(), Length(max=255)])
    category = SelectField("Category", choices=[(c, c) for c in GALLERY_CATEGORIES])
    is_published = BooleanField("Show on the website")


class EnquiryUpdateForm(FlaskForm):
    status = SelectField("Status", choices=[(s, s) for s in ENQUIRY_STATUSES])
    admin_notes = TextAreaField("Your notes (private)", validators=[Optional(), Length(max=4000)])


class SiteImagesForm(FlaskForm):
    logo = FileField("Logo", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG or WEBP.")])
    remove_logo = BooleanField("Remove logo (show the round 'M' instead)")
    hero = FileField("Main photo on the Home page", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG or WEBP.")])
    remove_hero = BooleanField("Remove main photo")


class PaymentRequestForm(FlaskForm):
    payer_name = StringField("Payer's name", validators=[DataRequired("Please enter the payer's name."), Length(max=120)])
    phone = StringField("Payer's phone / WhatsApp", validators=[
        DataRequired("Please enter a phone number."),
        Regexp(r"^\+?[0-9\s\-]{8,20}$", message="Please enter a valid phone number (digits only, you may start with +)."),
    ])
    email = StringField("Payer's email (optional)", validators=[Optional(), Email("Please enter a valid email address."), Length(max=160)])
    purpose = StringField("What is this payment for?", validators=[DataRequired("Please say what the payment is for."), Length(max=160)])
    amount = DecimalField("Amount (₹)", places=2, validators=[
        InputRequired("Please enter the amount."),
        NumberRange(min=1, max=100000, message="Enter an amount from ₹1 to ₹1,00,000."),
    ])
    admin_notes = TextAreaField("Your notes (private)", validators=[Optional(), Length(max=2000)])


class PaymentNotesForm(FlaskForm):
    admin_notes = TextAreaField("Your notes (private)", validators=[Optional(), Length(max=2000)])


class DeleteForm(FlaskForm):
    """Empty form used only for its CSRF token on delete buttons."""
