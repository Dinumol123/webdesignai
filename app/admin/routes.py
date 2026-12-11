from datetime import date, datetime, timedelta

from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request,
                   session, url_for)
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import and_, func, or_

from ..extensions import db
from ..forms import (AchievementForm, ChangePasswordForm, CourseForm, DeleteForm,
                     EnquiryUpdateForm, EventForm, FirstSetupForm, GalleryEditForm,
                     DataRequestCompleteForm, DataRequestRejectForm, GalleryUploadForm, LoginForm,
                     PaymentNotesForm, PaymentRequestForm, SiteImagesForm,
                     EndEnrolmentForm, EnrolmentForm, NewStudentForm, StudentForm,
                     ClassDoneForm, FeeCancelForm, FeePaymentForm)
from .. import payments
from ..models import (DATA_REQUEST_STATUSES, ENQUIRY_STATUSES, FEE_KINDS, FEE_METHODS, ONLINE_PACK_CLASSES,
                      ONLINE_PACK_KIND, PAYMENT_STATUSES, ClassHeld,
                      STUDENT_STATUSES, Achievement, Admin, Course, DataRequest, Enquiry, Enrolment, Event,
                      FeeCheckout, FeePayment, FeeRate, GalleryItem, LoginAttempt, PaymentRequest, Student, utcnow)
from .. import fees as fee_rules
from ..utils import (DAYS, IST_OFFSET, SETTING_FIELDS, ImageError, delete_image, get_settings,
                     save_image, save_setting, slugify, validate_setting)

bp = Blueprint("admin", __name__)


@bp.before_request
def require_login():
    if request.endpoint in ("admin.login", "admin.first_setup"):
        return None
    if not current_user.is_authenticated:
        return current_app.login_manager.unauthorized()
    return None


@bp.context_processor
def admin_context():
    if current_user.is_authenticated:
        return {"new_enquiries": Enquiry.query.filter_by(status="New").count(),
                "new_data_requests": DataRequest.query.filter_by(status="New").count(),
                "delete_form": DeleteForm()}
    return {}


# ------------------------------------------------------------------ login

def _client_ip():
    return request.remote_addr or "unknown"


def _is_locked(ip):
    since = utcnow() - timedelta(minutes=current_app.config["LOGIN_LOCK_MINUTES"])
    count = LoginAttempt.query.filter(LoginAttempt.ip == ip, LoginAttempt.attempted_at >= since).count()
    return count >= current_app.config["LOGIN_MAX_ATTEMPTS"]


def _safe_next(target):
    if target and target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    return url_for("admin.dashboard")


def _first_setup_allowed():
    """Browser-based first login creation: only while no admin exists,
    and only from this computer (never from the internet)."""
    return (current_app.config.get("BROWSER_FIRST_SETUP", False)
            and request.remote_addr in ("127.0.0.1", "::1")
            and Admin.query.count() == 0)


@bp.route("/first-time-setup", methods=["GET", "POST"])
def first_setup():
    if not _first_setup_allowed():
        abort(404)
    form = FirstSetupForm()
    if form.validate_on_submit():
        admin = Admin(username=form.username.data.strip())
        admin.set_password(form.password.data)
        db.session.add(admin)
        db.session.commit()
        session.clear()
        login_user(admin)
        session.permanent = True
        flash("Your login has been created. Welcome to your admin panel! "
              "Please remember your username and password.", "success")
        return redirect(url_for("admin.dashboard"))
    return render_template("admin/first_setup.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))
    if _first_setup_allowed():
        return redirect(url_for("admin.first_setup"))
    form = LoginForm()
    ip = _client_ip()
    if form.validate_on_submit():
        if _is_locked(ip):
            flash(f"Too many wrong attempts. Please wait {current_app.config['LOGIN_LOCK_MINUTES']} minutes and try again.", "error")
        else:
            admin = Admin.query.filter_by(username=form.username.data.strip()).first()
            if admin and admin.check_password(form.password.data):
                LoginAttempt.query.filter_by(ip=ip).delete()
                db.session.commit()
                session.clear()
                login_user(admin)
                session.permanent = True
                return redirect(_safe_next(request.args.get("next")))
            db.session.add(LoginAttempt(ip=ip))
            db.session.commit()
            flash("Wrong username or password.", "error")
    return render_template("admin/login.html", form=form)


@bp.route("/logout", methods=["POST"])
def logout():
    if not DeleteForm().validate_on_submit():
        abort(400)
    logout_user()
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("admin.login"))


@bp.route("/password", methods=["GET", "POST"])
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            form.current_password.errors.append("Your current password is not correct.")
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Your password has been changed.", "success")
            return redirect(url_for("admin.dashboard"))
    return render_template("admin/password.html", form=form)


# ------------------------------------------------------------------ dashboard

@bp.route("/")
def dashboard():
    today = date.today()
    stats = {
        "total": Enquiry.query.count(),
        "new": Enquiry.query.filter_by(status="New").count(),
        "this_month": Enquiry.query.filter(Enquiry.created_at >= datetime(today.year, today.month, 1) - IST_OFFSET).count(),
        "admitted": Enquiry.query.filter_by(status="Admitted").count(),
        "courses": Course.query.filter_by(is_published=True).count(),
        "upcoming": Event.query.filter(Event.is_published.is_(True), Event.event_date >= today).count(),
        "photos": GalleryItem.query.filter_by(is_published=True).count(),
        "pending": Achievement.query.filter(Achievement.pending_note != "").count(),
        "students": Student.query.filter_by(status="Active").count(),
        "fees_month": (db.session.query(func.coalesce(func.sum(FeePayment.amount_paise), 0))
                       .filter(FeePayment.cancelled.is_(False), FeePayment.method != "Razorpay (test)",
                        FeePayment.paid_on >= today.replace(day=1),
                               FeePayment.paid_on <= today).scalar()) / 100,
    }
    latest = Enquiry.query.order_by(Enquiry.created_at.desc()).limit(5).all()
    return render_template("admin/dashboard.html", stats=stats, latest=latest)


# ------------------------------------------------------------------ enquiries

