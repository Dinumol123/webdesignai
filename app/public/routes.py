from datetime import date

from flask import Blueprint, Response, abort, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import nulls_last

from ..extensions import db
from ..forms import GALLERY_CATEGORIES, DataRequestForm, EnquiryForm, PayFeesLookupForm
from .. import online_fees, payments
from ..models import (Achievement, Course, DataRequest, Enquiry, Event, FeeCheckout, GalleryItem, PayLookupAttempt,
                      PaymentRequest, Student, utcnow)

bp = Blueprint("public", __name__)


def published_courses():
    return Course.query.filter_by(is_published=True).order_by(Course.sort_order, Course.id).all()


@bp.route("/")
def index():
    achievements = (Achievement.query.filter_by(is_published=True, show_on_home=True)
                    .order_by(Achievement.sort_order, Achievement.id).limit(3).all())
    upcoming = (Event.query.filter(Event.is_published.is_(True), Event.event_date >= date.today())
                .order_by(Event.event_date).limit(3).all())
    return render_template("public/index.html", courses=published_courses(),
                           achievements=achievements, upcoming=upcoming)


@bp.route("/courses")
def courses():
    return render_template("public/courses.html", courses=published_courses())


@bp.route("/achievements")
def achievements():
    items = (Achievement.query.filter_by(is_published=True)
             .order_by(Achievement.sort_order, Achievement.id).all())
    return render_template("public/achievements.html", achievements=items)


@bp.route("/events")
def events():
    today = date.today()
    base = Event.query.filter_by(is_published=True)
    upcoming = base.filter(Event.event_date >= today).order_by(Event.event_date).all()
    past = (base.filter((Event.event_date < today) | (Event.event_date.is_(None)))
            .order_by(nulls_last(Event.event_date.desc())).all())
    return render_template("public/events.html", upcoming=upcoming, past=past)


@bp.route("/gallery")
def gallery():
    photos = GalleryItem.query.filter_by(is_published=True).order_by(GalleryItem.created_at.desc()).all()
    used = [c for c in GALLERY_CATEGORIES if any(p.category == c for p in photos)]
    return render_template("public/gallery.html", photos=photos, categories=used)


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    courses_list = published_courses()
    form = EnquiryForm()
    form.course.choices = ([("", "Please choose")] + [(str(c.id), c.title) for c in courses_list]
                           + [("other", "Not sure yet / other")])
    if form.validate_on_submit():
        if form.website.data:  # spam trap filled in by a robot – pretend success
            return redirect(url_for("public.thank_you"))
        course = None
        if form.course.data not in ("", "other"):
            course = db.session.get(Course, int(form.course.data))
        enquiry = Enquiry(
            student_name=form.student_name.data.strip(),
            student_age=form.student_age.data,
            parent_name=(form.parent_name.data or "").strip(),
            phone=form.phone.data.strip(),
            email=(form.email.data or "").strip(),
            course_id=course.id if course else None,
            course_name=course.title if course else "Not sure yet / other",
            mode=form.mode.data,
            location=(form.location.data or "").strip(),
            message=(form.message.data or "").strip(),
            consent=bool(form.consent.data),
            status="New",
        )
        db.session.add(enquiry)
        db.session.commit()
        session["last_enquiry_course"] = enquiry.course_name
        return redirect(url_for("public.thank_you"))
    if form.is_submitted() and form.errors:
        flash("Please check the highlighted fields below.", "error")
    return render_template("public/contact.html", form=form)


@bp.route("/thank-you")
def thank_you():
    course = session.pop("last_enquiry_course", None)
    return render_template("public/thank_you.html", course=course)


# ------------------------------------------------------------ payments (Razorpay TEST mode)
# The payer opens a private link /pay/<token> created by the owner in the admin
# panel. The amount always comes from our database, never from the browser.

def _payment(token):
    pr = PaymentRequest.query.filter_by(token=token).first()
    if pr is None:
        abort(404)
    return pr


def _clean(text, limit=300):
    return " ".join(str(text or "").split())[:limit]


@bp.route("/pay/<token>")
def pay(token):
    pr = _payment(token)
    return render_template("public/pay.html", pr=pr, enabled=payments.payments_enabled(),
                           key_id=payments.key_id())


