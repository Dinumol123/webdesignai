# Software Requirements Specification (SRS)
## Mewije Music and Dance Website

**Document version:** 1.0  
**Project type:** Music and dance institution website with customer-facing pages and an administrator dashboard  
**Institution:** Mewije Music and Dance  
**Location:** Viyyur, Thrissur, Kerala, India

> This document follows the headings in the supplied handwritten notes. Where the handwriting was unclear, the requirement has been expressed as a practical project-completion/deployment requirement. Confirm all contact details, fees, timings and payment rules with the institution before launch.

---

## 1. Project Name

**Mewije Music and Dance – Official Website and Administration System**

## 2. Project Introduction

Mewije Music and Dance provides music and dance education. The website will act as the institution's official online presence. It will introduce the institution, explain available classes, present faculty and student activities, and allow prospective students or parents to send admission enquiries.

The system will also provide a secure administrator area to manage website information and respond to enquiries.

## 3. Project Description

The project is a responsive website with two main areas:

1. **Customer/public website:** Public pages for visitors, students and parents.
2. **Admin dashboard:** A protected area for authorized staff to manage courses, enquiries, faculty details, events, gallery content and selected website information.

The first release should focus on information, enquiries and administration. Online payments can be enabled only after the institution confirms its fee collection process and provides a Razorpay account.

### 3.1 Project Objectives

- Establish a professional online identity for Mewije Music and Dance.
- Present music and dance courses clearly.
- Introduce teachers and their teaching areas.
- Share institution activities, events, performances and achievements.
- Make it easy for parents and students to enquire about admission.
- Allow administrators to manage enquiries and website content.
- Provide WhatsApp and email communication options.
- Provide a secure and maintainable system that can be expanded later.

## 4. Technology Stack

Use the following stack unless a technical limitation requires a documented change:

| Layer | Preferred technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5 |
| Backend | Python Flask |
| Database | MySQL |
| Database access | Flask-SQLAlchemy / SQLAlchemy |
| Authentication | Flask-Login with securely hashed passwords |
| Forms and validation | Flask-WTF / WTForms |
| Image handling | Secure server-side upload with file type and size validation |
| Payment gateway | Razorpay Checkout, optional and configurable |
| Email | SMTP using environment-based credentials |
| WhatsApp | WhatsApp click-to-chat link initially; Business API only if later required |
| Development | Visual Studio Code |
| Version control | Git |

Do not put passwords, API secrets, database credentials or SMTP credentials directly in source code. Use environment variables and a local `.env` file that is excluded from Git.

## 5. User Roles

### 5.1 Customer / Website Visitor

A customer may be a parent, student or anyone interested in the institution.

Permissions:
- View public website pages.
- Browse courses and faculty profiles.
- View events, achievements and gallery items.
- Submit an admission enquiry.
- Contact the institution through WhatsApp, email or phone links.
- Make an online payment only if the payment feature is enabled by the administrator.

A customer must not access the admin dashboard or private enquiry records.

### 5.2 Administrator

The administrator is an authorized institution staff member.

Permissions:
- Log in and log out securely.
- View and manage admission enquiries.
- Add, edit, publish and deactivate courses.
- Add and edit faculty profiles.
- Manage events and gallery items.
- Update selected website content and contact information.
- View payment records if Razorpay is enabled.
- Manage admin account settings according to assigned permissions.

The initial version may use one administrator role. Do not create public admin registration. Admin accounts must be created through a controlled setup process.

## 6. Customer Website Requirements

### 6.1 Home Page
- Institution name and logo.
- Main banner with a short introduction.
- Clear buttons such as “Explore Courses” and “Enquire Now”.
- Short introduction to the institution.
- Featured music and dance courses.
- Faculty preview.
- Recent events or gallery preview.
- Contact details and footer.

### 6.2 About Us
- Institution history and introduction.
- Vision and mission, when supplied by the institution.
- Teaching approach.
- Music and dance learning information.

Use only institution-approved facts. Do not invent awards, affiliations or claims.

### 6.3 Courses
Provide separate course details for available offerings, such as:
- Violin
- Keyboard / Piano
- Guitar
- Dance

Course information should be editable by the administrator and may include:
- Course title and category.
- Description.
- Suitable age group, if confirmed.
- Beginner/intermediate/advanced level, if offered.
- Class mode and schedule, if confirmed.
- Duration and fee, if approved for publication.
- Course image.
- Enquiry button.

Do not assume that every level, age group, fee or schedule is available. These details must be entered by the administrator.

### 6.4 Faculty
Display teacher name, photograph, specialization, short biography and approved achievements.

Initial faculty content may include:
- Mr. C.C. Joseph – Violin.
- Mr. Justin Joseph – Keyboard, Piano and Guitar.
- Mrs. Merlin Santhosh – Dance.

The institution must review and approve biographies and photographs before publication.

