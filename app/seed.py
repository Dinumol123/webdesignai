"""Starting content: the same wording the owner approved on 5 Dec 2026."""
from .extensions import db
from .models import Achievement, Course, FeeRate

COURSES = [
    dict(title="Keyboard & Piano", slug="keyboard", icon="note", sort_order=1, price_from=700,
         tags="Beginner–Advanced, ABRSM & RSL exams, Online too",
         description="Learn keyboard and piano step by step, from your very first notes to advanced pieces, with preparation for internationally recognised grade exams.",
         levels="Beginner to advanced", exams="ABRSM and RSL exam preparation",
         class_info="1 hour, once a week · Group or individual",
         institute_timing="Saturday classes", online_info="Yes, at a time arranged with you"),
    dict(title="Guitar", slug="guitar", icon="note", sort_order=2, price_from=700,
         tags="Beginner–Advanced, Grade exams, Online too",
         description="Learn guitar from the basics through to advanced playing, with grade exam preparation for those who want a qualification.",
         levels="Beginner to advanced", exams="Grade exam preparation",
         class_info="1 hour, once a week · Group or individual",
         institute_timing="Saturday classes", online_info="Yes, at a time arranged with you"),
    dict(title="Violin", slug="violin", icon="note", sort_order=3, price_from=500,
         tags="Beginner–Advanced, RSL exams, Online too",
         description="Learn violin from the first bow strokes to advanced repertoire, with preparation for RSL grade exams.",
         levels="Beginner to advanced", exams="RSL exam preparation",
         class_info="1 hour, once a week · Group or individual",
         institute_timing="Class time arranged to suit you", online_info="Yes, at a time arranged with you"),
    dict(title="Dance", slug="dance", icon="dance", sort_order=4, price_from=600,
         tags="Bharatanatyam, Cinematic, All ages",
         description="Classical Bharatanatyam and lively cinematic dance, for children, teenagers and adults.",
         levels="Bharatanatyam · Cinematic dance · All ages", exams="",
         class_info="1 hour, once a week · Group or individual",
         institute_timing="Class time arranged to suit you",
         online_info="Not available: dance classes are at the institute only"),
]

ACHIEVEMENTS = [
    dict(title="Grade Exam Success", icon="cert", sort_order=1,
         description="Many of our students have successfully passed graded music exams in Piano, Violin and Guitar, conducted by the internationally recognised exam boards ABRSM and RSL.",
         pending_note="Number of students / grades: to be confirmed"),
    dict(title="High Achiever Award – South India", icon="award", sort_order=2,
         description="A High Achiever Award in South India.",
         pending_note="Awarding organisation, year and who received it: to be confirmed"),
    dict(title="Kerala State School Kalolsavam", icon="star", sort_order=3,
         description="Our students have won First A Grades at the Kerala State School Kalolsavam.",
         pending_note="\"Since 2006\": meaning and events to be confirmed"),
]


def seed_content():
    added = 0
    if Course.query.count() == 0:
        for c in COURSES:
            db.session.add(Course(**c))
            added += 1
    if Achievement.query.count() == 0:
        for a in ACHIEVEMENTS:
            db.session.add(Achievement(**a))
            added += 1
    db.session.flush()
    if FeeRate.query.count() == 0:
        added += seed_fee_rates()
    db.session.commit()
    return added


# Owner's fee table, confirmed with worked examples on 11 Dec 2026 (PRD §6.5 FEE-01…07b).
# Monthly fees at the institute; beginner and advanced pay the same.
FEE_TABLE = {"keyboard": {"Group": 700, "Individual": 1200}, "guitar": {"Group": 700, "Individual": 1200},
             "violin": {"Group": 500, "Individual": 1200}, "dance": {"Group": 600, "Individual": 1200}}
FEE_GENERAL = {"admission": 500, "online_india_per_class": 500, "online_overseas_per_class": 1000}


def seed_fee_rates():
    added = 0
    for key, rupees in FEE_GENERAL.items():
        db.session.add(FeeRate(key=key, rupees=rupees))
        added += 1
    for course in Course.query.all():
        for class_type, rupees in FEE_TABLE.get(course.slug, {}).items():
            db.session.add(FeeRate(key=f"course-{course.id}-{class_type}", rupees=rupees))
            added += 1
    return added
