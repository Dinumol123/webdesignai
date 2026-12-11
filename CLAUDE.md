# CLAUDE.md – Mewije Music Academy website

Read `docs/PRD.md` for the full product requirements. This file covers how to work in this project.

## Who you are working with
- The owner is a **non-technical business owner**. Explain in plain language with practical examples, avoid jargon (or explain it), and give click-by-click VS Code steps and copy-paste PowerShell commands.
- Ask questions in small groups (1–3). Multiple-choice questions work well when text questions get skipped.
- **Get approval before** changing scope, the tech stack, or anything the owner decided (see the PRD's §20 Decision Log). Record new decisions in `docs/DISCOVERY_NOTES.md` and update `docs/PRD.md`.
- Clearly separate a design preview from a working feature. Never claim something works unless it has been run and tested.
- **Never ask for passwords, API keys or payment credentials in chat.** The owner creates the admin login themselves: locally through the browser page `/admin/first-time-setup` (local-only, auto-disabled once a login exists or when `DATABASE_URL` is set), or with `create-admin`.
- **The owner asked Claude to run the development server.** Start it in the background with `.\.venv\Scripts\python.exe run.py` and restart it after code changes (stop the python process listening on port 5000 first). The server has no auto-reload.

## Owner's rules (must never be broken)
1. **No teacher names anywhere on the public website.** A test enforces this.
2. Show only **"starting from"** prices. Online fees always say "Contact us for online fees".
3. **No student names and no recognisable children's photos** without written parental permission. Gallery uploads require the permission checkbox.
4. **Never invent facts** (fees, awards, counts, years, timings, "closed on Sunday", etc.). Unknowns stay as TBC placeholders.
5. Official name: **Mewije Music Academy**. Colours: Purple & Gold (`#4b2a7b`, `#331c57`, `#d4a531`). English only.
6. Fee rules (PRD §6.5): the owner confirmed the full fee table with five worked examples on 11 Dec 2026, so the admin panel **suggests** amounts (`app/fees.py`). Never change a fee rule or add a new one (late fees, discounts, new course types) until the owner confirms it with worked examples. Suggestions only: the owner always decides the amount, and fees are never shown on the public website.
7. **Razorpay stays in TEST MODE.** Never add, request or configure live keys (`rzp_live_`), never remove the test-key check in `app/payments.py`, and never enable real payments, unless the owner explicitly approves going live (after go-live, confirmed fee rules and a Refund & Cancellation policy). Never print or commit the key secret.

## Commands (Windows PowerShell, from the project root)
```powershell
.\.venv\Scripts\python.exe run.py                       # run locally → http://127.0.0.1:5000 , /admin
.\.venv\Scripts\python.exe -m pytest -q                 # run all tests (must stay green)
.\.venv\Scripts\flask.exe --app run setup               # create tables + starting content (safe to re-run)
.\.venv\Scripts\flask.exe --app run create-admin        # owner creates login (interactive, hidden password)
.\.venv\Scripts\flask.exe --app run reset-password      # owner resets password
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
- Python 3.12 is installed per-user at `%LOCALAPPDATA%\Programs\Python\Python312`. It is **not on PATH**, so always use `.venv\Scripts\…`.
- Git is installed (Git for Windows; use the Bash tool or `git` in PowerShell). MySQL is **not installed**. Local development uses SQLite (`instance/mewije.db`).
- PowerShell 5.1: use `;` and `if ($?)`, not `&&`.

## Architecture
- Flask app factory in `app/__init__.py` (`create_app`), plus the CLI commands `setup`, `create-admin` and `reset-password`.
- `app/config.py` loads `.env` **at import time** (before `Config` reads `SECRET_KEY`). `DATABASE_URL` empty → SQLite; MySQL in production via `mysql+pymysql://…`.
- Blueprints: `app/public/routes.py` (Home, Courses, Achievements, Events, Gallery, Contact + enquiry, Thank-you) and `app/admin/routes.py` (mounted at `/admin`, `before_request` forces login except for `admin.login`).
- `app/models.py`: Admin, LoginAttempt, Setting (key/value), Course, Achievement, Event, GalleryItem, Enquiry. Times are stored in **UTC** and shown in **IST** via the Jinja filter `ist`. The `wa_phone` filter adds country code 91 to Indian numbers.
- `app/utils.py`: `DEFAULT_SETTINGS` + `SETTING_FIELDS` (the admin settings screen is driven by this list; field kinds `line`, `text`, `days`, `time`), `validate_setting`, `get_settings` (calls `add_derived`: the display `address`, `visiting_days` and `visiting_hours` are **built from the address parts and opening-hours fields**, never stored, so the website and Google data always match), `business_schema` (schema.org MusicSchool/LocalBusiness data), `maps_place_url`, `wa_link`, `save_image` (validate → auto-rotate → resize to 1600 px → strip EXIF → random name under `static/uploads/<sub>/`), `delete_image`.
- `app/forms.py`: all WTForms. `DeleteForm` is an empty form used for CSRF on delete, logout and the settings text form.
- Templates: `templates/public/base.html` (header, footer, SVG icon sprite, JSON-LD) + `_macros.html`; `templates/admin/base.html` + `_form.html` (import macros **`with context`** so `delete_form` is available).
- Every page gets `site` (the settings dict), `wa(text)`, `maps_place_url` and `business_schema()` from a context processor.
- Local SEO: `/sitemap.xml` and `/robots.txt` (public blueprint) use the request's domain; `BEHIND_PROXY=true` in `.env` enables ProxyFix on the live host so links are `https://`. Admin pages send `X-Robots-Tag: noindex`. Owner's Google Business Profile guide: `docs/GOOGLE_BUSINESS_PROFILE_GUIDE.md`.
- **Payments (Razorpay, TEST MODE ONLY):** `app/payments.py` (stdlib only: create order, list order payments, HMAC signature check; `payments_enabled()` is true only for `rzp_test_` keys), model `PaymentRequest` (`payment_requests` table), public routes `/pay/<token>` (+ `/order`, `/verify`, `/failed`, `/result`), admin `/admin/payments`, `static/js/pay.js`. Keys `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` in `.env`; `TestConfig` uses fake keys and tests monkeypatch the API (tests never call Razorpay). PRD §18.1 FR-PAY.
- **Student register (Phase 9A, admin only, no fees):** models `Student` + `Enrolment` (one row per course a student takes; `end_date` None = running), admin `/admin/students` (+ `/new?enquiry=<id>`, `/<id>`, `/<id>/edit`, `/<id>/courses…`). SQLite does not enforce `ondelete`, so `course_delete`, `enquiry_delete` and `data_request_complete` null the links by hand. PRD §18.2.
- **Fee record book (Phase 9B part 1, admin only):** model `FeePayment` (`fee_payments`; receipt no. `YYYY-0001`; never deleted, only `cancelled`; kept with `student_name` when a student/course is deleted, links nulled by hand), admin `/admin/fees` (Received), `/admin/fees/not-paid`, `/admin/students/<id>/fees/new`, `/admin/fees/<id>` (printable receipt). PRD §18.3.
- **Suggested fee amounts (Phase 9B part 2):** `app/fees.py` `suggest()` (rules confirmed by the owner with five worked examples on 11 Dec 2026), model `FeeRate` (`fee_rates`, whole rupees, keys `admission`, `online_india_per_class`, `online_overseas_per_class`, `course-<id>-Group|Individual`; seeded from `seed.FEE_TABLE`), admin `/admin/fees/rates`, JSON `/admin/students/<id>/fees/suggest`. Enrolment modes: At the institute / Online (India) / Online (outside India). Suggestions only: the amount box is never auto-filled. PRD §18.4.
- **Online classes:** paid in advance, 4 at a time (`ONLINE_PACK_KIND` "Online classes (4)", `ONLINE_PACK_CLASSES`). Model `ClassHeld` (`classes_held`) = one "Class done"; `Enrolment.online_balance()` = (paid, done, left). Admin `/admin/online-classes`, `/students/<id>/courses/<eid>/class-done` and `/class-undo`; online courses are excluded from the monthly not-paid list and shown in their own section.
- **Pay Fees on the website (TEST MODE):** `app/online_fees.py` (`find_students` by name + phone, `payable_items`, `checkout` → PaymentRequest, `record_fee` → FeePayment once, method `Razorpay (test)`), models `FeeCheckout` (`fee_checkouts`) and `PayLookupAttempt`, public `/pay-fees`, `/pay-fees/choose`, `/pay-fees/start` (then the existing `/pay/<token>`). `pay_verify` and admin `payment_check` call `record_fee`. Delete routes remove/null `FeeCheckout` rows by hand. PRD FR-PAY11–13.
- **Legal + data rights:** `/privacy-policy`, `/terms`, `/refund-policy` (drafts, `LEGAL_UPDATED`/`LEGAL_IS_DRAFT` in `app/public/routes.py`), `/delete-my-data` (model `DataRequest`, admin `/admin/data-requests`; deletes enquiries + unpaid payment links for a phone number after the owner confirms; paid payment records kept). PRD §7.9.
- Static: `static/css/style.css` (public), `static/css/admin.css`, `static/js/main.js` (mobile menu, gallery filter, lightbox).
- `website/` is the **superseded** static V1.0. Do not edit it; it is kept for reference only.

## Conventions
- Contact details and page text come from **Settings**, never hard-coded in templates (except fixed explanatory copy such as the "Why Mewije?" and exam-board blocks).
- Hidden or unpublished items must never be shown publicly. Filter with `is_published=True` in public routes.
- Deleting a course must keep its enquiries (`course_id` set to NULL; `course_name` text kept).
- New user-facing wording: short, friendly, business language ("Save", "Add Event", "Starting price").
- **Legal pages** (`templates/public/privacy.html`, `terms.html`; PRD §7.9): whenever a change affects personal data (new form fields, email alerts, online payments, analytics, a new third-party service, the hosting provider), update the Privacy Policy in the same change and bump `LEGAL_UPDATED` in `app/public/routes.py`. Never state anything in them that the site does not actually do. They are drafts (`LEGAL_IS_DRAFT = True`) until the owner approves them and an advocate reviews them. Claude is not a lawyer and must say so.
- Any new public form needs CSRF, server-side validation with per-field messages, and the spam-trap pattern.
- Uploads only go through `save_image`. Never trust the filename or extension alone.
- Add or adjust tests in `tests/test_app.py` for every behaviour change. Keep the "no teacher names" test.

## Before saying "done"
1. `pytest` passes.
2. Start the app and check the affected pages return 200 (and look right on a narrow width).
3. Tell the owner, in plain language, what changed, how to try it, and what is still not working.

## Git workflow (owner's MANDATORY rule, decided 2026-12-09)
- Branches: **`Development`** (all work happens here) and **`production`** (what goes live).
- **Commit a checkpoint on `Development` before starting each phase**, with a short plain-language message. Do a quick code review first (no secrets staged, `.env`/`instance/`/uploads ignored, `pytest` green).
- All commits and pushes go to **`Development` only**.
- **Never commit or push straight to `production`. Never.** Production is updated **only** by merging `Development` into it (`git switch production; git merge Development`), and only when the owner approves a release. Once GitHub is connected: a Pull Request `Development → production` with branch protection, never a direct push.
- Enforcement (do not weaken or bypass): hooks in `.githooks/` (`pre-commit`, `pre-merge-commit`, `pre-push`), activated with `git config core.hooksPath .githooks` (set this again after any fresh clone); `branch.production.mergeoptions=--no-ff`; deny rules in `.claude/settings.json`. Never use `--no-verify`.
- Never commit `.env`, the database, uploaded photos or `.claude/settings.local.json`.
- Commit author is set locally to "Mewije Music Academy" with a placeholder email. Do not put the owner's real email in Git without their approval.
- No online repository (remote) yet. Ask the owner before creating or pushing to one.

## Project hub: keep it up to date automatically (owner's standing instruction)
- The owner's progress board is the artifact **"Mewije Project Hub"** (slug `9e22a688-6460-42d6-8b9d-6484269ba212`, https://claude.ai/artifact/LXabSM8Buaj2Trp5i5U2do), built from `docs/hub/index.html` + `docs/hub/data.json`.
- **Use the `update-project-hub` skill (`.claude/skills/update-project-hub/SKILL.md`) without being asked**, as the last step of any turn where project work moved forward:
  - a feature was built, changed, fixed or tested;
  - the owner approved, decided or confirmed something;
  - the owner supplied content (logo, photos, achievement facts) or finished a task (e.g. created their login);
  - a phase started or finished, or the website went live.
- Also use it whenever the owner asks about progress, status, "the board" or "the hub".
- Skip it only for pure questions or chat where nothing changed.
- Never edit card statuses by hand outside the skill. The skill runs the checker (`collect_status.py`), which applies the automatic rules, and then you judge the rest with evidence.
- When the website goes live, set `environments.production.url` in `docs/hub/data.json` so the skill checks the live site.

## Pending (see PRD §17)
Logo, photos, achievement details (exam-pass count, High Achiever Award details, "since 2006" meaning), guitar exam board, Instagram account type, Google Business Profile (owner creates + verifies, then pastes links in Settings), Sunday open/closed, domain + Python/MySQL hosting, email alerts.