### 6.5 Events and Programs
- List upcoming and past programs.
- Show event title, date, description and photographs.
- Allow administrators to add, edit and unpublish events.

### 6.6 Achievements
- Display approved student achievements, certificates and competition results.
- Obtain permission before publishing student names, photographs or personal information, especially for minors.

### 6.7 Gallery
- Organize photographs into categories such as classes, performances, events and student activities.
- Open images in a larger preview.
- Allow administrators to upload, edit captions and remove images.

### 6.8 Admission Enquiry
Provide a form with:
- Student name.
- Parent/guardian name.
- Contact number.
- Email address (optional if the institution allows).
- Course of interest.
- Preferred contact method.
- Message.
- Consent to be contacted.

Validate required fields and show a clear success or error message. Store enquiries securely and make them visible only to authorized administrators.

### 6.9 Contact Us
- Institution name and address.
- Approved phone number and email.
- WhatsApp contact link.
- Map embed or map link after the exact location is confirmed.
- Contact enquiry form.

Use editable placeholders until official contact information is supplied.

## 7. Admin Dashboard Requirements

### 7.1 Admin Login
- Secure login page.
- Passwords stored using a secure password hash.
- Session protection and logout.
- No public admin sign-up.
- Basic login attempt protection.

### 7.2 Dashboard Home
Show summary cards for:
- Total enquiries.
- New enquiries.
- Published courses.
- Upcoming events.

### 7.3 Enquiry Management
- View enquiry list.
- View individual enquiry details.
- Change enquiry status: New, Contacted, Admitted, Closed.
- Add internal notes.
- Search/filter by date, course or status.
- Do not expose enquiries publicly.

### 7.4 Course Management
- Add, edit and deactivate courses.
- Manage descriptions, categories and approved fee/schedule information.
- Publish or unpublish courses.

### 7.5 Faculty Management
- Add, edit and deactivate faculty profiles.
- Upload profile photographs.
- Control whether a profile is published.

### 7.6 Events and Gallery Management
- Add, edit and remove events.
- Upload and manage images.
- Add captions and categories.
- Publish or unpublish content.

### 7.7 Website Settings
Allow authorized administrators to update approved contact information and selected home-page content.

### 7.8 Payment Records
If Razorpay is enabled:
- View payment status and transaction reference.
- Associate a payment with an enquiry/student reference where appropriate.
- Never store card numbers, CVV or banking credentials.
- Verify payment status on the server using Razorpay's verification process.

## 8. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Visitors can open all published public pages. |
| FR-02 | Visitors can browse published courses. |
| FR-03 | Visitors can view published faculty profiles. |
| FR-04 | Visitors can view published events, achievements and gallery items. |
| FR-05 | Visitors can submit an admission enquiry. |
| FR-06 | The system validates enquiry form inputs. |
| FR-07 | The system stores valid enquiries in the database. |
| FR-08 | An administrator can log in and log out. |
| FR-09 | Only authenticated administrators can access dashboard routes. |
| FR-10 | Administrators can manage enquiries and their statuses. |
| FR-11 | Administrators can manage courses and faculty profiles. |
| FR-12 | Administrators can manage events and gallery content. |
| FR-13 | WhatsApp links open a chat with the institution's configured number. |
| FR-14 | Email notifications can be sent when configured. |
| FR-15 | Razorpay payment is available only when enabled and configured. |
| FR-16 | The system records payment references and verified payment status. |

## 9. Non-Functional Requirements

- **Responsive:** Work on mobile phones, tablets and desktop screens.
- **Usability:** Clear navigation and simple forms suitable for parents and students.
- **Performance:** Optimize images and avoid unnecessarily large assets.
- **Security:** Protect admin routes, validate input, use CSRF protection and securely manage sessions.
- **Privacy:** Collect only necessary student/parent information and restrict access to it.
- **Reliability:** Display useful error messages and avoid losing valid form submissions.
- **Maintainability:** Use organized folders, reusable templates and clear naming.
- **Compatibility:** Support current versions of major browsers.
- **Accessibility:** Use readable contrast, labels, keyboard-friendly controls and alternative text for meaningful images.
- **SEO:** Use page titles, descriptions, semantic headings and descriptive URLs.
- **Backup:** Document how to back up and restore the MySQL database and uploaded media.

## 10. Database Requirements

Create a normalized MySQL database. Suggested tables:

### 10.1 `admins`
- id (primary key)
- username (unique)
- email (unique)
- password_hash
- created_at
- updated_at

### 10.2 `courses`
- id
- title
- category
- description
- level (nullable)
- duration (nullable)
- fee (nullable)
- schedule (nullable)
- image_filename (nullable)
- is_published
- created_at
- updated_at

### 10.3 `faculty`
- id
- name
- specialization
- biography
- qualifications (nullable)
- achievements (nullable)
- image_filename (nullable)
- is_published
- created_at
- updated_at