@bp.route("/enquiries")
def enquiries():
    q = Enquiry.query
    status = request.args.get("status", "")
    course = request.args.get("course", "")
    search = request.args.get("q", "").strip()
    date_from = request.args.get("from", "")
    date_to = request.args.get("to", "")
    if status in ENQUIRY_STATUSES:
        q = q.filter(Enquiry.status == status)
    if course:
        q = q.filter(Enquiry.course_name == course)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(Enquiry.student_name.ilike(like), Enquiry.parent_name.ilike(like), Enquiry.phone.ilike(like)))
    try:
        # Dates are chosen in India time; the database stores UTC.
        if date_from:
            q = q.filter(Enquiry.created_at >= datetime.strptime(date_from, "%Y-%m-%d") - IST_OFFSET)
        if date_to:
            q = q.filter(Enquiry.created_at < datetime.strptime(date_to, "%Y-%m-%d") + timedelta(days=1) - IST_OFFSET)
    except ValueError:
        flash("Please choose valid dates.", "error")
    items = q.order_by(Enquiry.created_at.desc()).all()
    course_names = [r[0] for r in db.session.query(Enquiry.course_name).distinct().order_by(Enquiry.course_name)]
    counts = dict(db.session.query(Enquiry.status, func.count()).group_by(Enquiry.status).all())
    return render_template("admin/enquiries.html", items=items, statuses=ENQUIRY_STATUSES,
                           course_names=course_names, counts=counts,
                           f={"status": status, "course": course, "q": search, "from": date_from, "to": date_to})


@bp.route("/enquiries/<int:id>", methods=["GET", "POST"])
def enquiry_detail(id):
    e = db.get_or_404(Enquiry, id)
    form = EnquiryUpdateForm(obj=e)
    if form.validate_on_submit():
        e.status = form.status.data
        e.admin_notes = form.admin_notes.data or ""
        db.session.commit()
        flash("Enquiry saved.", "success")
        return redirect(url_for("admin.enquiry_detail", id=e.id))
    earlier = (Enquiry.query.filter(Enquiry.phone == e.phone, Enquiry.id != e.id)
               .order_by(Enquiry.created_at.desc()).all())
    student = Student.query.filter_by(enquiry_id=e.id).first()
    return render_template("admin/enquiry_detail.html", e=e, form=form, earlier=earlier, student=student)


@bp.route("/enquiries/<int:id>/delete", methods=["POST"])
def enquiry_delete(id):
    e = db.get_or_404(Enquiry, id)
    if DeleteForm().validate_on_submit():
        Student.query.filter_by(enquiry_id=e.id).update({"enquiry_id": None})  # the student record stays
        db.session.delete(e)
        db.session.commit()
        flash("Enquiry deleted.", "success")
    return redirect(url_for("admin.enquiries"))


# ------------------------------------------------------------------ helpers

def _handle_photo(form, obj, attr, subfolder):
    """Apply 'remove photo' / new upload. Returns False if the upload failed
    (in that case nothing is changed or deleted)."""
    new_path = None
    upload = form.photo.data
    if upload and getattr(upload, "filename", ""):
        try:
            new_path = save_image(upload, subfolder)
        except ImageError as err:
            form.photo.errors.append(str(err))
            return False
    if new_path or (getattr(form, "remove_photo", None) is not None and form.remove_photo.data):
        delete_image(getattr(obj, attr))
        setattr(obj, attr, new_path)
    return True


def _unique_slug(title, current_id=None):
    base = slugify(title)
    slug, n = base, 2
    while True:
        existing = Course.query.filter_by(slug=slug).first()
        if not existing or existing.id == current_id:
            return slug
        slug = f"{base}-{n}"
        n += 1


# ------------------------------------------------------------------ courses

@bp.route("/courses")
def courses():
    items = Course.query.order_by(Course.sort_order, Course.id).all()
    return render_template("admin/courses.html", items=items)


@bp.route("/courses/new", methods=["GET", "POST"])
@bp.route("/courses/<int:id>", methods=["GET", "POST"])
def course_edit(id=None):
    course = db.get_or_404(Course, id) if id else Course(is_published=True, sort_order=Course.query.count() + 1)
    form = CourseForm(obj=course)
    if form.validate_on_submit():
        for name in ("title", "icon", "tags", "description", "levels", "exams", "class_info",
                     "institute_timing", "online_info", "price_from", "is_published"):
            setattr(course, name, getattr(form, name).data)
        course.sort_order = form.sort_order.data or 1
        for name in ("tags", "description", "levels", "exams", "class_info", "institute_timing", "online_info"):
            setattr(course, name, (getattr(course, name) or "").strip())
        if _handle_photo(form, course, "image_filename", "courses"):
            if not course.slug:
                course.slug = _unique_slug(course.title)
            db.session.add(course)
            db.session.commit()
            flash(f"'{course.title}' saved.", "success")
            return redirect(url_for("admin.courses"))
        db.session.rollback()
    return render_template("admin/course_form.html", form=form, item=course, is_new=id is None)


@bp.route("/courses/<int:id>/delete", methods=["POST"])
def course_delete(id):
    course = db.get_or_404(Course, id)
    if DeleteForm().validate_on_submit():
        delete_image(course.image_filename)
        Enquiry.query.filter_by(course_id=course.id).update({"course_id": None})
        Enrolment.query.filter_by(course_id=course.id).update({"course_id": None})  # course name text is kept
        FeeRate.query.filter(FeeRate.key.like(f"course-{course.id}-%")).delete(synchronize_session=False)
        db.session.delete(course)
        db.session.commit()
        flash("Course deleted. Old enquiries and student enrolments for it are kept.", "success")
    return redirect(url_for("admin.courses"))


# ------------------------------------------------------------------ achievements

@bp.route("/achievements")
def achievements():
    items = Achievement.query.order_by(Achievement.sort_order, Achievement.id).all()
    return render_template("admin/achievements.html", items=items)


