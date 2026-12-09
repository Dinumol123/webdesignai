# Requirements Summary – Mewije Music Academy Website (Version 1)

**Prepared:** 5 December 2026
**Status:** ✅ **Approved by owner on 5 December 2026** (including the simple-website recommendation in Section 5). Open items in Section 7 still to be supplied.
**Based on:** the owner's answers in the discovery interview (see `DISCOVERY_NOTES.md`).

---

## ✅ Change Request 1 (8 Dec 2026): Admin panel. APPROVED 8 Dec 2026 (Events + Gallery pages included; enquiry alerts = admin panel + "Also send on WhatsApp" button; email alerts later)

The owner now wants to **update the website themselves** using a private admin panel, instead of asking a developer. This replaces the "Ask a developer" decision and brings back parts of Section 3.

**The admin panel would let the owner:**
| Area | What you can do |
|---|---|
| Courses | Change prices, course text, levels and timings; hide or show a course |
| Achievements | Add, edit or remove achievements; remove the "to be confirmed" items |
| Events | Add upcoming and past events (title, date, description, photo) |
| Photos | Upload photos with captions; choose where they show; hide or remove them |
| Enquiries | See every enquiry from the website form; mark it New → Contacted → Admitted → Closed; add notes |
| Website settings | Phone, WhatsApp, address, hours, Instagram link, home page welcome text |
| Login | Only the owner; secure password; no public sign-up |