### 10.4 `enquiries`
- id
- student_name
- parent_name
- phone
- email (nullable)
- course_id (foreign key, nullable)
- preferred_contact (nullable)
- message
- consent
- status
- admin_notes (nullable)
- created_at
- updated_at

### 10.5 `events`
- id
- title
- event_date (nullable)
- description
- cover_image (nullable)
- is_published
- created_at
- updated_at

### 10.6 `gallery_items`
- id
- title (nullable)
- category
- image_filename
- caption (nullable)
- is_published
- created_at

### 10.7 `payments` (only if online payment is enabled)
- id
- enquiry_id (foreign key, nullable)
- razorpay_order_id
- razorpay_payment_id (nullable)
- amount
- currency
- payment_status
- verified_at (nullable)
- created_at

Use primary keys, foreign keys, appropriate indexes and timestamps. Define deletion rules carefully so that enquiry and payment history is not accidentally lost.

## 11. Payment Gateway Integration – Razorpay

Razorpay integration is a requested feature, but it must remain disabled until the institution supplies and configures its Razorpay account.

Required workflow:
1. Customer selects an approved payable item or fee.
2. Backend creates a Razorpay order using secret credentials stored in environment variables.
3. Frontend opens Razorpay Checkout using the order details returned by the backend.
4. Backend verifies the payment signature.
5. Backend records the verified result in the database.
6. Show a success or failure page/message.

Security requirements:
- Never trust an amount sent only by the browser.
- Calculate/validate the amount on the server.
- Never expose the Razorpay secret key.
- Do not store card details or CVV.
- Handle failed, cancelled and duplicate payment callbacks safely.
- Use test mode before live mode.
- Document webhook signature verification if webhooks are implemented.

If payment rules and fees are not yet confirmed, build the integration interface as a disabled placeholder and continue to support admission enquiries without payment.

## 12. WhatsApp and Email Integration

### 12.1 WhatsApp
- Add a floating WhatsApp contact button.
- Use a configurable institution WhatsApp number in international format.
- Add enquiry buttons with a pre-filled message, without including sensitive student information in the URL.
- Use the standard WhatsApp click-to-chat link for the first release.
- WhatsApp Business API automation is outside the initial scope unless separately approved and configured.

### 12.2 Email
- Provide a contact email link.
- Optionally send an email notification to the institution when a new enquiry is submitted.
- Optionally send an acknowledgement to the enquirer if the institution approves.
- Configure SMTP server, port, username and password through environment variables.
- Do not hardcode credentials.
- If email configuration is missing, enquiry submission should still work and be saved in the database.

## 13. Project Completion, Testing and Deployment

This section interprets the final integration/completion item in the handwritten note as the project completion and deployment plan.

Suggested phases:
1. Confirm content, branding, contact information and course details.
2. Build responsive public website.
3. Build MySQL database and Flask backend.
4. Develop admin login and dashboard.
5. Implement enquiry management.
6. Add WhatsApp and email configuration.
7. Add Razorpay in test mode only after account details and fee rules are confirmed.
8. Test forms, permissions, mobile layout, database operations and integrations.
9. Fix defects and obtain institution approval.
10. Deploy to hosting with HTTPS and document maintenance/backup steps.

### Minimum acceptance tests
- Public pages load correctly on mobile and desktop.
- Only published content appears publicly.
- A valid enquiry is saved and appears in the admin dashboard.
- Invalid form data is rejected with helpful messages.
- A visitor cannot access admin pages.
- Admin can create, update and publish courses.
- Gallery and event content can be managed.
- WhatsApp link opens the configured contact.
- Email works when SMTP is configured; enquiry saving still works if email is unavailable.
- If Razorpay is enabled, successful payments are verified server-side and failed payments are not marked as paid.

## 14. Expected Output

The completed project should provide:
- A professional, responsive Mewije Music and Dance website.
- Public pages for Home, About, Courses, Faculty, Events, Achievements, Gallery and Contact.
- Admission enquiry form connected to MySQL.
- Secure administrator login and dashboard.
- Admin management for enquiries, courses, faculty, events and gallery.
- WhatsApp contact integration.
- Configurable email notifications.
- Optional Razorpay payment integration, enabled only after configuration and testing.
- Organized source code, database setup instructions and deployment documentation.

---

## Information the institution must supply before launch

- Official logo and approved brand colours.
- Official phone and WhatsApp number.
- Official email address.
- Exact map location.
- Approved course descriptions, fees, timings and age/level details.
- Faculty photographs and approved biographies.
- Event and gallery photographs with publication permissions.
- Razorpay account credentials and payment rules, only if online payments are required.
- SMTP email account details, if email notifications are required.

**Important:** Do not invent missing details. Keep them as editable placeholders until the institution confirms them.
