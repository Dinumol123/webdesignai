"""Collect the Mewije project's current state and refresh docs/hub/data.json.

Run from the project root with the project's Python:
    .\\.venv\\Scripts\\python.exe .claude\\skills\\update-project-hub\\scripts\\collect_status.py [--no-tests] [--dry-run]

What it does (read-only except for docs/hub/data.json):
  * runs the pytest suite (unless --no-tests) and counts passed/failed
  * checks whether the local development server answers on http://127.0.0.1:5000
  * reads COUNTS from the local database (never names, phones or other personal data)
  * reads Git commits if Git and a repository exist, otherwise lists recently changed files
  * checks the live website if environments.production.url is set in data.json
  * applies each card's "auto" rule (e.g. admins>0 -> done) and records every change
It prints a JSON report so Claude can explain what changed. Cards without an
"auto" rule are left for Claude to judge.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path.cwd()
DATA_FILE = ROOT / "docs" / "hub" / "data.json"
SKIP_DIRS = {".venv", "venv", "__pycache__", ".pytest_cache", "instance", "uploads", ".git", "node_modules"}
VALID_STATUSES = {"plan", "dev", "test", "wait", "done"}


def run_tests():
    try:
        out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                             cwd=ROOT, capture_output=True, text=True, timeout=600)
    except Exception as exc:  # pragma: no cover
        return {"passed": 0, "failed": 0, "error": str(exc)}
    text = out.stdout + out.stderr
    passed = sum(int(n) for n in re.findall(r"(\d+) passed", text)[-1:])
    failed = sum(int(n) for n in re.findall(r"(\d+) failed", text)[-1:])
    errors = sum(int(n) for n in re.findall(r"(\d+) errors?", text)[-1:])
    failing = re.findall(r"^FAILED (\S+)", text, re.M)
    return {"passed": passed, "failed": failed + errors, "failing": failing[:10]}


def check_url(url, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status < 500
    except Exception:
        return False


def db_stats():
    """Counts only. Never read personal data from enquiries."""
    sys.path.insert(0, str(ROOT))
    try:
        from app import create_app
        from app.models import Achievement, Admin, Course, Enquiry, Event, GalleryItem
        from app.utils import get_settings
    except Exception as exc:
        return {"error": f"app import failed: {exc}"}
    app = create_app()
    with app.app_context():
        try:
            settings = get_settings()
            gallery = GalleryItem.query.filter_by(is_published=True).count()
            course_photos = Course.query.filter(Course.image_filename.isnot(None)).count()
            hero = 1 if settings.get("hero_image") else 0
            return {
                "admins": Admin.query.count(),
                "enquiries_total": Enquiry.query.count(),
                "enquiries_new": Enquiry.query.filter_by(status="New").count(),
                "courses_published": Course.query.filter_by(is_published=True).count(),
                "achievements_pending": Achievement.query.filter(Achievement.pending_note != "").count(),
                "events_total": Event.query.count(),
                "gallery_published": gallery,
                "logo_set": 1 if settings.get("logo_image") else 0,
                "hero_set": hero,
                "photos_total": gallery + course_photos + hero,
                "database": "MySQL (live)" if os.environ.get("DATABASE_URL") else "SQLite (instance/mewije.db)",
            }
        except Exception as exc:
            return {"error": f"database not ready: {exc}"}


def version_control():
    git = shutil.which("git")
    if git and (ROOT / ".git").exists():
        try:
            out = subprocess.run([git, "log", "-10", "--date=short", "--pretty=format:%ad %s"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=30)
            commits = [l for l in out.stdout.splitlines() if l.strip()]
            return {"tool": "git", "note": f"{len(commits)} most recent commits.", "recent": commits}
        except Exception:
            pass
    files = []
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS) and not p.name.endswith((".pyc", ".db")):
            files.append((p.stat().st_mtime, p.relative_to(ROOT).as_posix()))
    files.sort(reverse=True)
    recent = [f"{datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M')}  {name}" for t, name in files[:10]]
    note = ("Git is not installed, so there are no commits yet. Recently changed files are shown instead."
            if not git else "Git is installed but this folder is not a repository yet. Recently changed files are shown instead.")
    return {"tool": "none", "note": note, "recent": recent}


RULE = re.compile(r"^\s*([a-z_]+)\s*(==|>=|<=|>|<)\s*(-?\d+)\s*$")


def evaluate(rule, signals):
    m = RULE.match(rule or "")
    if not m or m.group(1) not in signals:
        return None
    left, op, right = signals[m.group(1)], m.group(2), int(m.group(3))
    try:
        left = int(left)
    except (TypeError, ValueError):
        return None
    return {"==": left == right, ">=": left >= right, "<=": left <= right, ">": left > right, "<": left < right}[op]


def main():
    args = set(sys.argv[1:])
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    today = date.today().isoformat()

    tests = None if "--no-tests" in args else run_tests()
    stats = db_stats()
    dev_up = check_url("http://127.0.0.1:5000/")
    envs = data.setdefault("environments", {})
    dev = envs.setdefault("development", {})
    prod = envs.setdefault("production", {"status": "not live", "url": ""})
    dev.update({"server": "running" if dev_up else "stopped", "url": "http://127.0.0.1:5000", "checked": today})
    if "database" in stats:
        dev["database"] = stats["database"]
    prod_up = None
    if prod.get("url"):
        prod_up = check_url(prod["url"], timeout=10)
        prod["status"] = "live" if prod_up else "down"
    prod["checked"] = today

    signals = {k: v for k, v in stats.items() if isinstance(v, int)}
    if tests is not None:
        data["tests"] = {"passed": tests["passed"], "failed": tests["failed"], "run": today}
        signals["tests_failed"] = tests["failed"]
    signals["dev_up"] = 1 if dev_up else 0
    signals["production_up"] = 1 if prod_up else 0

    changes = []
    for card in data.get("cards", []):
        auto = card.get("auto")
        if not auto:
            continue
        result = evaluate(auto.get("when"), signals)
        if result is None:
            continue
        new = auto.get("then") if result else auto.get("else", "keep")
        if new in VALID_STATUSES and new != card.get("s"):
            changes.append({"id": card["id"], "title": card["t"], "from": card.get("s"), "to": new})
            card["s"] = new

    data["stats"] = {k: v for k, v in stats.items() if k != "database"}
    data["version_control"] = version_control()
    data["updated"] = today

    if "--dry-run" not in args:
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "written": "--dry-run" not in args,
        "tests": tests, "dev_server": dev["server"], "production": prod,
        "stats": stats, "auto_card_changes": changes,
        "version_control": data["version_control"]["tool"],
        "status_counts": {s: sum(1 for c in data.get("cards", []) if c.get("s") == s) for s in sorted(VALID_STATUSES)},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
