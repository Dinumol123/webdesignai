# Admin Panel – Owner's Guide
**Mewije Music Academy website**

---

## 1. Starting the website on this computer

1. Open VS Code with the **webdesignai** folder.
2. Menu **Terminal → New Terminal**. A panel opens at the bottom.
3. Paste this and press **Enter**:
   ```
   .\.venv\Scripts\python.exe run.py
   ```
4. Leave that panel open (it keeps the website running). Then open in your browser:
   - Website: **http://127.0.0.1:5000**
   - Admin panel: **http://127.0.0.1:5000/admin**
5. To stop the website, click inside the terminal panel and press **Ctrl + C**.

> After the website goes live on the internet, you will use your real web address instead, e.g. `www.yourname.com/admin`.

## 2. Creating your login (only once)

**Easiest way (on this computer):** open **http://127.0.0.1:5000/admin**. The first time, you'll see a **"Welcome! Create your login"** page. Choose a username and password and click **Create My Login**. This page disappears once your login exists.

**Other way (also used on the live server):**
1. In VS Code: **Terminal → New Terminal**.
2. Paste this and press **Enter**:
   ```
   .\.venv\Scripts\flask.exe --app run create-admin
   ```
3. Type a **username** and press Enter.
4. Type a **password** (at least 10 characters) and press Enter. **Nothing appears on screen while you type. This is normal, for safety.** Type it again when asked.
5. You'll see: *Admin '…' created.*

**Forgot your password?** Run this and follow the same steps:
```
.\.venv\Scripts\flask.exe --app run reset-password
```

🔒 Never share your password with anyone, including in chat. After 5 wrong tries, login is blocked for 15 minutes.

## 3. Everyday tasks

| I want to… | Go to | Then |
|---|---|---|
| See new enquiries | **📩 Enquiries** (the gold number shows how many are new) | Click the name → **Call** or **WhatsApp** → change Status to **Contacted** → add a note → **Save** |
| Change a course price | **🎹 Courses** → **Edit** | Change "Starting price" → **Save** |
| Hide a course for a while | **🎹 Courses** → **Edit** | Untick "Show this course on the website" → **Save** |
| Add an achievement | **🏆 Achievements** → **+ Add Achievement** | Fill in the title and description → **Save** |
| Remove a "to be confirmed" label | **🏆 Achievements** → **Edit** | Empty the "Still to confirm" box → **Save** |
| Add an event | **📅 Events** → **+ Add Event** | Fill in the name, date, venue and photo → **Save**. It moves to "Past Events" by itself after the date. |
| Add photos | **🖼️ Photos** | Choose a photo, add a caption, tick the permission box → **Upload Photo** |
| Change phone or Home page text | **⚙️ Website Settings** | Change the text → **Save Settings** |
| Change opening days or hours | **⚙️ Website Settings** → Address, opening hours and map | Tick the open days, choose the opening and closing time → **Save Settings**. Change them on Google too. |
| Connect your Google Business Profile | **⚙️ Website Settings** → Google Business Profile | Paste your profile link and review link → **Save Settings** (see `docs/GOOGLE_BUSINESS_PROFILE_GUIDE.md`, Step 6) |
| Ask a parent to pay online (TEST MODE) | **💳 Payments** → New Payment Request | Type the payer, what it is for and the amount → **Create Payment Link** → **Send on WhatsApp**. The status changes to Paid or Failed by itself. If a parent says they paid but it still shows Pending, click **Check with Razorpay**. |
| Someone asks to delete their details | **🛡️ Data Requests** (a red number shows new ones) | Open the request → **Call** or **WhatsApp to check** it is really them → tick "I have confirmed…" → **Delete their data**. If they did not send it, use **Reject request**. Tell the person when it is done. |
| A new student joins | **📩 Enquiries** → open their enquiry → **🎓 Add as student** (or **🎓 Students** → **＋ Add Student**) | Check the details, choose the first course, Group/Individual and level → **Save**. The enquiry becomes **Admitted**. |
| A student starts another course or stops one | **🎓 Students** → click the name | **Add another course**, or click **Finish** next to a course and choose the last class date |
| A student stops coming | **🎓 Students** → name → **✏️ Edit** | Set Status to **Left** and the date → **Save**. Their history is kept. |
| A parent pays a fee (cash, UPI or bank) | **🎓 Students** → name → **＋ Record payment** | Choose what it is for, the course and month (for online students, the number of classes). A yellow box suggests the usual fee → click **Use ₹…** or type what you actually received → choose how it was paid → **Save and make receipt** → **Print** or **Send on WhatsApp** |
| Change a fee (e.g. new Guitar group fee) | **🧾 Fees** → **Fee rates** | Change the number → **Save fee rates**. Old receipts do not change. The website's "Starting price" is changed separately under **🎹 Courses**. |
| An online student pays for 4 classes | **🎓 Students** → name → **＋ Record payment** | It opens on **Online classes (4)** with ₹2,000 (India) or ₹4,000 (outside India) suggested → **Use** → **Save and make receipt** |
| An online class is finished | Student's page → **✓ Class done today**, or **🧾 Fees** → **Online classes** (choose the date) → **✓ Class done** | After 4 classes the student appears in **Not paid yet**. Tapped by mistake? **Undo last class**. |
| A parent pays on the website (Pay Fees) | Nothing to do | The receipt appears in **🧾 Fees** by itself (method "Razorpay (test)") and in **💳 Payments**. In TEST MODE no real money moves: cancel those receipts after testing. Parents need the student's name and the phone number you saved for them. |
| See who has not paid this month | **🧾 Fees** → **Not paid yet** | Click **Record payment** when they pay, or **💬 Remind** to send a polite WhatsApp reminder |
| I typed a receipt wrongly | Open the receipt → **Cancel this receipt** (give a reason) | Then record the payment again correctly. Receipts are never deleted. |
| Add the logo or main photo | **⚙️ Website Settings** → Photos | Choose the file → **Save Photos** |

### Enquiry status meaning
- **New**: just arrived, not yet contacted
- **Contacted**: you have called or messaged them
- **Admitted**: they joined
- **Closed**: not joining. Use this instead of deleting, so you keep the history.

## 4. Rules to remember
- **No teacher names** on the website.
- **No children's names or recognisable photos** without written permission from parents.
- Only "starting from" prices; online fees say "Contact us".

## 5. Backups (important once live)
Two things hold your data:
1. **The database**: enquiries, courses, achievements, events and settings
2. **The uploaded photos**: folder `app/static/uploads`

On this computer, copy these two to a pen drive or Google Drive every month:
- `instance\mewije.db`
- `app\static\uploads\`

When the website is live, the hosting company's MySQL backup takes care of item 1. Steps will be added at launch time.