@bp.route("/achievements/new", methods=["GET", "POST"])
@bp.route("/achievements/<int:id>", methods=["GET", "POST"])
def achievement_edit(id=None):
    item = db.get_or_404(Achievement, id) if id else Achievement(is_published=True, show_on_home=False,
                                                                  sort_order=Achievement.query.count() + 1)
    form = AchievementForm(obj=item)
    if form.validate_on_submit():
        for name in ("title", "description", "icon", "pending_note", "show_on_home", "is_published"):
            setattr(item, name, getattr(form, name).data)
        item.description = (item.description or "").strip()
        item.pending_note = (item.pending_note or "").strip()
        item.sort_order = form.sort_order.data or 1
        if _handle_photo(form, item, "image_filename", "achievements"):
            db.session.add(item)
            db.session.commit()
            flash(f"'{item.title}' saved.", "success")
            return redirect(url_for("admin.achievements"))
        db.session.rollback()
    return render_template("admin/achievement_form.html", form=form, item=item, is_new=id is None)


@bp.route("/achievements/<int:id>/delete", methods=["POST"])
def achievement_delete(id):
    item = db.get_or_404(Achievement, id)
    if DeleteForm().validate_on_submit():
        delete_image(item.image_filename)
        db.session.delete(item)
        db.session.commit()
        flash("Achievement deleted.", "success")
    return redirect(url_for("admin.achievements"))


# ------------------------------------------------------------------ events

@bp.route("/events")
def events():
    items = Event.query.order_by(Event.event_date.desc()).all()
    return render_template("admin/events.html", items=items, today=date.today())


@bp.route("/events/new", methods=["GET", "POST"])
@bp.route("/events/<int:id>", methods=["GET", "POST"])
def event_edit(id=None):
    item = db.get_or_404(Event, id) if id else Event(is_published=True)
    form = EventForm(obj=item)
    if form.validate_on_submit():
        for name in ("title", "event_date", "venue", "description", "is_published"):
            setattr(item, name, getattr(form, name).data)
        item.description = (item.description or "").strip()
        if _handle_photo(form, item, "cover_image", "events"):
            db.session.add(item)
            db.session.commit()
            flash(f"'{item.title}' saved.", "success")
            return redirect(url_for("admin.events"))
        db.session.rollback()
    return render_template("admin/event_form.html", form=form, item=item, is_new=id is None)


@bp.route("/events/<int:id>/delete", methods=["POST"])
def event_delete(id):
    item = db.get_or_404(Event, id)
    if DeleteForm().validate_on_submit():
        delete_image(item.cover_image)
        db.session.delete(item)
        db.session.commit()
        flash("Event deleted.", "success")
    return redirect(url_for("admin.events"))


# ------------------------------------------------------------------ gallery

@bp.route("/photos", methods=["GET", "POST"])
def gallery():
    form = GalleryUploadForm()
    if form.validate_on_submit():
        try:
            path = save_image(form.photo.data, "gallery")
        except ImageError as err:
            form.photo.errors.append(str(err))
        else:
            db.session.add(GalleryItem(image_filename=path, caption=(form.caption.data or "").strip(),
                                       category=form.category.data, is_published=form.is_published.data))
            db.session.commit()
            flash("Photo added.", "success")
            return redirect(url_for("admin.gallery"))
    items = GalleryItem.query.order_by(GalleryItem.created_at.desc()).all()
    edit_forms = {p.id: GalleryEditForm(formdata=None, obj=p, prefix=f"p{p.id}") for p in items}
    return render_template("admin/gallery.html", form=form, items=items, edit_forms=edit_forms)


@bp.route("/photos/<int:id>", methods=["POST"])
def gallery_edit(id):
    item = db.get_or_404(GalleryItem, id)
    form = GalleryEditForm(prefix=f"p{id}")
    if form.validate_on_submit():
        item.caption = (form.caption.data or "").strip()
        item.category = form.category.data
        item.is_published = form.is_published.data
        db.session.commit()
        flash("Photo details saved.", "success")
    return redirect(url_for("admin.gallery") + f"#photo-{id}")


@bp.route("/photos/<int:id>/delete", methods=["POST"])
def gallery_delete(id):
    item = db.get_or_404(GalleryItem, id)
    if DeleteForm().validate_on_submit():
        delete_image(item.image_filename)
        db.session.delete(item)
        db.session.commit()
        flash("Photo deleted.", "success")
    return redirect(url_for("admin.gallery"))


# ------------------------------------------------------------------ settings

@bp.route("/settings", methods=["GET", "POST"])
def settings():
    images_form = SiteImagesForm(prefix="img")
    kinds = {k: kind for _, fields in SETTING_FIELDS for k, _, kind in fields}
    errors, submitted = {}, {}
    if request.method == "POST" and request.form.get("section") == "text":
        if not DeleteForm().validate_on_submit():  # CSRF check
            abort(400)
        for key, kind in kinds.items():
            if kind == "days":
                if key + "__shown" not in request.form:
                    continue  # the day boxes were not part of this form
                value = ",".join(request.form.getlist(key))
            elif key in request.form:
                value = request.form[key].strip()[:2000]
            else:
                continue
            submitted[key] = value
            message = validate_setting(key, value)
            if message:
                errors[key] = message
        if not errors:
            for key, value in submitted.items():
                save_setting(key, value)
            db.session.commit()
            flash("Website settings saved.", "success")
            return redirect(url_for("admin.settings"))
        flash("Nothing was saved yet. Please fix the boxes marked in red.", "error")
    if request.method == "POST" and request.form.get("section") == "images":
        if images_form.validate_on_submit():
            current = get_settings()
            ok = True
            for field, remove, key in ((images_form.logo, images_form.remove_logo, "logo_image"),
                                       (images_form.hero, images_form.remove_hero, "hero_image")):
                if remove.data:
                    delete_image(current.get(key))
                    save_setting(key, "")
                if field.data and getattr(field.data, "filename", ""):
                    try:
                        path = save_image(field.data, "site")
                    except ImageError as err:
                        field.errors.append(str(err))
                        ok = False
                        continue
                    delete_image(current.get(key))
                    save_setting(key, path)
            db.session.commit()
            if ok:
                flash("Photos updated.", "success")
                return redirect(url_for("admin.settings"))
    values = get_settings()
    values.update(submitted)  # keep what was typed if something needs fixing
    return render_template("admin/settings.html", groups=SETTING_FIELDS, values=values,
                           images_form=images_form, errors=errors, days=DAYS)