@bp.route("/pay/<token>/order", methods=["POST"])
def pay_order(token):
    pr = _payment(token)
    if not pr.can_pay:
        return jsonify(error="This payment is no longer open."), 409
    if not payments.payments_enabled():
        return jsonify(error="Online payment is not available right now. Please contact us."), 503
    if not pr.razorpay_order_id:  # one order per request; Razorpay allows retries on the same order
        try:
            order = payments.create_order(pr.amount_paise, f"MMA-{pr.id}", {"payment_request": str(pr.id)})
        except payments.PaymentError as err:
            return jsonify(error=str(err)), 502
        if int(order.get("amount", -1)) != pr.amount_paise or not order.get("id"):
            return jsonify(error="Razorpay returned an unexpected order. Please contact us."), 502
        pr.razorpay_order_id = order["id"]
        db.session.commit()
    return jsonify(
        key=payments.key_id(), order_id=pr.razorpay_order_id, amount=pr.amount_paise, currency="INR",
        name=get_site_name(), description=pr.purpose,
        prefill={"name": pr.payer_name, "contact": pr.phone, "email": pr.email or ""},
    )


@bp.route("/pay/<token>/verify", methods=["POST"])
def pay_verify(token):
    pr = _payment(token)
    data = request.get_json(silent=True) or {}
    payment_id = _clean(data.get("razorpay_payment_id"), 64)
    order_id = _clean(data.get("razorpay_order_id"), 64)
    signature = _clean(data.get("razorpay_signature"), 128)
    result_url = url_for("public.pay_result", token=pr.token)
    if pr.status == "Paid":
        return jsonify(ok=pr.razorpay_payment_id == payment_id, redirect=result_url)
    if pr.status == "Cancelled":
        return jsonify(ok=False, redirect=result_url), 409
    if order_id == pr.razorpay_order_id and payments.signature_is_valid(order_id, payment_id, signature):
        pr.status = "Paid"
        pr.razorpay_payment_id = payment_id
        pr.razorpay_signature = signature
        pr.paid_at = utcnow()
        pr.last_error = ""
        db.session.commit()
        online_fees.record_fee(pr)          # website fee payments get their receipt straight away
        return jsonify(ok=True, redirect=result_url)
    pr.status = "Failed"
    pr.attempts += 1
    pr.last_error = "The payment could not be verified (signature check failed)."
    db.session.commit()
    return jsonify(ok=False, redirect=result_url), 400


@bp.route("/pay/<token>/failed", methods=["POST"])
def pay_failed(token):
    pr = _payment(token)
    data = request.get_json(silent=True) or {}
    if pr.status in ("Pending", "Failed"):
        pr.status = "Failed"
        pr.attempts += 1
        reason = _clean(data.get("description")) or "The payment did not go through."
        code = _clean(data.get("code"), 40)
        pr.last_error = f"{reason} ({code})" if code else reason
        db.session.commit()
    return jsonify(ok=False, redirect=url_for("public.pay_result", token=pr.token))


@bp.route("/pay/<token>/result")
def pay_result(token):
    pr = _payment(token)
    co = FeeCheckout.query.filter_by(payment_request_id=pr.id).first()
    return render_template("public/pay_result.html", pr=pr, receipt=co.fee_payment if co else None)


def get_site_name():
    from ..utils import get_settings
    return get_settings()["institution_name"]


# ------------------------------------------------------------ data deletion request (DPDP Act)

@bp.route("/delete-my-data", methods=["GET", "POST"])
def data_request():
    form = DataRequestForm()
    if form.validate_on_submit():
        if not form.website.data:  # spam trap: robots fill it in; pretend success and save nothing
            db.session.add(DataRequest(phone=form.phone.data.strip(), name=(form.name.data or "").strip(),
                                       message=(form.message.data or "").strip()))
            db.session.commit()
        return redirect(url_for("public.data_request", sent=1))
    if form.is_submitted() and form.errors:
        flash("Please check the highlighted fields below.", "error")
    return render_template("public/data_request.html", form=form, sent=request.args.get("sent") == "1",
                           legal_is_draft=False)


# Legal pages. Change LEGAL_UPDATED whenever the wording changes, and set
# LEGAL_IS_DRAFT = False once the owner (and a legal adviser) have approved them.
LEGAL_UPDATED = "11 December 2026"
LEGAL_IS_DRAFT = True


@bp.route("/privacy-policy")
def privacy():
    return render_template("public/privacy.html", legal_updated=LEGAL_UPDATED, legal_is_draft=LEGAL_IS_DRAFT)


@bp.route("/terms")
def terms():
    return render_template("public/terms.html", legal_updated=LEGAL_UPDATED, legal_is_draft=LEGAL_IS_DRAFT)


@bp.route("/refund-policy")
def refund():
    return render_template("public/refund.html", legal_updated=LEGAL_UPDATED, legal_is_draft=LEGAL_IS_DRAFT)


