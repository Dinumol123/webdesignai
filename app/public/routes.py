from datetime import date

from flask import Blueprint, Response, flash, redirect, render_template, session, url_for
from sqlalchemy import nulls_last

from ..extensions import db
from ..forms import GALLERY_CATEGORIES, EnquiryForm
from ..models import Achievement, Course, Enquiry, Event, GalleryItem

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


# Legal pages. Change LEGAL_UPDATED whenever the wording changes, and set
# LEGAL_IS_DRAFT = False once the owner (and a legal adviser) have approved them.
LEGAL_UPDATED = "10 December 2026"
LEGAL_IS_DRAFT = True


@bp.route("/privacy-policy")
def privacy():
    return render_template("public/privacy.html", legal_updated=LEGAL_UPDATED, legal_is_draft=LEGAL_IS_DRAFT)


@bp.route("/terms")
def terms():
    return render_template("public/terms.html", legal_updated=LEGAL_UPDATED, legal_is_draft=LEGAL_IS_DRAFT)


# Pages listed for Google. The thank-you page and the admin panel are left out.
SITEMAP_PAGES = [("public.index", "1.0"), ("public.courses", "0.9"), ("public.contact", "0.9"),
                 ("public.achievements", "0.7"), ("public.events", "0.6"), ("public.gallery", "0.6"),
                 ("public.privacy", "0.3"), ("public.terms", "0.3")]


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
            f"Sitemap: {url_for('public.sitemap', _external=True)}\n")
    return Response(body, mimetype="text/plain")