# ------------------------------------------------------------------ payments (Razorpay TEST mode)

@bp.route("/payments")
def payment_list():
    status = request.args.get("status", "")
    q = PaymentRequest.query
    if status in PAYMENT_STATUSES:
        q = q.filter_by(status=status)
    items = q.order_by(PaymentRequest.created_at.desc()).all()
    paid_total = db.session.query(func.coalesce(func.sum(PaymentRequest.amount_paise), 0)).filter_by(status="Paid").scalar()
    return render_template("admin/payments.html", items=items, status=status, statuses=PAYMENT_STATUSES,
                           paid_total=paid_total / 100, problem=payments.setup_problem())


@bp.route("/payments/new", methods=["GET", "POST"])
def payment_new():
    form = PaymentRequestForm()
    if form.validate_on_submit():
        import secrets
        pr = PaymentRequest(
            token=secrets.token_urlsafe(18),
            payer_name=form.payer_name.data.strip(), phone=form.phone.data.strip(),
            email=(form.email.data or "").strip(), purpose=form.purpose.data.strip(),
            amount_paise=int(round(form.amount.data * 100)), admin_notes=form.admin_notes.data or "",
            test_mode=True,
        )
        db.session.add(pr)
        db.session.commit()
        flash("Payment request created. Send the link to the payer.", "success")
        return redirect(url_for("admin.payment_detail", id=pr.id))
    return render_template("admin/payment_form.html", form=form, problem=payments.setup_problem())


@bp.route("/payments/<int:id>", methods=["GET", "POST"])
def payment_detail(id):
    pr = db.get_or_404(PaymentRequest, id)
    form = PaymentNotesForm(obj=pr)
    if form.validate_on_submit():
        pr.admin_notes = form.admin_notes.data or ""
        db.session.commit()
        flash("Notes saved.", "success")
        return redirect(url_for("admin.payment_detail", id=pr.id))
    link = url_for("public.pay", token=pr.token, _external=True)
    return render_template("admin/payment_detail.html", pr=pr, form=form, link=link,
                           problem=payments.setup_problem(),
                           checkout=FeeCheckout.query.filter_by(payment_request_id=pr.id).first())


@bp.route("/payments/<int:id>/cancel", methods=["POST"])
def payment_cancel(id):
    pr = db.get_or_404(PaymentRequest, id)
    if DeleteForm().validate_on_submit() and pr.status in ("Pending", "Failed"):
        pr.status = "Cancelled"
        db.session.commit()
        flash("Payment link cancelled. The payer can no longer pay with it.", "success")
    return redirect(url_for("admin.payment_detail", id=pr.id))


@bp.route("/payments/<int:id>/check", methods=["POST"])
def payment_check(id):
    """Ask Razorpay directly - useful if the payer closed the page before it finished."""
    pr = db.get_or_404(PaymentRequest, id)
    if not DeleteForm().validate_on_submit():
        abort(400)
    if not pr.razorpay_order_id:
        flash("The payer has not started paying yet, so there is nothing to check.", "warning")
        return redirect(url_for("admin.payment_detail", id=pr.id))
    try:
        items = payments.order_payments(pr.razorpay_order_id)
    except payments.PaymentError as err:
        flash(str(err), "error")
        return redirect(url_for("admin.payment_detail", id=pr.id))
    captured = [p for p in items if p.get("status") == "captured" and p.get("amount") == pr.amount_paise]
    authorized = [p for p in items if p.get("status") == "authorized"]
    if captured:
        p = captured[0]
        if pr.status != "Paid":
            pr.status = "Paid"
            pr.razorpay_payment_id = p.get("id", "")[:64]
            pr.paid_at = utcnow()
            pr.last_error = ""
        pr.payment_method = (p.get("method") or "")[:30]
        db.session.commit()
        from .. import online_fees
        fp = online_fees.record_fee(pr)
        flash("Razorpay confirms this payment was received."
              + (f" Fee receipt {fp.receipt_no} is in Fees." if fp else ""), "success")
    elif authorized:
        flash("Razorpay shows the payment as authorised but not yet captured. Capture it in the Razorpay test dashboard.", "warning")
    elif items:
        last = items[0]
        if pr.status == "Pending":
            pr.status = "Failed"
            pr.last_error = (last.get("error_description") or "The payment did not go through.")[:300]
            db.session.commit()
        flash(f"Razorpay has {len(items)} attempt(s) for this link, none successful.", "warning")
    else:
        flash("Razorpay has no payment for this link yet.", "warning")
    return redirect(url_for("admin.payment_detail", id=pr.id))


@bp.route("/payments/<int:id>/delete", methods=["POST"])
def payment_delete(id):
    pr = db.get_or_404(PaymentRequest, id)
    if pr.status == "Paid":
        flash("Paid payments are kept for your records and cannot be deleted.", "error")
        return redirect(url_for("admin.payment_detail", id=pr.id))
    if DeleteForm().validate_on_submit():
        FeeCheckout.query.filter_by(payment_request_id=pr.id).delete()
        db.session.delete(pr)
        db.session.commit()
        flash("Payment request deleted.", "success")
    return redirect(url_for("admin.payment_list"))


# ------------------------------------------------------------------ data deletion requests (DPDP Act)

def _matches(phone):
    """Everything stored under this phone number (compared in WhatsApp format,
    so '98470 12345', '+91 98470 12345' and '09847012345' all match)."""
    from ..utils import wa_phone
    key = wa_phone(phone)
    enquiries = [e for e in Enquiry.query.order_by(Enquiry.created_at.desc()).all() if wa_phone(e.phone) == key]
    pays = [p for p in PaymentRequest.query.order_by(PaymentRequest.created_at.desc()).all() if wa_phone(p.phone) == key]
    return enquiries, pays


def _matching_students(phone):
    from ..utils import wa_phone
    key = wa_phone(phone)
    return [s for s in Student.query.order_by(Student.name).all() if wa_phone(s.phone) == key]