# Pages listed for Google. The thank-you page and the admin panel are left out.
SITEMAP_PAGES = [("public.index", "1.0"), ("public.courses", "0.9"), ("public.contact", "0.9"),
                 ("public.achievements", "0.7"), ("public.events", "0.6"), ("public.gallery", "0.6"),
                 ("public.pay_fees", "0.5"), ("public.privacy", "0.3"), ("public.terms", "0.3"), ("public.refund", "0.3")]


@bp.route("/sitemap.xml")
def sitemap():
    urls = "".join(
        f"<url><loc>{url_for(ep, _external=True)}</loc><priority>{prio}</priority></url>"
        for ep, prio in SITEMAP_PAGES)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    return Response(xml, mimetype="application/xml")


@bp.route("/robots.txt")
def robots():
    body = ("User-agent: *\n"
            "Disallow: /admin\n"
            "Disallow: /pay/\n"
            f"Sitemap: {url_for('public.sitemap', _external=True)}\n")
    return Response(body, mimetype="text/plain")


# ------------------------------------------------------------ Pay Fees (parents pay on the website; Razorpay TEST mode)
# The parent proves who they are with two things we already hold: the student's name and the phone number on record.
# Amounts always come from our fee rates, never from the browser. Wrong guesses are limited per IP address.

PAYFEES_SESSION_MINUTES = 30


def _lookup_blocked(ip):
    from datetime import timedelta
    PayLookupAttempt.query.filter(PayLookupAttempt.attempted_at < utcnow() - timedelta(days=1)).delete()  # keep 1 day only
    db.session.commit()
    since = utcnow() - timedelta(minutes=online_fees.LOOKUP_MINUTES)
    return PayLookupAttempt.query.filter(PayLookupAttempt.ip == ip,
                                         PayLookupAttempt.attempted_at >= since).count() >= online_fees.MAX_LOOKUPS


def _session_students():
    from datetime import datetime, timedelta
    data = session.get("payfees") or {}
    try:
        started = datetime.fromisoformat(data.get("at", ""))
    except ValueError:
        return []
    if utcnow() - started > timedelta(minutes=PAYFEES_SESSION_MINUTES):
        session.pop("payfees", None)
        return []
    ids = [i for i in data.get("ids", []) if isinstance(i, int)]
    return [s for s in Student.query.filter(Student.id.in_(ids)).order_by(Student.name).all() if s.status == "Active"]


@bp.route("/pay-fees", methods=["GET", "POST"])
def pay_fees():
    form = PayFeesLookupForm()
    ip = request.remote_addr or "unknown"
    not_found = False
    if form.validate_on_submit():
        if form.website.data:                       # spam trap: pretend nothing was found
            not_found = True
        elif _lookup_blocked(ip):
            flash("Too many tries. Please wait half an hour, or contact us on WhatsApp.", "error")
        else:
            found = online_fees.find_students(form.student_name.data, form.phone.data)
            if found:
                session["payfees"] = {"ids": [s.id for s in found], "at": utcnow().isoformat()}
                return redirect(url_for("public.pay_fees_choose"))
            db.session.add(PayLookupAttempt(ip=ip))
            db.session.commit()
            not_found = True
    return render_template("public/pay_fees.html", form=form, not_found=not_found,
                           enabled=payments.payments_enabled())


@bp.route("/pay-fees/choose")
def pay_fees_choose():
    students = _session_students()
    if not students:
        flash("Please enter the student's name and phone number again.", "warning")
        return redirect(url_for("public.pay_fees"))
    rows = [(s, online_fees.payable_items(s)) for s in students]
    return render_template("public/pay_fees_choose.html", rows=rows, enabled=payments.payments_enabled())


@bp.route("/pay-fees/start", methods=["POST"])
def pay_fees_start():
    from ..forms import DeleteForm      # empty form: checks the security token like every other form
    if not DeleteForm().validate_on_submit():
        abort(400)
    students = {s.id: s for s in _session_students()}
    sid = request.form.get("student", type=int)
    if sid not in students:
        flash("Please enter the student's name and phone number again.", "warning")
        return redirect(url_for("public.pay_fees"))
    if not payments.payments_enabled():
        flash("Online payment is not available right now. Please contact us.", "error")
        return redirect(url_for("public.pay_fees_choose"))
    wanted = (request.form.get("enrolment", type=int), request.form.get("kind", ""), request.form.get("month", ""))
    for item in online_fees.payable_items(students[sid]):     # recomputed here: nothing is taken from the browser
        key = (item["enrolment"].id, item["kind"], item["month"].isoformat() if item["month"] else "")
        if key == wanted:
            pr = online_fees.checkout(students[sid], item)
            return redirect(url_for("public.pay", token=pr.token))
    flash("That fee has already been paid or has changed. Please choose again.", "warning")
    return redirect(url_for("public.pay_fees_choose"))
