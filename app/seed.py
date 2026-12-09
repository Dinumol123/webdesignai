"""Starting content: the same wording the owner approved on 5 Dec 2026."""
from .extensions import db
from .models import Achievement, Course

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
    db.session.commit()
    return added