@bp.route("/data-requests")
def data_requests():
    items = DataRequest.query.order_by(DataRequest.created_at.desc()).all()
    return render_template("admin/data_requests.html", items=items, statuses=DATA_REQUEST_STATUSES)


@bp.route("/data-requests/<int:id>", methods=["GET"])
def data_request_detail(id):
    dr = db.get_or_404(DataRequest, id)
    enquiries, pays = _matches(dr.phone)
    return render_template("admin/data_request_detail.html", dr=dr, enquiries=enquiries, pays=pays,
                           students=_matching_students(dr.phone),
                           fee_count=sum(FeePayment.query.filter_by(student_id=st.id).count() for st in _matching_students(dr.phone)),
                           complete_form=DataRequestCompleteForm(prefix="c"),
                           reject_form=DataRequestRejectForm(prefix="r"))


@bp.route("/data-requests/<int:id>/complete", methods=["POST"])
def data_request_complete(id):
    dr = db.get_or_404(DataRequest, id)
    form = DataRequestCompleteForm(prefix="c")
    if dr.status != "New":
        flash("This request has already been handled.", "warning")
        return redirect(url_for("admin.data_request_detail", id=dr.id))
    if not form.validate_on_submit():
        flash("Please tick the box to confirm you have checked the request is genuine.", "error")
        return redirect(url_for("admin.data_request_detail", id=dr.id))
    enquiries, pays = _matches(dr.phone)
    kept = [p for p in pays if p.status == "Paid"]          # payment records kept for tax/accounting law
    removed_pays = [p for p in pays if p.status != "Paid"]
    for e in enquiries:
        Student.query.filter_by(enquiry_id=e.id).update({"enquiry_id": None})
    for p in removed_pays:
        FeeCheckout.query.filter_by(payment_request_id=p.id).delete()
    for obj in enquiries + removed_pays:
        db.session.delete(obj)
    dr.status = "Completed"
    dr.completed_at = utcnow()
    dr.outcome = (f"Deleted {len(enquiries)} enquir{'y' if len(enquiries) == 1 else 'ies'} and "
                  f"{len(removed_pays)} unpaid payment link{'' if len(removed_pays) == 1 else 's'}."
                  + (f" Kept {len(kept)} paid payment record{'' if len(kept) == 1 else 's'} (required for accounts)." if kept else ""))
    dr.message = ""   # the request's free text is no longer needed
    db.session.commit()
    flash("Done. " + dr.outcome + " Please let the person know.", "success")
    return redirect(url_for("admin.data_request_detail", id=dr.id))


@bp.route("/data-requests/<int:id>/reject", methods=["POST"])
def data_request_reject(id):
    dr = db.get_or_404(DataRequest, id)
    form = DataRequestRejectForm(prefix="r")
    if dr.status == "New" and form.validate_on_submit():
        dr.status = "Rejected"
        dr.completed_at = utcnow()
        dr.outcome = form.reason.data.strip()
        db.session.commit()
        flash("Request marked as rejected. Nothing was deleted.", "success")
    elif dr.status == "New":
        flash("Please give a short reason.", "error")
    return redirect(url_for("admin.data_request_detail", id=dr.id))


# ------------------------------------------------------------------ Phase 9A: student register
# Admin only. No fee amounts or fee calculations (owner's rule 6: fee rules not yet confirmed).

def _course_choices():
    return [("", "Please choose")] + [(str(c.id), c.title) for c in Course.query.order_by(Course.sort_order, Course.title).all()]


def _new_enrolment(form, student):
    course = db.session.get(Course, int(form.course.data))
    return Enrolment(student=student, course_id=course.id, course_name=course.title, mode=form.mode.data,
                     class_type=form.class_type.data, level=form.level.data,
                     start_date=form.start_date.data if hasattr(form, "start_date") else student.joined_on)


def _fill_student(form, s):
    s.name = form.name.data.strip()
    s.date_of_birth = form.date_of_birth.data
    s.parent_name = (form.parent_name.data or "").strip()
    s.phone = form.phone.data.strip()
    s.email = (form.email.data or "").strip()
    s.location = (form.location.data or "").strip()
    s.joined_on = form.joined_on.data
    s.status = form.status.data
    s.left_on = form.left_on.data if form.status.data == "Left" else None
    s.photo_permission = bool(form.photo_permission.data)
    s.notes = form.notes.data or ""


@bp.route("/students")
def students():
    q = Student.query
    status = request.args.get("status", "Active")
    course = request.args.get("course", "")
    search = request.args.get("q", "").strip()
    if status in STUDENT_STATUSES:
        q = q.filter(Student.status == status)
    if course:
        q = q.filter(Student.enrolments.any(and_(Enrolment.course_name == course, Enrolment.end_date.is_(None))))
    if search:
        like = f"%{search}%"
        q = q.filter(or_(Student.name.ilike(like), Student.parent_name.ilike(like), Student.phone.ilike(like)))
    items = q.order_by(Student.name).all()
    course_names = [r[0] for r in db.session.query(Enrolment.course_name).distinct().order_by(Enrolment.course_name)]
    counts = dict(db.session.query(Student.status, func.count()).group_by(Student.status).all())
    return render_template("admin/students.html", items=items, statuses=STUDENT_STATUSES, counts=counts,
                           course_names=course_names, f={"status": status, "course": course, "q": search},
                           today=date.today())


