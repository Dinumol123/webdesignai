# Product Requirements Document (PRD)
# Mewije Music Academy – Website & Admin Panel

| | |
|---|---|
| **Product** | Mewije Music Academy public website + owner's admin panel |
| **Owner / decision-maker** | Institute owner (sole administrator) |
| **Document version** | 2.0 |
| **Last updated** | 8 December 2026 |
| **Status** | V1 requirements approved (5 Dec 2026); Change Request 1 – Admin Panel approved (8 Dec 2026); built and running locally; **not yet live** |
| **Sources** | Owner discovery interview (`docs/DISCOVERY_NOTES.md`), approved summary (`docs/REQUIREMENTS_SUMMARY.md`), original outline (`docs/REQUIREMENTS.md`) |

> **Rule for anyone using this document:** every fact about the institute in this PRD comes from the owner. Nothing may be invented: no fees, awards, counts, timings or claims. Unknowns are marked **TBC** (to be confirmed) and must stay as placeholders until the owner confirms them.

---

## Table of Contents
1. [Product Purpose](#1-product-purpose)
2. [Business Context](#2-business-context)
3. [Goals, Non-Goals and Success Measures](#3-goals-non-goals-and-success-measures)
4. [Users and Personas](#4-users-and-personas)
5. [Scope](#5-scope)
6. [Business Rules and Logic](#6-business-rules-and-logic)
7. [Public Website – Functional Requirements](#7-public-website--functional-requirements)
8. [Admin Panel – Functional Requirements](#8-admin-panel--functional-requirements)
9. [Key Workflows](#9-key-workflows)
10. [Data Model](#10-data-model)
11. [Editable Website Settings](#11-editable-website-settings)
12. [Integrations](#12-integrations)
13. [Non-Functional Requirements](#13-non-functional-requirements)
14. [Technology and Architecture](#14-technology-and-architecture)
15. [Deployment, Operations and Backup](#15-deployment-operations-and-backup)
16. [Testing and Acceptance Criteria](#16-testing-and-acceptance-criteria)
17. [Content Inventory and Pending Owner Inputs](#17-content-inventory-and-pending-owner-inputs)
18. [Roadmap and Future Phases](#18-roadmap-and-future-phases)
19. [Assumptions, Risks and Open Questions](#19-assumptions-risks-and-open-questions)
20. [Decision Log](#20-decision-log)
21. [Glossary](#21-glossary)

---

## 1. Product Purpose

### 1.1 Problem
Mewije Music Academy has **too few new students walking in**. New students come almost only through **word of mouth** and **local events where students perform**. The institute:
- has **no website**,
- is **not on Google Maps**,
- appears on Google only through its Instagram page (**@mewije_musicacademy**).

Parents searching online for "music class near me", "violin class Thrissur" or "dance class Viyyur" do not find the institute.

### 1.2 Product vision
A professional, mobile-first website that helps people **find** Mewije, **trust** it, and **contact** it in one tap. The owner manages it **without technical help**.

### 1.3 What the product does
1. **Attracts**: presents courses, starting prices, achievements, events and photos; optimised for local Google search.
2. **Converts**: one-tap **Call** and **WhatsApp** on every page, an **enquiry form**, and clear "visit any time, no appointment" information.
3. **Captures**: stores every form enquiry so none is lost, and lets the owner track follow-up (New → Contacted → Admitted/Closed).
4. **Self-manages**: a private **admin panel** lets the owner change prices, text, achievements, events, photos and contact details.

---

## 2. Business Context

### 2.1 The institute
| Item | Value |
|---|---|
| Official name | **Mewije Music Academy** (decided 5 Dec 2026; the original document's "Mewije Music and Dance" is not used) |
| Address | Chelappaden Memorial Building, Shornur Road, Near Companypadi Stop, P.O. Viyyur, Thrissur – 680010, Kerala |
| Map location | 10.552312, 76.214304 |
| Phone & WhatsApp | +91 90741 81913 (same number for both) |
| Email | None yet (a free Gmail is planned) |
| Instagram | @mewije_musicacademy |
| Website address (domain) | Not bought yet |
| Visiting hours | **Monday – Saturday, 9:30 AM – 6:30 PM**, no appointment needed |
| Language | English only |
| Brand colours | **Purple & Gold** (primary #4b2a7b, dark #331c57, accent #d4a531) |
| Logo | Exists (the Instagram profile picture); original file TBC |
| Track record | Owner states: students have won Kerala State School Kalolsavam First A Grades "since 2006" (meaning TBC) |

### 2.2 Courses offered
| Course | Teacher (**internal only, never shown on website**) | Levels / styles | Grade exams | At institute | Online | Website "from" price |
|---|---|---|---|---|---|---|
| Keyboard & Piano | Mr. Justin Joseph | Beginner → advanced | ABRSM and RSL | Fixed **Saturday** classes | Yes; time agreed with student | **₹700 / month** |
| Guitar | Mr. Justin Joseph | Beginner → advanced | Grade exams (board TBC) | Fixed **Saturday** classes | Yes; time agreed with student | **₹700 / month** |
| Violin | Mr. C.C. Joseph | Beginner → advanced | RSL | Time agreed with student | Yes; time agreed with student | **₹500 / month** |
| Dance | Mrs. Merlin Santhosh | Bharatanatyam, Cinematic; **all ages** | – | Time agreed with student | **No** | **₹600 / month** |

**For all courses:** 1 class a week, 1 hour; **group and individual** classes are both available; online classes are mostly one-to-one.

**Online classes:** Keyboard/Piano, Guitar and Violin only, on **Google Meet or Zoom**, for students **anywhere in India or abroad**, between **9:30 AM and 9:30 PM IST**.

### 2.3 Current way of working (as-is)
1. A parent **phones the owner directly**.
2. The owner invites them to **visit the institute** (Mon–Sat, 9:30–6:30, no appointment). This is an **informal meeting**, not a demo class.
3. The parent fills in a **paper admission form**.
4. The parent pays the **admission fee in cash**.
5. The student **starts the following week**.

Records are kept on paper or by the owner. Only the owner handles enquiries; there are no office staff.

### 2.4 Target audience
- **Parents** of children aged roughly 5–15, across **all of Thrissur town**
- **Teenagers** and **adults** learning for themselves (all courses are open to all ages)
- **Malayali / Indian families outside Kerala and abroad** wanting online classes

---

## 3. Goals, Non-Goals and Success Measures

### 3.1 Goals
| # | Goal |
|---|---|
| G1 | Be findable on Google search and Google Maps for local music/dance class searches |
| G2 | Turn visitors into contacts: Call, WhatsApp or enquiry form within one tap from any page |
| G3 | Build trust through achievements, exam results, events and photos |
| G4 | Never lose a form enquiry; let the owner track every one to a result |
| G5 | Owner updates all content alone, without technical help |
| G6 | Promote online classes to students outside Thrissur and India |

### 3.2 Non-goals (this release)
- Fee tracking, receipts or attendance ("Option B", deferred). The student register (Phase 9A, §18.2) was added on 11 Dec 2026.
- Online payments (Razorpay)
- Multiple admin users or teacher logins
- Malayalam language
- Automated WhatsApp messages (paid WhatsApp Business API)

### 3.3 Success measures (proposed; the owner sets targets)
| Measure | How it is seen |
|---|---|
| Website enquiries per month | Admin dashboard "Enquiries this month" |
| Enquiry → admission rate | Count of "Admitted" ÷ total enquiries (dashboard) |
| New enquiries left uncontacted | Dashboard "New enquiries" should trend to 0 |
| Google Maps calls / direction requests | Google Business Profile insights (after setup) |
| Owner self-sufficiency | Content changes made by the owner without developer help |

---

## 4. Users and Personas

| Persona | Description | Needs | Access |
|---|---|---|---|
| **Owner (Administrator)** | Runs the institute and is the only system user. Non-technical. | Simple screens in business language; see enquiries quickly; change prices, text and photos alone | Full admin panel (username + password) |
| **Parent** | Thrissur parent looking for classes for a child, usually on a mobile phone | Courses, prices, trust signals, location, an easy way to call or WhatsApp | Public website only |
| **Adult / teen learner** | Wants to learn an instrument or dance | Is it for my age? When are classes? How much? | Public website only |
| **Overseas / online student** | Lives outside Kerala or India | Online availability, time window (IST), how to ask fees | Public website only |

**Roles explicitly not required:** office staff, teachers, students or parents with logins.

---

## 5. Scope

### 5.1 Release history
| Release | Content | Status |
|---|---|---|
| V1.0 (static) | 4-page static site (Home, Courses, Achievements, Contact) | Built 5 Dec 2026, **superseded** by V1.1 (`website/` folder kept for reference) |
| **V1.1 (current)** | 6 public pages + enquiry form + admin panel (Change Request 1) | Built 8 Dec 2026; running locally; awaiting owner review and go-live |

### 5.2 In scope – V1.1
**Public website:** Home, Courses, Achievements, Events, Gallery, Contact (with enquiry form), Thank-you page, error pages, floating WhatsApp button, Call buttons, Google Map, Instagram link, local-search (SEO) data.

**Admin panel:** login/logout, login lockout, change password, dashboard, enquiries (list, filter, detail, status, notes, delete), courses, achievements, events, gallery photos, website settings (text, contact details, logo, main photo).

**Outside the website but in the plan:** step-by-step guidance for the owner to create a free Gmail and a **Google Business Profile** (Google Maps listing).

### 5.3 Out of scope – V1.1 (see Roadmap §18)
Fee and student management, payments, receipts, attendance, email alerts, a live Instagram feed, multi-user roles, Malayalam.

---

## 6. Business Rules and Logic

### 6.1 Content and publishing rules (mandatory)
| ID | Rule |
|---|---|
| BR-01 | **Teacher names must never appear anywhere on the public website.** (The "3 Specialist Teachers" count is allowed.) |
| BR-02 | Show only **"starting from"** monthly prices for in-person courses. Never show full fee tables. |
| BR-03 | Online class fees (India and overseas) are **never shown**; display "Contact us for online fees". |
| BR-04 | **No student names and no recognisable children's photos** without written parental permission. Every gallery upload requires the owner to tick a permission confirmation. |
| BR-05 | Achievement claims are published only in wording the owner approves. Unconfirmed details carry a visible yellow "TBC" label until the owner clears it. |
| BR-06 | No invented facts: awards, counts, years, affiliations or timings. |
| BR-07 | Visiting info is always shown as "{days}, {hours}. No appointment needed." |
| BR-08 | Dance is offered **at the institute only**, never online. |
| BR-09 | Overseas online classes run only within **9:30 AM – 9:30 PM IST**. |
| BR-10 | Hidden ("unpublished") courses, achievements, events and photos must never appear publicly. |

### 6.2 Enquiry rules
| ID | Rule |
|---|---|
| BR-20 | Statuses: **New → Contacted → Admitted** or **Closed**. Any status can be changed to any other by the owner. |
| BR-21 | Every new enquiry starts as **New**. |
| BR-22 | Duplicate enquiries (same phone) are **kept**, and the detail screen warns "This phone number has sent N other enquiries" with links. |
| BR-23 | Deleting a course must **not** delete its enquiries. The enquiry keeps the course name as text. |
| BR-24 | The owner should use **Closed** rather than delete for real enquiries. Delete is meant for spam and tests (the UI states this). |
| BR-25 | The WhatsApp follow-up link from the website's thank-you page must not contain the student's name or other personal details; it may contain the course name. |
| BR-26 | The enquirer must tick consent ("I agree that Mewije Music Academy may contact me about this enquiry"). |
| BR-27 | Indian 10-digit phone numbers are converted to WhatsApp format by adding country code 91 (a leading 0 is dropped). |

### 6.3 Event rules
| ID | Rule |
|---|---|
| BR-30 | An event dated **today or later** is "Upcoming"; after its date it automatically becomes "Past". Events without a date are listed under Past. |
| BR-31 | The Home page shows up to **3** upcoming published events, nearest first. |

### 6.4 Achievement rules
| ID | Rule |
|---|---|
| BR-40 | The Home page shows up to **3** published achievements marked "Show on Home page", by position number. |
| BR-41 | The dashboard counts achievements that still have a TBC note. |

### 6.5 Fee and admission rules (**recorded for the future fee module, NOT calculated by V1.1**)
These rules come from the owner and must be used exactly when fee tracking (Option B) is built.

| ID | Rule | Owner's example / expected result |
|---|---|---|
| FEE-01 | **Admission fee ₹500**, paid once, **in-person students only** | New keyboard student at the institute → ₹500 |
| FEE-02 | **No admission fee** for online or overseas students | Online violin student from Dubai → ₹0 admission |
| FEE-03 | Admission is charged **separately for dance and for instruments** | Keyboard + Dance → ₹500 + ₹500 = **₹1,000** |
| FEE-04 | **Joining mid-month:** join on the **1st–15th → full monthly fee**; join on the **16th or later → half the monthly fee** for the first month | Monthly fee ₹1,000, joins 20 Dec → ₹500 for December + ₹500 admission (in person) = **₹1,000** |
| FEE-05 | Monthly fees (in person) depend on **course** and **group vs individual**; **beginner and advanced pay the same** (owner, 11 Dec 2026). **Group:** Keyboard & Piano ₹700, Guitar ₹700, Violin ₹500, Dance ₹600. **Individual:** ₹1,200 for every course. The old "Keyboard ₹1,000" (5 Dec) is not used | Guitar group → ₹700/month; Violin individual → ₹1,200/month. Worked examples sent to the owner for confirmation |
| FEE-06 | Known amounts: Keyboard ₹1,000/month (type TBC); Keyboard/Guitar/Piano group in person from ₹700; Violin ₹500 (type TBC); Dance ₹600/month (corrected from ₹800 on 5 Dec 2026) | – |
| FEE-07 | Overseas online: **₹1,000 per hour** (= per class), in rupees. **Owner, 11 Dec 2026 (replaces "for the classes taken that month"): paid in advance for 4 classes at a time; the next 4 are paid when those 4 are done** | Starts → pays **₹4,000** before class 1; after class 4 → next ₹4,000 |
| FEE-07b | **Online students inside India** (Keyboard/Piano, Guitar, Violin): **₹500 per class** (owner, 11 Dec 2026), paid in advance for 4 classes at a time, like FEE-07. No admission fee (FEE-02). The public website still says "Contact us for online fees" (owner rule 2). Refund of unused classes: **TBC** | Starts → pays **₹2,000** before class 1; after class 4 → next ₹2,000 |
| FEE-08 | **Exam fees (ABRSM/RSL)** are paid separately to the exam board, not to the institute | – |
| FEE-09 | **Owner, 11 Dec 2026: two instruments = two admission fees** (₹500 per course joined in person). Still open: late fees and discounts; fees for online students in India | Keyboard + Guitar in person → ₹500 + ₹500 = **₹1,000** |
| FEE-10 | **Refund & cancellation rules (owner, 11 Dec 2026):** admission fee **not refundable**; if a student stops partway through a month, **that month's fee is not refunded**; missed classes → **make-up class**; tell the institute **before** stopping (no notice period set); classes cancelled by the institute → **substitute class**; fee **still payable during breaks/pauses**; fees paid **in advance for future months not refunded** if a student stops; **no refund processing fee**. Refund method for cash payments: TBC (owner: "skip now"). | Shown on `/refund-policy` |

**Draft formula (for Option B, to be confirmed with the owner before coding):**
```
first_month_fee = monthly_fee                 if join_day <= 15
                = monthly_fee / 2             if join_day >= 16
admission_fee   = 0                           if mode is Online
                = 500 × (number of courses joined in person)   # FEE-09: two instruments = two fees
amount_due_first_payment = first_month_fee + admission_fee
```

---

## 7. Public Website – Functional Requirements

### 7.1 Global elements (all public pages)
| ID | Requirement |
|---|---|
| FR-P01 | **Header:** logo (uploaded image, or a round initial-letter placeholder), institute name, tagline, menu (Home, Courses, Achievements, Events, Gallery, Contact), and a Call button showing the phone number (hidden on narrow screens). The current page is highlighted. |
| FR-P02 | **Mobile menu:** below 900 px wide the menu collapses into a ☰ button. |
| FR-P03 | **Floating WhatsApp button** (bottom-right) on every page, on phones and computers; opens `https://wa.me/{number}` (number auto-formatted with country code 91) with the ready-made message **"I want to know more about your course."** (editable in Settings). On phones it opens the WhatsApp app; on computers WhatsApp Desktop or WhatsApp Web. |
| FR-P04 | **Footer:** name, address, page links, phone, WhatsApp, Instagram, visiting days and hours, a small "Find Us" Google Map with a Get Directions button, © year (updated automatically). |
| FR-P05 | All contact data comes from **Website Settings** (no hard-coded phone or address in page content). |
| FR-P06 | Each page has its own title and meta description for search engines. The site carries structured data (`MusicSchool` + `LocalBusiness`) with name, phone, address, geo location and Instagram. |
| FR-P07 | Friendly error pages for 404 (not found), 413 (photo too large) and 500 (server error), with the phone number. |

### 7.2 Home (`/`)
| ID | Requirement |
|---|---|
| FR-H01 | Hero: small heading, main title and welcome text (all editable), **WhatsApp Us** and **Explore Courses** buttons, and the main photo (or a placeholder prompting the owner to upload one). |
| FR-H02 | Gold strip: "Visit us {days}, {hours}" + visit note. |
| FR-H03 | Achievements section: up to 3 (BR-40), with a "See all achievements" button. Hidden when there are none. |
| FR-H04 | Courses grid: every published course with photo or icon, tags, "From ₹X / month" (if a price is set) and a "View details" link to its section on the Courses page. |
| FR-H05 | Online classes banner + "Contact us for online fees" WhatsApp button. |
| FR-H06 | Upcoming events (up to 3, BR-31), shown only if any exist. |
| FR-H07 | "Why Mewije?" block: 3 Specialist Teachers, Exam Preparation, All Ages Welcome, Online Classes. |
| FR-H08 | Instagram section: placeholder tiles + "Follow @handle" button (live feed in the future). |
| FR-H09 | Closing call-to-action: WhatsApp + "Send an Enquiry" (links to the Contact form). |

### 7.3 Courses (`/courses`)
| ID | Requirement |
|---|---|
| FR-C01 | One section per published course, ordered by position, with anchor `#{slug}` (e.g. `#violin`). |
| FR-C02 | Each section shows: photo or icon, name, description, and a fact list (Levels/styles, Grade exams, Class, At the institute, Online). **Empty facts are not shown.** |
| FR-C03 | "From ₹X / month" (hidden if no price) and an "Ask about {course}" WhatsApp button with the pre-filled message "I want to know more about your {course} course." |
| FR-C04 | Price note under the list (editable). |
| FR-C05 | Online classes section (`#online`). |
| FR-C06 | "How to Join" in 3 steps: Call/WhatsApp/enquire → Visit (days, hours, no appointment) → Fill in admission form and start the following week. |

### 7.4 Achievements (`/achievements`)
| ID | Requirement |
|---|---|
| FR-A01 | All published achievements: icon, title, description, optional photo, and the TBC label if a note is set. |
| FR-A02 | An "About the Grade Exams" block explaining ABRSM (Keyboard & Piano) and RSL/Rockschool (Keyboard & Piano, Violin). |
| FR-A03 | Call-to-action: "Your child could be next" + WhatsApp + View Courses. |

### 7.5 Events (`/events`)
| ID | Requirement |
|---|---|
| FR-E01 | "Upcoming Events" (date ascending) and "Past Events" (date descending) per BR-30. |
| FR-E02 | Each event card: cover photo or icon, date badge, title, venue, description. |
| FR-E03 | If there are no upcoming events, show a friendly message linking to Instagram. |

### 7.6 Gallery (`/gallery`)
| ID | Requirement |
|---|---|
| FR-G01 | Grid of published photos, newest first, with captions. |
| FR-G02 | Category filter buttons (All, Institute, Classes, Performances, Events), shown only for categories that have photos and only if there is more than one. |
| FR-G03 | Clicking or pressing Enter on a photo opens a larger preview (lightbox), which closes with ×, Escape or a click outside. |
| FR-G04 | Empty state: "Photos are coming soon" + Instagram link. |

### 7.7 Contact & Enquiry (`/contact`)
| ID | Requirement |
|---|---|
| FR-K01 | Contact card: address, phone (tap to call), days and hours, and **Call Now**, **WhatsApp** and **Get Directions** buttons (Google Maps directions to the saved coordinates). |
| FR-K02 | Embedded Google Map at the saved coordinates (Settings → map latitude/longitude) with a marker, zoom and drag, full screen, plus "Open larger map" and "Get Directions" under the map. Fully responsive (4:3 on larger screens, square on phones). Uses a coordinates-based embed, never another business's map pin. No API key needed. |
| FR-K03 | **Enquiry form** (`#enquiry`) with the fields below. |
| FR-K04 | Server-side validation; on error, show a banner "Please check the highlighted fields" plus a message under each faulty field; entered values are kept. |
| FR-K05 | On success: save the enquiry (status New) and redirect to `/thank-you`. |
| FR-K06 | Spam protection: a hidden "website" field. If it is filled, pretend success and save nothing. |
| FR-K07 | "Good to Know" info cards: finding us, online students, Instagram. |

**Enquiry form fields** (approved by the owner on 5 Dec 2026, plus consent from the original requirements):

| Field | Required | Validation / options |
|---|---|---|
| Student's name | ✅ | max 120 characters |
| Student's age | ✅ | whole number, 2–100 |
| Parent's name (for children) | – | max 120 |
| Phone / WhatsApp number | ✅ | 8–20 characters: digits, spaces, dashes, optional leading + |
| Email | – | valid email if given |
| Course interested in | ✅ | published courses + "Not sure yet / other" |
| Online or at the institute? | ✅ | "At the institute" / "Online" |
| Country / city (for online students) | – | max 160 |
| Message | – | max 2,000 |
| Consent (privacy notice + terms) | ✅ | compulsory checkbox: "I have read and agree to the **Privacy Policy** and the **Terms & Conditions** (both linked), and I agree that Mewije Music Academy may use these details to reply to this enquiry. If the student is under 18, I am their parent or guardian." (DPDP Act: notice before consent; parent/guardian declaration for children) |

### 7.8 Thank-you (`/thank-you`)
| ID | Requirement |
|---|---|
| FR-T01 | Confirmation message + **"Also send on WhatsApp"** button with "Hello, I have just sent an enquiry on your website about {course} classes." (no personal details, BR-25) + Back to Home. |

### 7.9 Legal pages (`/privacy-policy`, `/terms`)
| ID | Requirement |
|---|---|
| FR-L01 | **Privacy Policy** aligned with the **Digital Personal Data Protection Act, 2023** and DPDP Rules, 2025: Data Fiduciary identity and contact; itemised personal data and purpose (enquiry form); consent and how to withdraw it; children (under 18) and parent/guardian consent, no tracking or targeted ads; who can see the data (owner only, hosting provider as processor, WhatsApp, legal requests); third-party services (Google Maps, Google Fonts, WhatsApp/Instagram links); essential cookies only; retention; security measures and breach notification; rights (information, correction, erasure, withdrawal, grievance, nomination); grievance route and the Data Protection Board of India; changes. |
| FR-L02 | **Terms & Conditions** (Indian law): acceptance; website information and "starting from" prices; online fees on request; enquiry ≠ admission (admission form + fees at the institute); classes and online platforms (Google Meet/Zoom, IST); exam boards independent, no guaranteed results; photos of children only with written permission; acceptable use (IT Act, 2000); intellectual property; third-party links; limitation of liability without affecting Consumer Protection Act, 2019 rights; privacy link; changes; Indian law and courts; contact. |
| FR-L03 | Contact details on both pages come from Settings. "Last updated" date and a **"Draft for review"** notice are controlled by `LEGAL_UPDATED` / `LEGAL_IS_DRAFT` in `app/public/routes.py`. Undecided items are shown as highlighted **TBC**. |
| FR-L04 | Footer of every page links to the **three legal documents** (Privacy Policy, Terms & Conditions, Refund & Cancellation Policy) and the **Request data deletion** page; the documents are in `sitemap.xml`; the compulsory enquiry consent box links the Privacy Policy and Terms. |
| FR-L07 | **Refund & Cancellation Policy** (`/refund-policy`, draft): scope; what fees cover; refunds (admission fee not refundable; month in progress not refunded; advance fees for future months not refunded; duplicate/mistaken charges refunded; no processing fee); missed classes → make-up class; tell us before stopping; classes cancelled by us → substitute class; fee still payable during breaks; cash refund method **TBC**; how to ask; refunds to the original payment method via Razorpay (usually a few working days); failed/pending online payments; Consumer Protection Act, 2019 rights kept. Required by Razorpay before live payments. |
| FR-L08 | **Request data deletion** (`/delete-my-data`, DPDP right to erasure; the site has no user accounts): phone (required), name and message (optional), "this is my or my child's data" tick (required), CSRF, spam trap; the same "Request received" answer whether or not data exists. Admin **🛡️ Data Requests** (badge for new ones): shows enquiries and payment links for that phone number (matched in WhatsApp format); the owner confirms by phone/WhatsApp, ticks "I have confirmed…", then **Delete their data** deletes the enquiries and unpaid payment links; **paid payment records are kept** for accounts; the request keeps only phone, name, dates and outcome. **Reject** with a reason deletes nothing. Handled requests cannot be changed. |
| FR-L05 | **Whenever personal-data handling changes** (new form fields, email alerts, online payments, analytics, hosting provider), the Privacy Policy and `LEGAL_UPDATED` must be updated in the same change. |
| FR-L06 | The drafts are **not legal advice**: the owner must approve them and should have an Indian advocate review them before go-live; then set `LEGAL_IS_DRAFT = False`. |

---

## 8. Admin Panel – Functional Requirements

### 8.1 Access and security
| ID | Requirement |
|---|---|
| FR-AD01 | The admin area lives at `/admin`. Every admin page except Login redirects to Login if the user is not logged in. |
| FR-AD02 | **No public sign-up.** The first admin account is created either (a) on the **local practice copy** through the browser page `/admin/first-time-setup` (works only when no admin exists, the request comes from this computer, and no `DATABASE_URL` is set; it switches off for good once a login exists), or (b) on any copy, including live, from the command line: `flask --app run create-admin`. The password must be ≥10 characters and is entered twice. |
| FR-AD03 | Forgotten password: `flask --app run reset-password` (command line). |
| FR-AD04 | **Lockout:** 5 failed logins from one IP within 15 minutes block login for 15 minutes ("Too many wrong attempts…"). A successful login clears the counter. |
| FR-AD05 | After login, redirect to the requested page only if it is a safe local path; otherwise go to the Dashboard. |
| FR-AD06 | Logout is a protected POST button; the session is cleared. |
| FR-AD07 | Change Password screen: current password + new (≥10 characters) + confirm. |
| FR-AD08 | Admin pages carry `noindex, nofollow`. |
| FR-AD09 | Every form and delete button is protected against forged requests (CSRF). Every delete asks "Delete …? This cannot be undone." |

### 8.2 Layout
Sidebar menu (on mobile, a ☰ Menu top bar): 🏠 Dashboard · 📩 Enquiries (gold badge = number of New) · 🎹 Courses · 🏆 Achievements · 📅 Events · 🖼️ Photos · ⚙️ Website Settings · 🌐 View Website ↗ · 🔑 Change Password · 🚪 Log out. Success and error messages appear at the top of the page.

### 8.3 Dashboard
| ID | Requirement |
|---|---|
| FR-D01 | Summary cards (each clickable): New enquiries (highlighted if > 0), Enquiries this month (IST), Total enquiries, Admitted, Courses on website, Upcoming events, Photos in gallery, Achievements still TBC (highlighted if > 0). |
| FR-D02 | Latest 5 enquiries (date, student + age, course, phone, status). |
| FR-D03 | Quick actions: + Add Event, + Add Achievement, + Add Photo, Change course prices. |

### 8.4 Enquiries
| ID | Requirement |
|---|---|
| FR-EN01 | Status tabs with counts: All, New, Contacted, Admitted, Closed. |
| FR-EN02 | Filters: search (student name, parent name, phone), course, status, from date, to date (dates in **IST**), Clear. |
| FR-EN03 | Table: date and time (IST), student (age), parent, phone (tap to call), course, mode, status badge; newest first; result count. |
| FR-EN04 | Detail screen: all fields, received date and time (IST), **Call** and **WhatsApp** buttons (WhatsApp pre-filled: "Hello {parent}, thank you for your enquiry about {course} classes at {institute}."), duplicate-phone warning (BR-22). |
| FR-EN05 | Follow-up form: status dropdown + private notes → Save → "Enquiry saved." |
| FR-EN06 | Delete with confirmation; help text recommends Closed for real enquiries. |

### 8.5 Courses
| ID | Requirement |
|---|---|
| FR-CO01 | List: position, name, tags, starting price (or "Not shown"), Shown/Hidden, Edit, Delete. |
| FR-CO02 | Add/Edit fields: Course name*, Starting price per month (empty = hidden), Short labels (comma-separated), Description, Levels/styles, Grade exams, Class details, At the institute, Online, Picture symbol (music note/dancer), Photo (upload/replace/remove), Position, Show on website. |
| FR-CO03 | The web address part (slug) is generated from the name on creation and made unique (e.g. `carnatic-vocal`, `carnatic-vocal-2`); it does not change on rename. |
| FR-CO04 | Delete removes the photo file and keeps enquiries (BR-23). |

### 8.6 Achievements
| ID | Requirement |
|---|---|
| FR-AC01 | List: position, title, TBC note (warning pill), where shown (Hidden / Achievements page / Home page). |
| FR-AC02 | Add/Edit fields: Title*, Description (with a privacy reminder), Still-to-confirm note, Symbol (star/award/certificate), Position, Photo, Also show on Home page, Show on website. |

### 8.7 Events
| ID | Requirement |
|---|---|
| FR-EV01 | List: date, title, venue, status (Hidden / Upcoming / Past). |
| FR-EV02 | Add/Edit fields: Event name*, Date, Venue, Description, Photo, Show on website. |

### 8.8 Photos (Gallery)
| ID | Requirement |
|---|---|
| FR-PH01 | Upload form: Photo*, Caption, Category (Institute, Classes, Performances, Events), **permission checkbox*** (BR-04), Show on website. |
| FR-PH02 | Photo cards: caption, category and shown/hidden editable in place (Save); Delete (removes the file). |

### 8.9 Website Settings
| ID | Requirement |
|---|---|
| FR-S01 | Photos: upload, replace or remove the **logo** and the **main Home photo**. |
| FR-S02 | Text settings grouped as Institute, Contact details, Address/opening hours/map, Google Business Profile and Home page text (see §11); one Save for all. Open days are tick boxes; opening and closing times are time pickers. |
| FR-S04 | Settings are checked before saving (6-digit PIN, valid times, at least one open day, numeric map location, Google links must be real Google links, name/phone/address not empty). If anything is wrong, **nothing** is saved and the box is marked in red with a plain message. |
| FR-S03 | Values are stored as plain text and **always escaped** on the website (no HTML can be injected). |

### 8.10 Photo upload rules (all upload points)
| ID | Requirement |
|---|---|
| FR-UP01 | Allowed: JPG, JPEG, PNG, WEBP. Maximum 10 MB per request. |
| FR-UP02 | The file must open as a real image, or it is rejected with "This file is not a valid photo." |
| FR-UP03 | Auto-rotated, resized to a maximum of 1600 px, re-saved (JPEG quality 85, or PNG if transparent). **Hidden details such as GPS location are removed.** |
| FR-UP04 | Saved with random names under `static/uploads/{courses|achievements|events|gallery|site}/`. A replaced or deleted record's old file is removed. |
| FR-UP05 | If the upload fails, nothing else on that record is changed or deleted. |

---

## 9. Key Workflows

### 9.1 Enquiry to admission (to-be)
```
Parent finds site (Google / Maps / Instagram / word of mouth)
   ├─► taps WhatsApp or Call ───────────────► owner replies directly (outside the system)
   └─► fills enquiry form ─► saved as NEW ─► thank-you page ─► (optional) "Also send on WhatsApp"
                                   │
Owner opens admin: Dashboard shows "New enquiries: N"
   ─► opens enquiry ─► Call / WhatsApp ─► status CONTACTED + note ("Visiting Saturday")
   ─► parent visits institute (Mon–Sat 9:30–6:30) ─► paper admission form + cash admission fee
   ─► status ADMITTED   (or CLOSED if not joining)
   ─► student starts the following week
```

### 9.2 Enquiry status model
```
NEW ──► CONTACTED ──► ADMITTED
  │          │
  └──────────┴──────► CLOSED        (owner may set any status at any time)
```

### 9.3 Content update (example: price change)
Admin → Courses → Edit "Violin" → Starting price 500 → 600 → Save → "'Violin' saved." → the website shows "From ₹600 / month" immediately.

### 9.4 Confirming an achievement
Admin → Achievements → Edit → correct the wording → empty "Still to confirm" → Save → the yellow label disappears from the website and the dashboard TBC count drops.

### 9.5 Adding a photo
Admin → Photos → choose file → caption → category → tick permission → Upload → resized and stripped of location data → appears in the Gallery (if shown).

### 9.6 Forgotten password
VS Code Terminal → `.\.venv\Scripts\flask.exe --app run reset-password` → username → new password twice.

---

## 10. Data Model

All tables have an integer primary key unless noted. Timestamps are stored in **UTC** and displayed in **IST (UTC+5:30)**.

| Table | Fields |
|---|---|
| `admins` | id, username (unique), password_hash, created_at, updated_at |
| `login_attempts` | id, ip (indexed), attempted_at (indexed) |
| `settings` | **key** (PK), value (text) |
| `courses` | id, title, slug (unique), icon (note/dance), tags, description, levels, exams, class_info, institute_timing, online_info, price_from (int, nullable), image_filename, sort_order, is_published, created_at, updated_at |
| `achievements` | id, title, description, icon (star/award/cert), pending_note, image_filename, show_on_home, sort_order, is_published, created_at, updated_at |
| `events` | id, title, event_date (date, nullable, indexed), venue, description, cover_image, is_published, created_at, updated_at |
| `gallery_items` | id, image_filename, caption, category, is_published, created_at |
| `enquiries` | id, student_name, student_age, parent_name, phone (indexed), email, course_id (FK → courses, **ON DELETE SET NULL**), course_name (text copy), mode, location, message, consent, status (indexed: New/Contacted/Admitted/Closed), admin_notes, created_at, updated_at |

**Starting content** (`flask setup`): the 4 courses and 3 achievements above, with the owner-approved wording and TBC notes.

---

## 11. Editable Website Settings

| Group | Key | Default |
|---|---|---|
| Institute | institution_name | Mewije Music Academy |
| | tagline | Music & Dance · Viyyur, Thrissur |
| Contact | phone_display | +91 90741 81913 |
| | phone_dial | +919074181913 |
| | whatsapp_number | 919074181913 |
| | instagram_handle | mewije_musicacademy |
| Address, hours, map (also given to Google) | address_line1 / address_line2 | Chelappaden Memorial Building, Shornur Road / Near Companypadi Stop, P.O. Viyyur |
| | address_city / address_pin / address_state | Thrissur / 680010 / Kerala |
| | open_days (ticks) / opens / closes | Mon–Sat / 09:30 / 18:30 |
| | map_lat / map_lng | 10.552312 / 76.214304 |
| Google Business Profile | google_business_url / google_review_url | empty until the owner's profile is verified |
| *Derived (not edited)* | address, visiting_days, visiting_hours | Built from the parts above, so the website and Google always show identical details (e.g. "Monday – Saturday", "9:30 AM – 6:30 PM") |
| Home text | hero_eyebrow, hero_title, hero_text, visit_note, online_title, online_text, courses_intro, price_note, whatsapp_greeting | As approved in the 5 Dec 2026 design |
| Images | logo_image, hero_image | empty (placeholders shown) |

---

## 12. Integrations

| Integration | V1.1 behaviour | Future |
|---|---|---|
| **WhatsApp** | Free click-to-chat links (`https://wa.me/{number}?text=…`), URL-encoded, no personal data in public links | WhatsApp Business app auto-reply (owner's phone; free). Paid Business API only if approved. |
| **Phone** | `tel:` links | – |
| **Google Maps** | Embedded map + "Get Directions" link from the saved coordinates | – |
| **Google Business Profile** | Created and verified **by the owner** (guide: `docs/GOOGLE_BUSINESS_PROFILE_GUIDE.md`). The owner pastes the profile link and review link into Settings → the website shows "See us on Google" / "Review us on Google" and adds the profile to its structured data (`sameAs`, `hasMap`). No Google API or key is used. | Google Search Console after go-live (submit `sitemap.xml`) |
| **Instagram** | Profile links + placeholder tiles | Live feed via a widget service (needs a Business/Creator account) or selected embedded posts |
| **Email** | Not used | SMTP alert to the owner's Gmail on each new enquiry. Saving the enquiry must still work if email fails. |
| **Razorpay** | Not used | Only with Option B, after the payment rules are confirmed; test mode first; server-side signature verification; never store card data |

---

## 13. Non-Functional Requirements

| Area | Requirement |
|---|---|
| **Responsive** | Works on phones (≥320 px), tablets and desktops; breakpoints at 1100, 900 and 560 px. Most visitors use mobile. |
| **Usability** | Plain business language ("Save", "Add Event", "Starting price"); empty fields are hidden publicly; confirmations on delete; success messages after save. |
| **Accessibility** | Skip-to-content link; labels on every input; `aria-invalid` on errors; keyboard-usable menu, gallery and lightbox; visible focus outline; alt text on photos; readable contrast. |
| **Performance** | Photos resized to ≤1600 px; lazy loading for below-the-fold images; minimal JavaScript; no front-end framework. |
| **Security** | Hashed passwords (Werkzeug); CSRF on all forms; HttpOnly + SameSite=Lax cookies, Secure cookies on HTTPS (`SESSION_COOKIE_SECURE=true`); 8-hour session lifetime; login lockout; safe redirects; security headers (`X-Content-Type-Options`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`); upload validation; auto-escaped output; secrets only in `.env` (never in Git). |
| **Privacy** | Collect only the approved enquiry fields; consent checkbox; enquiries visible only to the admin; photo location data removed; child-photo permission rule (BR-04). |
| **Reliability** | Valid enquiries are saved before anything else happens; friendly error pages; future email failures must not block saving. |
| **SEO (local)** | Unique page titles and descriptions mentioning Viyyur/Thrissur; semantic headings; descriptive URLs; **MusicSchool + LocalBusiness structured data** on every page (name, full postal address in parts, phone, geo coordinates, opening hours, map link, area served, Instagram/Google profile, logo/photo when uploaded); identical name/address/phone/hours on every page (footer uses `<address>`); canonical URL, Open Graph (incl. `en_IN`, site name, image) and geo meta tags; `/sitemap.xml` (6 public pages) and `/robots.txt` (blocks `/admin`, points to the sitemap), both using the real domain automatically; thank-you page `noindex`; admin panel `noindex` (meta + `X-Robots-Tag`). Never a "closed on Sunday" or other assumed fact in the data. |
| **Compatibility** | Current Chrome, Edge, Safari and Firefox, including mobile. |
| **Maintainability** | Flask blueprints (public/admin); reusable Jinja layouts and macros; one stylesheet per area; automated tests. |
| **Backup** | Monthly backup of the database and `static/uploads` (see §15). |

---

## 14. Technology and Architecture

| Layer | Choice |
|---|---|
| Language | Python 3.12 |
| Web framework | Flask 3.1 (blueprints `public` and `admin`) |
| Database access | Flask-SQLAlchemy 3.1 / SQLAlchemy 2.0 |
| Database | **SQLite** on the local computer (`instance/mewije.db`); **MySQL** in production via `DATABASE_URL=mysql+pymysql://…` |
| Authentication | Flask-Login + Werkzeug password hashing |
| Forms / CSRF | Flask-WTF / WTForms 3.2 |
| Images | Pillow |
| Front end | Server-rendered Jinja templates, hand-written CSS (Purple & Gold), small vanilla JS; Google Fonts (Playfair Display, Poppins) |
| Tests | pytest (24 tests) |
| Config | `.env` via python-dotenv (`SECRET_KEY`, `DATABASE_URL`, `SESSION_COOKIE_SECURE`) |

```
webdesignai/
├── run.py                    # starts the app
├── requirements.txt
├── .env / .env.example       # secrets (never commit .env)
├── app/
│   ├── __init__.py           # create_app, filters, error pages, CLI: setup / create-admin / reset-password
│   ├── config.py             # Config, TestConfig
│   ├── extensions.py         # db, login_manager, csrf
│   ├── models.py             # tables (§10)
│   ├── forms.py              # all forms + validation
│   ├── utils.py              # settings, WhatsApp helpers, IST, image saving
│   ├── seed.py               # starting content
│   ├── public/routes.py      # public pages + enquiry
│   ├── admin/routes.py       # admin panel
│   ├── templates/public/…    # public pages
│   ├── templates/admin/…     # admin screens
│   └── static/ (css, js, images, uploads/)
├── instance/mewije.db        # local database (not in Git)
├── tests/                    # pytest suite
├── website/                  # V1.0 static site – superseded, reference only
└── docs/                     # requirements, notes, PRD, admin guide
```

---

## 15. Deployment, Operations and Backup

### 15.1 Hosting requirements
- Supports **Python 3.10+ web apps (WSGI)** and **MySQL**, with **free HTTPS (SSL)**. Approximate cost: ₹3,000–8,000 per year.
- A domain name (e.g. `.com` or `.in`): approximately ₹500–1,000 per year.
- Writable persistent storage for `app/static/uploads/`.

### 15.2 Go-live steps
1. The owner buys the domain and hosting; the developer receives access through a secure channel (never in chat).
2. Create the MySQL database. Set `.env` on the server: a new `SECRET_KEY`, `DATABASE_URL`, `SESSION_COOKIE_SECURE=true`, and `BEHIND_PROXY=true` if the host uses a proxy (so canonical links, the sitemap and Google data use `https://` and the real domain).
3. Install `requirements.txt`; run `flask --app run setup`; the owner runs `create-admin` on the server.
4. Configure WSGI (`run:app`); serve `/static` efficiently; force HTTPS. If behind a proxy, `BEHIND_PROXY=true` enables `ProxyFix` so the login lockout sees real IPs. Confirm `/admin/first-time-setup` returns 404 on the live site.
5. Check `https://<domain>/sitemap.xml` and `/robots.txt` show the real domain; test the home page in Google's Rich Results Test; add the site to Google Search Console and submit the sitemap.
6. Remove all TBC labels or confirm them; add the logo and photos.
7. Link the website in the Google Business Profile and the Instagram bio.
8. Final test on a real phone (see §16).

### 15.3 Backup and restore
| What | How often | How |
|---|---|---|
| Database | Monthly (weekly once busy) | Local: copy `instance/mewije.db`. Live: hosting MySQL backup / `mysqldump`. |
| Photos | Monthly | Copy `app/static/uploads/` |
| Restore | When needed | Put the files back / import the dump; restart the app |

### 15.4 Running locally (owner)
`Terminal → New Terminal` → `.\.venv\Scripts\python.exe run.py` → website at http://127.0.0.1:5000, admin at http://127.0.0.1:5000/admin. Stop with Ctrl + C. Full guide: `docs/ADMIN_GUIDE.md`.

---

## 16. Testing and Acceptance Criteria

### 16.1 Automated tests (`.venv\Scripts\python.exe -m pytest`) – 24 passing as of 8 Dec 2026
| Area | Tests |
|---|---|
| Public | All 6 pages load; no teacher names on any page; prices and WhatsApp link present; hidden course not shown; 404 page |
| Enquiry | Valid enquiry saved, visible to admin, WhatsApp number formatted; thank-you page has no personal data; invalid input rejected with messages; spam trap; status and notes update and filter |
| Security | Admin pages require login; wrong-password lockout after 5; unsafe `next` redirect blocked; logout; change password |
| Content | Change course price; add course with photo (resized); delete course keeps enquiries; add achievement; events upcoming/past split; gallery requires permission; upload and hide photo; fake or non-image files rejected; settings update; HTML in settings escaped |

### 16.2 Owner acceptance checklist (before go-live)
- [ ] All public pages look right on the owner's phone and on a computer
- [ ] A test enquiry arrives in the admin panel; status, notes and delete work
- [ ] The owner changes a price and sees it on the website
- [ ] The owner adds an event, an achievement and a photo
- [ ] Logo and main photo uploaded
- [ ] All TBC labels resolved
- [ ] WhatsApp, Call and Get Directions work from a phone
- [ ] Owner can log in, log out and change the password

---

## 17. Content Inventory and Pending Owner Inputs

| # | Item | Status |
|---|---|---|
| 1 | Logo file (original, or the Instagram picture) | ⏳ Pending |
| 2 | Safe photos: building, classrooms, instruments, stage shots without recognisable children | ⏳ Pending |
| 3 | Grade exam success: approximate number of students and grades | ⏳ TBC |
| 4 | High Achiever Award – South India: organisation, year, recipient | ⏳ TBC |
| 5 | Kalolsavam "since 2006": what it refers to | ⏳ TBC |
| 6 | Guitar exam board | ⏳ TBC |
| 7 | Instagram account type (Business/Creator) for a live feed | ⏳ TBC |
| 8 | Gmail account for the institute | ⏳ Planned |
| 9 | Google Business Profile | ⏳ Owner to create and verify (guide: `docs/GOOGLE_BUSINESS_PROFILE_GUIDE.md`), then paste the profile + review links into Settings. Website side ready. |
| 9a | Sunday: open or closed? (needed for Google hours) | ⏳ TBC (not assumed) |
| 9b | Legal pages: owner approval + review by an Indian advocate | ⏳ Pending (drafts at `/privacy-policy`, `/terms`) |
| 9c | How long to keep enquiries that do not lead to admission (Privacy Policy §8) | ⏳ TBC (suggested: 12 months after last contact) |
| 9d | Refund rules | ✅ Answered 11 Dec 2026 (FEE-10). Still TBC: fee payment dates, refund method for cash payments |
| 9e | Courts for disputes (Terms §13) | ⏳ TBC (suggested: Thrissur, Kerala) |
| 9f | Email address to show for privacy requests | ⏳ TBC |
| 10 | Domain + hosting | ⏳ When ready to go live |
| 11 | Parental photo permission line added to the paper admission form | 💡 Suggested |
| 12 | Map location | ✅ 10.552312, 76.214304 |
| 13 | Colours (Purple & Gold), name, contact details, prices | ✅ Confirmed |

---

## 18. Roadmap and Future Phases

| Phase | Feature | Notes / prerequisites |
|---|---|---|
| **Now** | Owner review of V1.1 → content entry → Gmail + Google Business Profile → go-live | §15, §17 |
| Soon | **Email alert** on new enquiry | Needs Gmail + app password set in `.env` on the server |
| Soon | **Live Instagram feed** | Business/Creator account |
| Soon | WhatsApp Business app auto-reply | Free, set up on the owner's phone |
| **Phase 9A – done 11 Dec 2026** | **Student register** (admin only): students, courses per student, Active/Left. No fees. See §18.2 | Owner said "go ahead with phase 9" |
| **Phase 9B part 1 – done 11 Dec 2026** | **Fee record book**: record fees received (cash/UPI/bank), receipts, "not paid yet this month" list. The owner types every amount. See §18.3 | No fee calculation, so owner rule 6 is respected |
| **Phase 9B part 2 – done 11 Dec 2026** | **Suggested amounts** from the owner's fee rates (§18.4). Phase 9 complete | Owner said "yes" to five worked examples |
| Later | Reports: monthly enquiries, admissions by course, fee collection | Depends on Option B |
| **Phase 10** | **Online payments (Razorpay)**: see §18.1 | Added to the plan 8 Dec 2026; not started |
| Optional | Attendance, progress and exam records; parent view | Not discussed; needs a discovery interview |
| Optional | Malayalam version | Owner chose English only |

### 18.2 Phase 9A – Student register — **built 11 Dec 2026**
Admin-only list of students. Nothing about students is shown on the public website.

| ID | Requirement |
|---|---|
| FR-ST01 | Admin "🎓 Students" section: list with search (name, parent, phone), status filter (Active / Left / All, default Active) and course filter |
| FR-ST02 | Student fields: name, date of birth (optional, shows age), parent/guardian, phone, email, country/city, joined on, status, left on, written photo permission on file (yes/no), private notes. Dates cannot be in the future; "Left" needs a leaving date not before the joining date |
| FR-ST03 | A student can take several courses ("enrolments"): course, at the institute / online, Group / Individual, Beginner / Advanced, start date, end date. Courses can be finished or added; removing one is for mistakes only |
| FR-ST04 | Marking a student "Left" ends their running courses on the leaving date |
| FR-ST05 | "Add as student" on an enquiry fills the form from the enquiry, links them, and marks the enquiry Admitted |
| FR-ST06 | Deleting a course keeps enrolments (course name kept); deleting an enquiry keeps the student; deleting a student deletes their course history |
| FR-ST07 | Data deletion requests list matching student records (by phone) for the owner to decide; the automatic deletion does not remove student records |
| FR-ST08 | No fee amounts, dues or calculations (Phase 9B) |
| FR-ST09 | Dashboard shows the number of active students; Privacy Policy describes student records (retention after leaving: TBC) |

### 18.3 Phase 9B part 1 – Fee record book — **built 11 Dec 2026**
The owner **types every amount**. Nothing is calculated (owner rule 6). Admin only.

| ID | Requirement |
|---|---|
| FR-FE01 | "Record payment" on a student: what it is for (Monthly fee / Admission fee / Other), course (one of the student's courses), month (monthly fee only, required), amount typed by the owner (₹1–₹1,00,000), paid by (Cash / UPI / Bank transfer / Other), date received (not in the future), optional reference and private notes |
| FR-FE02 | Each payment gets a receipt number `YYYY-0001` (per year of the payment date). The receipt page can be printed / saved as PDF and sent on WhatsApp |
| FR-FE03 | Recording a second monthly fee for the same course and month asks for confirmation |
| FR-FE04 | Receipts are never deleted; a mistake is **cancelled** with a reason, stays visible (crossed out) and is left out of totals |
| FR-FE05 | "🧾 Fees" → **Received**: payments by month with totals per method; **Not paid yet**: courses running in the month with no monthly fee recorded (who, never how much), with Record payment and a polite WhatsApp reminder |
| FR-FE06 | Deleting a student or a course keeps fee receipts (the name on the receipt is kept); data deletion requests show the number of receipts kept |
| FR-FE07 | Dashboard shows fees recorded this month; Privacy Policy lists fee records |
| FR-FE08 | Part 2 (built 11 Dec 2026, after the owner said "yes" to five worked examples): suggested amounts, see §18.4 |

### 18.4 Phase 9B part 2 – Suggested fee amounts — **built 11 Dec 2026**
| ID | Requirement |
|---|---|
| FR-FS01 | Fees → **Fee rates**: owner edits the monthly Group / Individual fee per course, the admission fee, and the per-class online fees (inside / outside India). Whole rupees; empty = no fee. Starting values = the owner's confirmed table. Never shown on the public website |
| FR-FS02 | Enrolment "Where" is **At the institute / Online (India) / Online (outside India)** (online fee depends on it) |
| FR-FS03 | Record payment shows a **suggestion** with the reason, and a "Use ₹…" button; the amount box is never filled in automatically |
| FR-FS04 | Rules: admission ₹500 per course at the institute, none online; monthly fee by course + Group/Individual (Beginner = Advanced); first month half if joined on the 16th or later; online = classes × per-class rate; no late fee or discount |
| FR-FS05 | "Not paid yet" shows the usual fee for each course |
| FR-FS06 | Tests cover the owner's worked examples: ₹1,200 · ₹1,100 · ₹2,300 · online 4 classes ₹4,000 (outside India) · ₹2,000 (India) |
| FR-FS07 | **Online classes (owner chose "b", 11 Dec 2026):** payment type **"Online classes (4)"** (online courses only; suggestion = 4 × per-class fee; receipt says "classes 5 to 8" etc.). The owner taps **✓ Class done** after each online class (student page, or Fees → **Online classes** with a date). Balance = 4 × payments − classes done. When nothing is left, the student appears in Not paid yet → "Online students: next 4 classes to pay" with a WhatsApp reminder. "Undo last class" for mistakes. Online courses are left out of the monthly list |

### 18.1 Phase 10 – Online payments (Razorpay) — **started 11 Dec 2026, TEST MODE ONLY**
**Prerequisites for LIVE payments (not done):** website live (Phase 8); fee rules confirmed (FEE-05, FEE-07 and FEE-09 open); Refund & Cancellation policy; owner's explicit approval to switch to live keys. Ideally Option B (student and fee tracking) so payments link to students and dues.

**Built (test mode, 11 Dec 2026, on the owner's request):**

| ID | Requirement |
|---|---|
| FR-PAY01 | **Test mode only.** Keys from `.env` (`RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`). Payments are enabled only if the key id starts with `rzp_test_`; a live key or a missing key switches payments off with a plain message in the admin panel. There is no setting that enables live mode. Every payment record has `test_mode = True`. |
| FR-PAY02 | **Payment requests** (admin → 💳 Payments): the owner enters payer name, phone, optional email, purpose and **the amount (typed by the owner, ₹1–₹1,00,000)**. No fee calculation (FEE rules stay recorded only). A private link `/pay/<random token>` is created, with Copy, Open and **Send on WhatsApp** buttons. |
| FR-PAY03 | **Order:** when the payer clicks Pay, the server creates one Razorpay order (`INR`, amount **from the database**, receipt `MMA-<id>`, notes contain only the request id, no personal data) and reuses it for retries. The order amount returned by Razorpay must match. |
| FR-PAY04 | **Checkout:** Razorpay Checkout (`checkout.js`) opens with the order id, public key id, purpose and prefilled name/phone/email. The secret key never reaches the browser. |
| FR-PAY05 | **Verification:** the server checks HMAC-SHA256(`order_id|payment_id`, secret) with a constant-time compare **and** that the order id matches the stored one. Only then → status **Paid** (payment id, signature, paid time saved). Otherwise → **Failed** ("could not be verified"), never Paid. |
| FR-PAY06 | **Failure:** Razorpay's `payment.failed` event is reported to the server → status **Failed**, attempts +1, reason saved (shown escaped). The payer can retry. Closing the window changes nothing. |
| FR-PAY07 | **Result page** `/pay/<token>/result`: success with payment reference, or failure with "Try again". Paid links cannot be paid again; a Paid status is never downgraded. |
| FR-PAY08 | **Admin:** list with status filter (Pending, Paid, Failed, Cancelled) and total received; detail with notes, **Check with Razorpay** (reads the order's payments from the API; marks Paid only for a captured payment of the right amount), **Cancel link**, and **Delete** (not allowed for Paid). |
| FR-PAY09 | Payment pages are `noindex` and blocked in `robots.txt`; CSRF on every POST; uses only the Python standard library (no new package). |
| FR-PAY10 | Privacy Policy and Terms describe online payments and Razorpay; Terms show "TEST MODE" and Refunds as TBC. |
| FR-PAY11 | **Pay Fees on the website (owner, 11 Dec 2026; TEST MODE):** "Pay Fees" in the main menu → `/pay-fees`: the parent types the student's name (full or first name) + the phone number on record → sees what can be paid now: this month's fee (or next month's, in advance) for each course at the institute, and the next 4 online classes for online courses (with classes left). One fee per payment; the amount always comes from the fee rates on the server. Admission fees are not offered online. Left students are not found |
| FR-PAY12 | Safety: CSRF, spam trap, 8 failed lookups per IP per 30 minutes (IP kept 1 day), 30-minute session, the chosen fee is recomputed on the server, the child's name is not sent to Razorpay (purpose = course + month) |
| FR-PAY13 | When the payment is verified (or "Check with Razorpay" confirms it), a fee receipt is created once, method "Razorpay (test)", marked TEST MODE and not counted in the dashboard total; online classes are counted as paid. The parent sees the receipt number on the result page; the admin payment page links the student and receipt |

**Not built yet:** webhooks (need the live website address), receipts/invoices, refunds from the admin panel, live mode.

| Step | Who | Requirement |
|---|---|---|
| Confirm fee rules | Owner | Full fee table, overseas currency, admission rule for two instruments |
| Decide payable items | Owner | e.g. admission fee, monthly fee |
| Optional quick start | Owner | Razorpay **Payment Links** created in the Razorpay dashboard and sent on WhatsApp; no website change |
| Razorpay account | Owner | KYC (business PAN, bank account). API keys go into the server `.env` through a secure process, **never in chat** |
| Policy pages | Owner + Claude | Terms, Privacy, Refund/Cancellation and Contact pages on the live site (required by Razorpay for activation) |
| Checkout | Claude | Server creates the Razorpay order with an amount **calculated on the server** (never trusted from the browser); Razorpay Checkout (UPI, cards, net banking) |
| Verification | Claude | Server verifies the payment signature; webhook signature verified if webhooks are used; failed, cancelled and duplicate callbacks handled safely |
| Records | Claude | ✅ test mode: `payment_requests` table (see FR-PAY). Originally planned: `payments` table (order id, payment id, amount, currency, status, verified_at, link to enquiry/student); admin list with filters |
| Receipts | Claude | Receipt for each verified payment |
| Test mode | Owner + Claude | All success, failure and cancel cases in Razorpay test mode |
| Go live | Owner + Claude | Switch to live keys only after tests pass |

**Rules:** never store card numbers, CVV or bank credentials; the secret key never reaches the browser; a payment is "Paid" only after server-side verification. **Cost:** Razorpay charges a per-transaction fee (typically about 2%; confirm at sign-up).

---

## 19. Assumptions, Risks and Open Questions

### 19.1 Assumptions
- A single owner administers everything, with one login.
- Most visitors use mobile phones.
- The current visiting hours, prices and online window stay valid until the owner edits them in the admin panel.

### 19.2 Risks
| Risk | Impact | Mitigation |
|---|---|---|
| Enquiries depend on the owner's single phone | Missed parents | Enquiry form stored in the admin panel; dashboard "New" count; future email alert; WhatsApp Business auto-reply |
| Publishing children's photos without consent | Legal and trust damage | BR-04 permission checkbox; consent line on the admission form |
| Unverified achievement claims | Credibility | BR-05 TBC labels until confirmed |
| Owner forgets the password | Locked out | `reset-password` command; guide in ADMIN_GUIDE.md |
| No backups | Data loss | Monthly backup routine (§15.3) |
| Hosting cost or complexity | Delay in going live | Choose managed Python hosting; developer-guided setup |
| Not on Google Maps | Low discovery | Google Business Profile is a must-have |

### 19.3 Open questions
1. Exact achievement details (items 3–5 in §17).
2. Guitar exam board.
3. Full fee table, overseas currency and billing cycle, and the admission rule for two instruments (needed only for Option B).
4. Instagram account type.
5. Hosting provider and domain name.

---

## 20. Decision Log

| Date | Decision |
|---|---|
| 5 Dec 2026 | Main problem: too few walk-ins → the product's priority is attracting enquiries |
| 5 Dec 2026 | Single user (owner); no staff or teacher roles |
| 5 Dec 2026 | Visits: informal meeting, Mon–Sat 9:30–6:30, no appointment |
| 5 Dec 2026 | All ages for music and dance; dance in person only; online for Keyboard/Piano, Guitar, Violin incl. overseas (9:30 AM–9:30 PM IST) |
| 5 Dec 2026 | Show only "starting from" prices (Keyboard/Piano ₹700, Guitar ₹700, Violin ₹500, Dance ₹600); online = "Contact us" |
| 5 Dec 2026 | Option A: website only, no fee tracking |
| 5 Dec 2026 | English only; Purple & Gold; name "Mewije Music Academy"; **no teacher names on the website** |
| 5 Dec 2026 | No parental photo permission → no recognisable children's photos or names |
| 5 Dec 2026 | Google Business Profile + Gmail included in the plan |
| 5 Dec 2026 | V1.0 static 4-page site approved and built |
| 8 Dec 2026 | **Change Request 1:** admin panel so the owner can self-update; adds enquiry form, Events and Gallery; stack becomes Flask + database (SQLite local / MySQL live) |
| 8 Dec 2026 | Enquiry alerts: admin panel + "Also send on WhatsApp"; email later |
| 8 Dec 2026 | **Phase 10 – Online payments (Razorpay)** added to the plan (not started; after go-live and confirmed fee rules) |
| 9 Dec 2026 | **Version control (Git):** two branches, `Development` (all work) and `production` (live site). A checkpoint commit before each phase. **Never commit or push straight to production; production is only updated by merging Development** (enforced by `.githooks` + Claude deny rules; later GitHub branch protection + Pull Requests) |
| 9 Dec 2026 | WhatsApp enquiry message: "I want to know more about your course." (course buttons name the course; online-fees and enquiry thank-you buttons keep their own message) |
| 9 Dec 2026 | Google Map on the Contact page and in every page's footer, with marker, zoom and Get Directions, at the owner's saved location. The pasted embed code was not used because it pins a different business ("MIT Linux Training Institute") |
| 10 Dec 2026 | **Local SEO + Google Business Profile link-up:** address and opening hours stored in parts (one source for website and Google); full business structured data; sitemap/robots; profile and review links via Settings. The owner creates and verifies the profile; no Google API is used |
| 10 Dec 2026 | **Legal pages (drafts):** Privacy Policy aligned with the DPDP Act 2023 and Terms & Conditions under Indian law, linked in the footer and from the enquiry consent box (which now includes the parent/guardian declaration). Pending owner approval and advocate review; TBC items listed in §17 |
| 11 Dec 2026 | **Razorpay in TEST MODE only** (owner request): owner-created payment links with an owner-typed amount, server-side order, signature verification, Paid/Failed/Cancelled records. Live mode impossible without a code change and the owner's approval; fee rules still not calculated |
| 11 Dec 2026 | **Data deletion + third legal document** (owner said "go ahead" with the recommended options): "Request data deletion" page with owner approval in the admin panel (no user accounts); **Refund & Cancellation Policy** as the third document (refund rules TBC); all linked in the footer |
| 14 Dec 2026 | **Hosting: PythonAnywhere** (Developer plan, Python + MySQL + custom domain). **Domain: bought separately at Hostinger (domain only)**; Hostinger web hosting cannot run Flask. Domain name TBC |
| 11 Dec 2026 | **Parents pay fees on the website** (owner: "a student parent have to pay fees in our website", Razorpay compulsory, TEST MODE). Built as a public Pay Fees page with name + phone lookup (the owner did not choose between A/B; Claude chose this to meet "on our website" directly). FR-PAY11–13 |
| 11 Dec 2026 | **Online fees in advance, 4 classes at a time** (owner; replaces "classes taken that month"); owner chose **(b) "Class done" counting** so the website knows when the next 4 are due. Owner's "b" taken as also confirming the examples (₹2,000 / ₹4,000 before class 1, again after class 4). Refund of unused online classes TBC |
| 11 Dec 2026 | **Worked examples confirmed** (owner replied "yes" to the five examples: ₹1,200 / ₹1,100 / ₹2,300 / ₹4,000 / ₹2,000, in the same reply that approved pushing to GitHub). Suggested fee amounts built (§18.4); the owner always confirms the amount |
| 11 Dec 2026 | **Fee table completed:** beginner and advanced pay the same; Group ₹700/₹700/₹500/₹600 (Keyboard & Piano/Guitar/Violin/Dance), Individual ₹1,200; online inside India ₹500 per class; overseas ₹1,000 per class; no late fee or discount. Automatic amounts still wait for the owner's "yes" to the worked examples |
| 11 Dec 2026 | **Phase 9 split** (owner: "go ahead with phase 9"): **9A student register built now** (admin only, no fees); **9B fees waits** for the full fee table with worked examples (owner rule 6) |
| 11 Dec 2026 | **Fee answers:** Individual Beginner ₹1,200/month for all courses; two instruments = two admission fees; overseas online = rupees, for classes taken that month. **Phase 9B part 1 (fee record book, owner types every amount) built**; automatic amounts wait for the rest of the fee table |
| 11 Dec 2026 | **Refund rules:** admission fee not refundable; no refund for a month in progress; missed classes → make-up class; tell us before stopping; cancelled by us → substitute class; fee still payable during breaks; advance fees not refunded; no refund processing fee (FEE-10) |

---

## 21. Glossary

| Term | Meaning |
|---|---|
| Admin panel | The private part of the website where the owner logs in to manage content and enquiries |
| Enquiry | A message sent by a parent or student through the website form |
| Published / Shown | Visible on the public website. Hidden items are saved but not shown. |
| TBC | To be confirmed by the owner |
| Slug | The short web-address name of a course (e.g. `violin` in `/courses#violin`) |
| ABRSM | Associated Board of the Royal Schools of Music (UK) – graded music exams |
| RSL | RSL Awards / Rockschool (UK) – graded contemporary music exams |
| Kalolsavam | Kerala State School Arts Festival |
| Google Business Profile | Free Google listing that puts the institute on Google Maps |
| Option B | Future student and fee management module |
| IST | Indian Standard Time (UTC+5:30) |
| CSRF | A security check that stops other websites submitting forms on the owner's behalf |
