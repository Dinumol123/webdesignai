"""Suggested fee amounts (Phase 9B part 2).

Rules confirmed by the owner with worked examples on 11 Dec 2026 (PRD §6.5):
  FEE-01/02/09  Admission ₹500 per course, at the institute only; online students pay none.
  FEE-04        First month: joined on the 16th or later → half the monthly fee.
  FEE-05        Monthly fee by course and Group/Individual; Beginner and Advanced pay the same.
  FEE-07/07b    Online: paid IN ADVANCE for 4 classes at a time (outside India 4 × ₹1,000, inside India 4 × ₹500);
                the next 4 are paid when those 4 classes are done (owner, 11 Dec 2026).
  No late fees or discounts.
These are SUGGESTIONS only: the owner always sees them and can type a different amount.
"""
from .extensions import db
from .models import ONLINE_PACK_CLASSES, ONLINE_PACK_KIND, FeeRate

HALF_FEE_FROM_DAY = 16


def get_rate(key):
    row = db.session.get(FeeRate, key)
    return row.rupees if row else None


def course_key(course_id, class_type):
    return f"course-{course_id}-{class_type}"


def rupees_text(amount):
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def suggest(enrolment, kind, month=None):
    """Return (amount or None, explanation). amount is in rupees."""
    if enrolment is None:
        return None, ""
    online = enrolment.mode.startswith("Online")
    if kind == "Admission fee":
        if online:
            return None, "Online students do not pay an admission fee."
        fee = get_rate("admission")
        if fee is None:
            return None, "No admission fee is set. Add it under Fees → Fee rates."
        return fee, f"Admission fee for {enrolment.course_name} (one per course, at the institute)."
    if kind == ONLINE_PACK_KIND:
        if not online:
            return None, "4-class payments are only for online students. Choose Monthly fee."
        key = {"Online (India)": "online_india_per_class",
               "Online (outside India)": "online_overseas_per_class"}.get(enrolment.mode)
        if key is None:
            return None, "Open the student and choose Online (India) or Online (outside India) for this course."
        per = get_rate(key)
        if per is None:
            return None, "No online fee is set. Add it under Fees → Fee rates."
        where = "inside India" if key == "online_india_per_class" else "outside India"
        return per * ONLINE_PACK_CLASSES, (f"{ONLINE_PACK_CLASSES} online classes × {rupees_text(per)} ({where}), "
                                           "paid before the classes.")
    if kind != "Monthly fee":
        return None, ""
    if online:
        return None, f"Online students pay for {ONLINE_PACK_CLASSES} classes in advance. Choose “{ONLINE_PACK_KIND}”."
    if enrolment.course_id is None:
        return None, "This course was deleted, so there is no fee set for it."
    monthly = get_rate(course_key(enrolment.course_id, enrolment.class_type))
    if monthly is None:
        return None, f"No {enrolment.class_type.lower()} fee is set for {enrolment.course_name}. Add it under Fees → Fee rates."
    start = enrolment.start_date
    if month and (month.year, month.month) == (start.year, start.month) and start.day >= HALF_FEE_FROM_DAY:
        half = monthly / 2
        return half, (f"Half fee for the first month: joined on {start.strftime('%d %b')} (the 16th or later). "
                      f"Full fee is {rupees_text(monthly)}.")
    return monthly, f"{enrolment.course_name}, {enrolment.class_type.lower()}: {rupees_text(monthly)} a month."