@bp.route("/students/new", methods=["GET", "POST"])
def student_new():
    form = NewStudentForm()
    form.course.choices = _course_choices()
    enquiry = None
    from_id = request.args.get("enquiry", type=int)
    if from_id:
        enquiry = db.session.get(Enquiry, from_id)
        existing = Student.query.filter_by(enquiry_id=from_id).first() if enquiry else None
        if existing:
            flash("This enquiry has already been added as a student.", "warning")
            return redirect(url_for("admin.student_detail", id=existing.id))
    if request.method == "GET":
        form.joined_on.data = date.today()
        if enquiry:
            form.name.data = enquiry.student_name
            form.parent_name.data = enquiry.parent_name
            form.phone.data = enquiry.phone
            form.email.data = enquiry.email
            form.location.data = enquiry.location
            if enquiry.mode == "At the institute":   # for online, the owner chooses India / outside India
                form.mode.data = enquiry.mode
            if enquiry.course_id:
                form.course.data = str(enquiry.course_id)
    if form.validate_on_submit():
        s = Student()
        _fill_student(form, s)
        if enquiry:
            s.enquiry_id = enquiry.id
            enquiry.status = "Admitted"
        db.session.add(s)
        db.session.add(_new_enrolment(form, s))
        db.session.commit()
        flash("Student added." + (" The enquiry is now marked Admitted." if enquiry else ""), "success")
        return redirect(url_for("admin.student_detail", id=s.id))
    return render_template("admin/student_form.html", form=form, is_new=True, enquiry=enquiry, item=None)


@bp.route("/students/<int:id>/edit", methods=["GET", "POST"])
def student_edit(id):
    s = db.get_or_404(Student, id)
    form = StudentForm(obj=s)
    if form.validate_on_submit():
        was_left = s.status == "Left"
        _fill_student(form, s)
        if s.status == "Left" and not was_left:
            for e in s.active_enrolments:      # a student who left has no running courses
                e.end_date = max(s.left_on, e.start_date)
        db.session.commit()
        flash("Student saved.", "success")
        return redirect(url_for("admin.student_detail", id=s.id))
    return render_template("admin/student_form.html", form=form, is_new=False, enquiry=None, item=s)


@bp.route("/students/<int:id>", methods=["GET"])
def student_detail(id):
    s = db.get_or_404(Student, id)
    form = EnrolmentForm(prefix="en")
    form.course.choices = _course_choices()
    form.start_date.data = date.today()
    fees = FeePayment.query.filter_by(student_id=s.id).order_by(FeePayment.paid_on.desc(), FeePayment.id.desc()).all()
    return render_template("admin/student_detail.html", s=s, form=form, end_form=EndEnrolmentForm(prefix="end"),
                           today=date.today(), fees=fees, cd_form=ClassDoneForm(prefix="cd"), pack=ONLINE_PACK_CLASSES)


@bp.route("/students/<int:id>/courses", methods=["POST"])
def student_add_course(id):
    s = db.get_or_404(Student, id)
    form = EnrolmentForm(prefix="en")
    form.course.choices = _course_choices()
    if s.status == "Left":
        flash("This student is marked as Left. Change their status to Active first.", "error")
    elif form.validate_on_submit():
        if form.start_date.data < s.joined_on:
            flash("The course start date cannot be before the student's joining date.", "error")
        else:
            db.session.add(_new_enrolment(form, s))
            db.session.commit()
            flash("Course added.", "success")
    else:
        flash("Please choose a course and a start date.", "error")
    return redirect(url_for("admin.student_detail", id=s.id))


@bp.route("/students/<int:id>/courses/<int:eid>/end", methods=["POST"])
def student_end_course(id, eid):
    s = db.get_or_404(Student, id)
    en = db.get_or_404(Enrolment, eid)
    if en.student_id != s.id:
        abort(404)
    form = EndEnrolmentForm(prefix="end")
    if form.validate_on_submit() and en.is_active:
        if form.end_date.data < en.start_date:
            flash("The last class date cannot be before the course start date.", "error")
        else:
            en.end_date = form.end_date.data
            db.session.commit()
            flash(f"{en.course_name} marked as finished.", "success")
    else:
        flash("Please choose the date of the last class.", "error")
    return redirect(url_for("admin.student_detail", id=s.id))


@bp.route("/students/<int:id>/courses/<int:eid>/delete", methods=["POST"])
def student_delete_course(id, eid):
    s = db.get_or_404(Student, id)
    en = db.get_or_404(Enrolment, eid)
    if en.student_id != s.id:
        abort(404)
    if DeleteForm().validate_on_submit():
        FeePayment.query.filter_by(enrolment_id=en.id).update({"enrolment_id": None})   # fee records are kept
        FeeCheckout.query.filter_by(enrolment_id=en.id).update({"enrolment_id": None})
        db.session.delete(en)
        db.session.commit()
        flash("Course removed from this student (use this only for mistakes).", "success")
    return redirect(url_for("admin.student_detail", id=s.id))


@bp.route("/students/<int:id>/delete", methods=["POST"])
def student_delete(id):
    s = db.get_or_404(Student, id)
    if DeleteForm().validate_on_submit():
        # Fee records are accounting records: keep them (with the name typed on them), unlink the student.
        en_ids = [e.id for e in s.enrolments]
        if en_ids:
            FeePayment.query.filter(FeePayment.enrolment_id.in_(en_ids)).update({"enrolment_id": None}, synchronize_session=False)
        FeePayment.query.filter_by(student_id=s.id).update({"student_id": None})
        FeeCheckout.query.filter_by(student_id=s.id).update({"student_id": None})
        if en_ids:
            FeeCheckout.query.filter(FeeCheckout.enrolment_id.in_(en_ids)).update({"enrolment_id": None}, synchronize_session=False)
        db.session.delete(s)
        db.session.commit()
        flash("Student deleted. Their fee receipts are kept for your accounts.", "success")
    return redirect(url_for("admin.students"))


# ------------------------------------------------------------------ Phase 9B part 1: fee record book
# The owner types every amount. Nothing is calculated (owner's rule 6). Receipts are never deleted, only cancelled.

def _month_arg(value):
    """'2026-12' -> date(2026, 12, 1); anything else -> this month."""
    try:
        return datetime.strptime(value or "", "%Y-%m").date().replace(day=1)
    except ValueError:
        return date.today().replace(day=1)


