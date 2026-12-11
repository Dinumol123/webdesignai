"""Parents pay fees on the website (Razorpay TEST mode only).

Flow: /pay-fees → parent types the student's name + the phone number on record → sees what can be paid
(this month's fee for courses at the institute, the next 4 classes for online courses) → a PaymentRequest is
created with the amount from OUR fee rates (never from the browser) → the existing /pay/<token> page takes the
Razorpay payment → when it is verified as Paid, record_fee() writes a FeePayment receipt (once).
Admission fees are not offered online: older students paid them before the system existed.
"""
import re
import secrets
from datetime import date, datetime, timedelta

from .extensions import db
from .fees import suggest
from .models import (ONLINE_METHOD_TEST, ONLINE_PACK_KIND, FeeCheckout, FeePayment, PaymentRequest, Student)
from .utils import IST_OFFSET, wa_phone

MAX_LOOKUPS = 8            # failed lookups per IP ...
LOOKUP_MINUTES = 30        # ... in this many minutes


def _norm(name):
    return re.sub(r"\s+", " ", (name or "").strip()).casefold()


def find_students(name, phone):
    """Active students with this phone number whose full name or first name matches what was typed."""
    key, typed = wa_phone(phone), _norm(name)
    if not key or len(typed) < 2:
        return []
    found = []
    for s in Student.query.filter_by(status="Active").order_by(Student.name).all():
        if wa_phone(s.phone) != key:
            continue
        full = _norm(s.name)
        if typed == full or typed == full.split(" ")[0]:
            found.append(s)
    return found


def today_ist():
    from .models import utcnow
    return (utcnow() + IST_OFFSET).date()


def _monthly_paid(enrolment_id, month):
    return FeePayment.query.filter_by(enrolment_id=enrolment_id, kind="Monthly fee", month=month,
                                      cancelled=False).first() is not None


def payable_items(student):
    """What the parent can pay now: list of dicts (enrolment, kind, month, amount, label, note)."""
    items = []
    today = today_ist()
    this_month = today.replace(day=1)
    next_month = (this_month.replace(day=28) + timedelta(days=4)).replace(day=1)
    for e in student.enrolments:
        if not e.is_active:
            continue
        if e.is_online:
            amount, text = suggest(e, ONLINE_PACK_KIND)
            if amount is None:
                continue
            paid, done, left = e.online_balance()
            note = (f"{left} paid class{'es' if left != 1 else ''} left" if left > 0
                    else "No paid classes left: please pay before the next class")
            items.append(dict(enrolment=e, kind=ONLINE_PACK_KIND, month=None, amount=amount,
                              label=f"{e.course_name}: next 4 online classes", note=note))
            continue
        month = this_month if not _monthly_paid(e.id, this_month) else next_month
        if month < e.start_date.replace(day=1) or _monthly_paid(e.id, month):
            continue
        amount, text = suggest(e, "Monthly fee", month)
        if amount is None:
            continue
        note = "Half fee for the first month" if "Half fee" in text else ("Paid in advance" if month == next_month else "")
        items.append(dict(enrolment=e, kind="Monthly fee", month=month, amount=amount,
                          label=f"{e.course_name}: {month.strftime('%B %Y')} fee", note=note))
    return items


def checkout(student, item):
    """Create (or reuse an unpaid) PaymentRequest for one item. Returns the PaymentRequest."""
    e = item["enrolment"]
    old = (FeeCheckout.query.join(PaymentRequest)
           .filter(FeeCheckout.enrolment_id == e.id, FeeCheckout.kind == item["kind"],
                   (FeeCheckout.month == item["month"]) if item["month"] else FeeCheckout.month.is_(None),
                   PaymentRequest.status.in_(["Pending", "Failed"]),
                   PaymentRequest.amount_paise == int(round(item["amount"] * 100)))
           .order_by(FeeCheckout.id.desc()).first())
    if old:                                      # an unpaid try for the same fee: carry on with it
        return old.payment_request
    purpose = item["label"]                     # course + month only: the child's name is not sent to Razorpay
    pr = PaymentRequest(token=secrets.token_urlsafe(18), payer_name=student.parent_name or "Parent / guardian",
                        phone=student.phone, email=student.email or "", purpose=purpose[:160],
                        amount_paise=int(round(item["amount"] * 100)), test_mode=True,
                        admin_notes="Started by the parent on the website (Pay Fees).")
    db.session.add(pr)
    db.session.flush()
    db.session.add(FeeCheckout(payment_request_id=pr.id, student_id=student.id, enrolment_id=e.id,
                               kind=item["kind"], month=item["month"]))
    db.session.commit()
    return pr


def record_fee(pr):
    """After a website payment is Paid: create its receipt once. Safe to call more than once."""
    if pr is None or pr.status != "Paid":
        return None
    co = FeeCheckout.query.filter_by(payment_request_id=pr.id).first()
    if co is None or co.fee_payment_id:
        return co.fee_payment if co else None
    paid_on = (pr.paid_at + IST_OFFSET).date() if pr.paid_at else today_ist()
    st = co.student
    fp = FeePayment(receipt_no=FeePayment.next_receipt_no(paid_on.year), student_id=co.student_id,
                    student_name=st.name if st else pr.payer_name, enrolment_id=co.enrolment_id,
                    course_name=co.enrolment.course_name if co.enrolment else "", kind=co.kind, month=co.month,
                    amount_paise=pr.amount_paise, method=ONLINE_METHOD_TEST, paid_on=paid_on,
                    reference=(pr.razorpay_payment_id or "")[:80],
                    notes="Paid by the parent on the website through Razorpay TEST MODE: no real money.")
    db.session.add(fp)
    db.session.flush()
    co.fee_payment_id = fp.id
    db.session.commit()
    return fp