**New things visitors will see:**
- an **Enquiry form** (fields approved earlier: student name, age, parent name, phone/WhatsApp, email, course, online/at institute, country/city, message)
- an **Events** page, and a **Gallery** page (only photos you're allowed to publish)

**What changes:**
- The website becomes the larger system from the original document (Python Flask + MySQL database).
- **Hosting cost rises** from "free to ~₹1,500" to roughly **₹3,000–8,000 per year**.
- It takes longer to build, and needs a little care: backups and keeping the password safe.
- The current design and wording stay the same.

---

## 1. Why we are building this

**The problem:** Not enough new students are coming to the institute. Today, new students come mostly by word of mouth and from local events where students perform. The institute is **not on Google Maps** and has **no website**. Only the Instagram page (@mewije_musicacademy) appears on Google.

**The goal:** When someone in Thrissur, or a Malayali family anywhere in the world, searches for music or dance classes, they should:
1. **find** Mewije Music Academy,
2. **trust** it (achievements, exam results, experience), and
3. **call or WhatsApp** the owner in one tap.

---

## 2. What Version 1 will include ✅

### 2.1 A small, professional, mobile-friendly website (English only)

| Page | What it shows |
|---|---|
| **Home** | Logo and name, a short welcome line, highlights of the achievements, the courses at a glance, "Visit us Monday–Saturday", and Call / WhatsApp buttons |
| **Courses** | One section for each course with "starting from" price (details below) |
| **Achievements** | Exam results, awards and Kalolsavam results, written **without student names or photos** |
| **Contact / Visit Us** | Address, phone, WhatsApp, visiting hours, Google Map, Instagram link |

The Instagram feed is shown on the Home page or Achievements page (see 2.4).

### 2.2 Courses (as shown on the website)

| Course | Teacher* | Levels / exams | In person | Online | Website price |
|---|---|---|---|---|---|
| Keyboard / Piano | Mr. Justin Joseph | Beginner to advanced; ABRSM & RSL exam preparation | Yes, Saturday classes | Yes (India and overseas) | From ₹700/month |
| Guitar | Mr. Justin Joseph | Beginner to advanced (exam details to confirm) | Yes, Saturday classes | Yes (India and overseas) | From ₹700/month |
| Violin | Mr. C.C. Joseph | Beginner to advanced; RSL exam preparation | Yes, time agreed with student | Yes (India and overseas) | From ₹500/month |
| Dance (Bharatanatyam & Cinematic) | Mrs. Merlin Santhosh | All ages | Yes, time agreed with student | No | From ₹600/month |
| **Online classes** | | One-to-one, via Google Meet / Zoom, 9:30 AM – 9:30 PM IST | | | "Contact us for online class fees" |

*Teacher column is for internal reference only. **Owner decision (5 Dec 2026): teacher names are NOT shown anywhere on the website.** Colour theme chosen: **Purple & Gold**.

All courses: **1 class per week, 1 hour.** Group and individual classes are available.

### 2.3 Call and WhatsApp buttons
- A **green WhatsApp button** stays on screen on every page.
- Tapping it opens a WhatsApp chat with **+91 90741 81913**, with a ready-made message such as: *"Hello Mewije Music Academy, I saw your website and would like to know about classes."*
- **Call** buttons dial 90741 81913 directly.
- Free; nothing to set up.

### 2.4 Instagram feed
Shows recent Instagram posts on the website, so the site keeps looking fresh without needing updates.
*Note:* showing a **live** feed needs a small free connection service, and your Instagram must be a **Business or Creator account** (a free setting in the Instagram app). If that isn't possible, we'll show a few chosen posts and a **"Follow us on Instagram"** button instead.

### 2.5 Google Maps listing (Google Business Profile)
Not part of the website itself, but a must-have. I'll give you simple phone steps to:
1. create a free Gmail for the institute,
2. add Mewije Music Academy to Google Maps (address, phone, hours, photos, website link),
3. ask happy parents to leave Google reviews.

### 2.6 Visiting information (shown on the website)
> **Visit us Monday to Saturday, 9:30 AM – 6:30 PM. No appointment needed. Come and meet us and see the institute.**
> Mewije Music Academy, Chelappaden Memorial Building, Shornur Road, Near Companypadi Stop, P.O. Viyyur, Thrissur – 680010

---

## 3. NOT included in Version 1 (can be added later) ⏸️

| Feature | Status |
|---|---|
| Teacher profile pages with photos | Later |
| Website enquiry form + private back office (login) | Later |
| Photo gallery and events | Later (also needs parent photo permissions) |
| Student records, fee tracking, receipts, attendance (Option B) | Later |
| Online payments (Razorpay) | Later |
| Malayalam language | Not needed |

---

## 4. Your business rules, recorded for the future

These are **not shown on the website** and **not calculated by it**. They are written down so that a future fee-tracking system (Option B) is built correctly.

- **Admission fee:** ₹500, one time, **in-person students only**. No admission fee for online or overseas students. Dance and instruments are charged **separately** (keyboard + dance = ₹500 + ₹500 = ₹1,000).
- **Monthly fees:** vary by course, group/individual, and beginner/advanced level. Full table still to be given.
- **Joining mid-month:** join on the **1st–15th → full monthly fee**; join on the **16th or later → half the monthly fee**.
  *Example:* ₹1,000 monthly fee, joining on 20 December → ₹500 for December (+ ₹500 admission fee if in person) = **₹1,000**.
- **Exam fees** (ABRSM / RSL) are paid separately, not to the institute.

---

## 5. How it will be built: ⚠️ a change from your original document, needs your approval

Your original document planned a larger system with a **database and login area** (the "back office"). You've now decided that:
- there's **no enquiry form and no back office** in Version 1, and
- **a developer/Claude will make any changes**.

**My recommendation:** build Version 1 as a **simple website without a database or login**.

| | Simple website (recommended for V1) | Original larger system |
|---|---|---|
| Speed to build | Faster | Slower |
| Yearly hosting cost | Free to very low | About ₹3,000–8,000 |
| Security worries | Very few (no passwords, no stored data) | Needs regular care |
| Website speed | Very fast | Fast |
| Can grow later? | Yes. The back office and fee tracking can be added later. | Yes |

**Analogy:** Version 1 is like a **beautiful printed brochure that anyone can read online**. The larger system is like a **brochure plus an office register**. You don't need the register yet.

---

## 6. Expected costs (approximate, paid by you, when going live)

| Item | Approx. cost | When |
|---|---|---|
| Website address (e.g. mewijemusicacademy.com or .in) | ₹500–1,000 per year | When ready to go live |
| Hosting (keeps the website online) | Free to ~₹1,500 per year for a simple website | When ready to go live |
| Gmail, Google Maps listing, WhatsApp button | Free | Anytime |

The website can be **built and shown to you on this computer first**. You buy the address only once you're happy with it.

---

## 7. What I still need from you 📝

| # | Item | Why |
|---|---|---|
| 1 | **Logo file**, the original picture (ask whoever designed it), or a screenshot of the Instagram icon for now | Top of the website |
| 2 | **Colours**: any preference? Or shall I show you 2–3 options? | Look and feel |
| 3 | **Achievements, exact wording**: approximately how many students passed grade exams? Which organisation gave the "High Achiever Award – South India", and in which year? Does "since 2006" mean the institute started in 2006, or Kalolsavam A grades since 2006? | We must publish only accurate claims |
| 4 | **Guitar exams**: which exams do guitar students take (RSL / other)? | Course page |
| 5 | **A few safe photos**: institute building, classroom, instruments, teachers (with their OK), stage photos with no clear children's faces | Website pictures |
| 6 | ~~Exact map location~~ ✅ Received: 10.552312, 76.214304 | Contact page map |
| 7 | Is your Instagram a **Business/Creator account**? (Instagram app → Settings → Account type) | Instagram feed |

---

## 8. Plan of work after approval

1. **Design preview:** I show you what the Home page will look like (on this computer). You give feedback.
2. **Build all 4 pages** with your content. You review them on your computer and phone.
3. **Corrections** from your feedback.
4. **Google Maps + Gmail guide:** simple step-by-step instructions for you.
5. **Going live:** I guide you to buy the website address and hosting and put the site online.
6. **Final check together** on mobile and desktop.

---

## 9. Assumptions and risks

- **No student names or identifiable children's photos** will be published until parents give written permission. *Suggestion:* add a permission line to your paper admission form.
- **Achievement claims** will be published only in wording you approve.
- Without an enquiry form, every enquiry depends on **your phone and WhatsApp**. If you're busy or the phone is off, a parent may not reach you. *Suggestion:* use the WhatsApp Business app (free) with an automatic "Thank you, we'll reply soon" message.
- Prices shown are "starting from" only. Parents will get the exact fee when they contact you.

---

## ✅ Approval

Please reply with one of:
- **"Approved"**: I'll start with Step 1 (the design preview).
- **"Approved with changes: …"**: tell me what to change.
- **Questions**: ask anything that's unclear.