def _month_end(m0):
    return (m0.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def _enrolment_choices(student):
    running = [e for e in reversed(student.enrolments) if e.is_active]
    ended = [e for e in reversed(student.enrolments) if not e.is_active]
    label = lambda e: f"{e.course_name} ({e.class_type}, {e.level}{', ' + e.mode if e.mode != 'At the institute' else ''})" + ("" if e.is_active else " – finished")
    return [("", "– Not for one course –")] + [(str(e.id), label(e)) for e in running + ended]


@bp.route("/fees")
def fees():
    m0 = _month_arg(request.args.get("month"))
    m1 = _month_end(m0)
    method = request.args.get("method", "")
    q = FeePayment.query.filter(FeePayment.paid_on >= m0, FeePayment.paid_on <= m1)
    if method in FEE_METHODS:
        q = q.filter(FeePayment.method == method)
    items = q.order_by(FeePayment.paid_on.desc(), FeePayment.id.desc()).all()
    valid = [p for p in items if not p.cancelled]
    totals = {m: sum(p.amount_rupees for p in valid if p.method == m) for m in FEE_METHODS}
    return render_template("admin/fees.html", items=items, totals=totals, total=sum(totals.values()),
                           methods=FEE_METHODS, f={"month": m0.strftime("%Y-%m"), "method": method}, m0=m0,
                           prev=(m0 - timedelta(days=1)).strftime("%Y-%m"), next=(m1 + timedelta(days=1)).strftime("%Y-%m"))


@bp.route("/fees/not-paid")
def fees_pending():
    """Running courses in the month with no monthly fee recorded. Shows WHO, never HOW MUCH (no fee calculation)."""
    m0 = _month_arg(request.args.get("month"))
    m1 = _month_end(m0)
    running = (Enrolment.query.join(Student)
               .filter(Enrolment.start_date <= m1, or_(Enrolment.end_date.is_(None), Enrolment.end_date >= m0))
               .order_by(Student.name, Enrolment.course_name).all())
    paid_ids = {r[0] for r in db.session.query(FeePayment.enrolment_id).filter(
        FeePayment.kind == "Monthly fee", FeePayment.month == m0, FeePayment.cancelled.is_(False),
        FeePayment.enrolment_id.isnot(None))}
    in_person = [e for e in running if not e.is_online]
    items = [(e, fee_rules.suggest(e, "Monthly fee", m0)) for e in in_person if e.id not in paid_ids]
    online_due = [(e, e.online_balance(), fee_rules.suggest(e, ONLINE_PACK_KIND)) for e in _online_running()]
    online_due = [x for x in online_due if x[1][2] <= 0]
    return render_template("admin/fees_pending.html", items=items, running=len(in_person), m0=m0, online_due=online_due,
                           f={"month": m0.strftime("%Y-%m")},
                           prev=(m0 - timedelta(days=1)).strftime("%Y-%m"), next=(m1 + timedelta(days=1)).strftime("%Y-%m"))


@bp.route("/students/<int:id>/fees/new", methods=["GET", "POST"])
def fee_new(id):
    s = db.get_or_404(Student, id)
    form = FeePaymentForm()
    form.enrolment.choices = _enrolment_choices(s)
    online_ids = [str(e.id) for e in s.enrolments if e.is_online]
    if request.method == "GET":
        form.paid_on.data = date.today()
        form.month.data = _month_arg(request.args.get("month"))
        en_arg = request.args.get("enrolment", "")
        running = [e for e in s.enrolments if e.is_active]
        if not en_arg and len(running) == 1:          # only one course: choose it straight away
            en_arg = str(running[0].id)
        if en_arg and en_arg in {v for v, _ in form.enrolment.choices}:
            form.enrolment.data = en_arg
            chosen = db.session.get(Enrolment, int(en_arg))
            if chosen and chosen.is_online:
                form.kind.data = ONLINE_PACK_KIND
    if form.validate_on_submit():
        en = db.session.get(Enrolment, int(form.enrolment.data)) if form.enrolment.data else None
        if form.kind.data == ONLINE_PACK_KIND and en and not en.is_online:
            form.enrolment.errors = list(form.enrolment.errors) + [
                "This course is at the institute. 4-class payments are only for online courses."]
            return render_template("admin/fee_form.html", s=s, form=form, ask_again=False, online_ids=online_ids)
        if form.kind.data == "Monthly fee" and en and en.is_online:
            form.kind.errors = list(form.kind.errors) + [
                f"{en.course_name} is an online course: online classes are paid 4 at a time. Choose “{ONLINE_PACK_KIND}”."]
            return render_template("admin/fee_form.html", s=s, form=form, ask_again=False, online_ids=online_ids)
        month = form.month.data.replace(day=1) if (form.kind.data == "Monthly fee" and form.month.data) else None
        if month and en and FeePayment.query.filter_by(enrolment_id=en.id, kind="Monthly fee", month=month,
                                                         cancelled=False).first() and not request.form.get("confirm_again"):
            flash(f"A {en.course_name} fee for {month.strftime('%B %Y')} is already recorded. "
                  "If this is really a second payment, tick the box below and click Save again.", "warning")
            return render_template("admin/fee_form.html", s=s, form=form, ask_again=True, online_ids=online_ids)
        p = FeePayment(receipt_no=FeePayment.next_receipt_no(form.paid_on.data.year), student_id=s.id,
                       student_name=s.name, enrolment_id=en.id if en else None,
                       course_name=en.course_name if en else "", kind=form.kind.data, month=month,
                       amount_paise=int(round(form.amount.data * 100)), method=form.method.data,
                       paid_on=form.paid_on.data, reference=(form.reference.data or "").strip(),
                       notes=form.notes.data or "")
        db.session.add(p)
        db.session.commit()
        flash(f"Payment saved. Receipt {p.receipt_no}.", "success")
        return redirect(url_for("admin.fee_receipt", id=p.id))
    return render_template("admin/fee_form.html", s=s, form=form, ask_again=False, online_ids=online_ids)


@bp.route("/fees/<int:id>")
def fee_receipt(id):
    p = db.get_or_404(FeePayment, id)
    pack_range = None
    if p.kind == ONLINE_PACK_KIND and p.enrolment_id and not p.cancelled:
        before = FeePayment.query.filter(FeePayment.enrolment_id == p.enrolment_id, FeePayment.kind == ONLINE_PACK_KIND,
                                         FeePayment.cancelled.is_(False), FeePayment.id < p.id).count()
        pack_range = (before * ONLINE_PACK_CLASSES + 1, (before + 1) * ONLINE_PACK_CLASSES)
    return render_template("admin/fee_receipt.html", p=p, cancel_form=FeeCancelForm(), pack_range=pack_range)


@bp.route("/fees/<int:id>/cancel", methods=["POST"])
def fee_cancel(id):
    p = db.get_or_404(FeePayment, id)
    form = FeeCancelForm()
    if p.cancelled:
        flash("This receipt is already cancelled.", "warning")
    elif form.validate_on_submit():
        p.cancelled = True
        p.cancel_reason = form.reason.data.strip()
        db.session.commit()
        flash(f"Receipt {p.receipt_no} cancelled. It stays in your records, marked CANCELLED.", "success")
    else:
        flash("Please give a short reason for cancelling.", "error")
    return redirect(url_for("admin.fee_receipt", id=p.id))


# ------------------------------------------------------------------ Phase 9B part 2: suggested amounts + fee rates

@bp.route("/students/<int:id>/fees/suggest")
def fee_suggest(id):
    """JSON suggestion for the Record payment form. The owner still decides the amount."""
    s = db.get_or_404(Student, id)
    en = None
    en_id = request.args.get("enrolment", type=int)
    if en_id:
        en = db.session.get(Enrolment, en_id)
        if en is None or en.student_id != s.id:
            abort(404)
    month = _month_arg(request.args.get("month")) if request.args.get("month") else None
    amount, text = fee_rules.suggest(en, request.args.get("kind", ""), month)
    return {"amount": amount, "text": text, "label": fee_rules.rupees_text(amount) if amount is not None else ""}


GENERAL_RATES = [("admission", "Admission fee (per course, at the institute)"),
                 ("online_india_per_class", "Online class, student inside India (per class)"),
                 ("online_overseas_per_class", "Online class, student outside India (per class)")]


@bp.route("/fees/rates", methods=["GET", "POST"])
def fee_rates():
    courses = Course.query.order_by(Course.sort_order, Course.title).all()
    keys = [k for k, _ in GENERAL_RATES] + [fee_rules.course_key(c.id, t) for c in courses for t in ("Group", "Individual")]
    form = DeleteForm()   # CSRF only
    values = {k: (r.rupees if (r := db.session.get(FeeRate, k)) else None) for k in keys}
    errors = {}
    if request.method == "POST" and form.validate_on_submit():
        new = {}
        for k in keys:
            raw = request.form.get(k, "").strip().replace(",", "")
            if raw == "":
                new[k] = None
            elif raw.isdigit() and 1 <= int(raw) <= 100000:
                new[k] = int(raw)
            else:
                errors[k] = "Enter whole rupees from 1 to 1,00,000, or leave empty."
                new[k] = raw
        if errors:
            flash("Nothing was saved. Please correct the boxes marked in red.", "error")
            values = new
        else:
            for k, v in new.items():
                row = db.session.get(FeeRate, k)
                if v is None and row:
                    db.session.delete(row)
                elif v is not None and row:
                    row.rupees = v
                elif v is not None:
                    db.session.add(FeeRate(key=k, rupees=v))
            db.session.commit()
            flash("Fee rates saved. New suggestions use them straight away; old receipts do not change.", "success")
            return redirect(url_for("admin.fee_rates"))
    return render_template("admin/fee_rates.html", courses=courses, general=GENERAL_RATES, values=values,
                           errors=errors, form=form, key=fee_rules.course_key)


# ------------------------------------------------------------------ online classes: "Class done" (owner chose option b)
# Online students pay for 4 classes in advance; after 4 classes they appear in "Not paid yet".

def _online_running():
    return (Enrolment.query.join(Student)
            .filter(Enrolment.end_date.is_(None), Student.status == "Active", Enrolment.mode.like("Online%"))
            .order_by(Student.name, Enrolment.course_name).all())


def _back_to(default):
    target = request.form.get("next", "")
    return redirect(target if target.startswith("/admin/") and not target.startswith("//") else default)


@bp.route("/online-classes")
def online_classes():
    items = [(e, e.online_balance()) for e in _online_running()]
    return render_template("admin/online_classes.html", items=items, today=date.today(),
                           form=ClassDoneForm(prefix="cd"), pack=ONLINE_PACK_CLASSES)


@bp.route("/students/<int:id>/courses/<int:eid>/class-done", methods=["POST"])
def class_done(id, eid):
    s = db.get_or_404(Student, id)
    en = db.get_or_404(Enrolment, eid)
    if en.student_id != s.id or not en.is_online:
        abort(404)
    form = ClassDoneForm(prefix="cd")
    default = url_for("admin.student_detail", id=s.id)
    if not en.is_active:
        flash("This course is finished. Classes cannot be added.", "error")
    elif not form.validate_on_submit():
        flash("; ".join(form.held_on.errors) or "Please choose the class date.", "error")
    elif form.held_on.data < en.start_date:
        flash("The class date cannot be before the course start date.", "error")
    else:
        db.session.add(ClassHeld(enrolment_id=en.id, held_on=form.held_on.data))
        db.session.commit()
        paid, done, left = en.online_balance()
        if left > 0:
            flash(f"Class saved for {s.name}: {left} paid class{'es' if left != 1 else ''} left.", "success")
        elif left == 0:
            flash(f"Class saved. {s.name} has used all paid classes: the next {ONLINE_PACK_CLASSES} classes "
                  "should be paid before the next class.", "warning")
        else:
            flash(f"Class saved. {s.name} has {-left} class{'es' if left != -1 else ''} not paid yet.", "warning")
    return _back_to(default)


@bp.route("/students/<int:id>/courses/<int:eid>/class-undo", methods=["POST"])
def class_undo(id, eid):
    s = db.get_or_404(Student, id)
    en = db.get_or_404(Enrolment, eid)
    if en.student_id != s.id:
        abort(404)
    if DeleteForm().validate_on_submit() and en.classes_held:
        last = max(en.classes_held, key=lambda c: (c.held_on, c.id))
        db.session.delete(last)
        db.session.commit()
        flash(f"Removed the class of {last.held_on.strftime('%d %b %Y')}.", "success")
    return _back_to(url_for("admin.student_detail", id=s.id))
