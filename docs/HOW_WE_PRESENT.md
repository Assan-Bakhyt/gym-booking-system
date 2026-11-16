# Weekly Check · Week 11 · How we present (7 minutes)

**Before class (5 min):** one laptop, double click `gym_django\run.bat`, browser opens http://127.0.0.1:8000. Second tab: http://127.0.0.1:8000/admin (admin / admin12345). Open `docs\slides.html` in a third tab.

| # | Who | Time | Shows on screen |
|---|---|---|---|
| 1 | Askhat | 1 min | slides 1–2: stage, what changed, requirements |
| 2 | Radmir | 1.5 min | site: book the last place, Class is full, expired member, register with weak password |
| 3 | Ruslan | 1 min | site: double booking, cancel, rebook, late cancel |
| 4 | Bakhyt | 1 min | admin panel: plans table, edit price, CRUD, member cannot open admin |
| 5 | Nizhat | 1 min | `run_tests.bat` (13 OK) + No-show report |
| 6 | Askhat | 0.5 min | slide: risk, next milestone, Week 12 tasks |

---

## 1. Askhat · Systems Analysis & Requirements
**Responsibility:** requirements, membership plan rules, booking algorithm.
**Completed:** 15 functional requirements with acceptance criteria, 7 plan rules, booking transaction algorithm (`docs/askhat_requirements_and_algorithm.md`).
**Say:**
> "Our project is at the stage *technical foundation exists*, status On Track. Since last week we moved to one shared Django project with 7 tables, and the main process works in the browser: register, log in, book, cancel. I wrote 15 requirements, each with a criterion we can test, and the booking algorithm: lock the class, check membership, check free places, save. Every test name has a requirement ID, so we can see what is done."

**Next task (16.11):** use-case diagram (4 actors, 8+ use cases) and updated ERD (7 tables).

## 2. Radmir · Application & Development
**Responsibility:** booking transaction, password hashing, web pages.
**Files:** `booking/services.py` (`register_member`, `book_class`), `booking/views.py`, `booking/templates/`.
**Click:**
1. Schedule: Yoga is 14 / 15. Log in `member1@gym.kz / gym12345`, press **Book** → 15 / 15 FULL.
2. Log out, log in `member16@gym.kz`, press Book on Yoga → **Class is full**.
3. Log in `expired@gym.kz` → Book → **You need an active membership**.
4. Register with password `123` → error.

**Say:**
> "My part is the booking transaction. The problem from Task 9 was overbooking: two people press Book for the last place at the same second and both get it. In `book_class` everything runs in one transaction: I lock the class row with select_for_update, check the membership, count free places, and only then save. If any check fails, nothing is saved. Passwords are never stored: Django saves a PBKDF2 hash with salt. AI helped write the first version; I checked each step and the tests prove it."

**Next task (16.11):** the whole frontend: Plans + Checkout, My profile, Search, Trainer page, Reports with charts, EN/RU switch. Teammates give the logic behind each page.

## 3. Ruslan · Data & Database
**Responsibility:** tables, constraints, cancel, double booking.
**Files:** `booking/models.py` (all tables, `uq_one_active_booking`), `booking/services.py` (`cancel_booking`), `booking/management/commands/seed.py`.
**Click:**
1. Book CrossFit, press Book again → **You already booked this class**.
2. My bookings → **Cancel** → place is free; Book again → allowed.
3. Book Boxing (starts in 1.5 h) → Cancel → **Cancellation closes 2 hours before the class**.

**Say:**
> "I designed the tables and the rules that protect the data. A member cannot book the same class twice: this is a unique constraint in the database itself. I found a problem in our Task 9 plan: a plain UNIQUE blocked booking again after a cancel, so I made it a partial constraint, only for not-cancelled bookings. Cancelled bookings are not deleted, we keep the status and time for reports."

**Next task (16.11):** `buy_membership()` in services.py: membership + payment in one transaction (payment simulated), no second active membership; visits limit for the 8-visits plan. Radmir connects it to the Buy button.

## 4. Bakhyt · Architecture & Security
**Responsibility:** MEMBERSHIP_PLANS table, admin panel, access rules.
**Files:** `booking/models.py` (`MembershipPlan`, plan FK), `booking/admin.py`, `gym/settings.py`.
**Click:** /admin → Membership plans → change Monthly price → Save. Classes → Add a class → it appears in Schedule. Users → open a user → password is a hash. As member1 open /admin → login page (no access).

**Say:**
> "Plan name and price were repeated in every membership. I moved them into a separate table with a foreign key, so a price change is one update. I set up the admin panel: CRUD for all tables with search and filters. Only staff users can open it; a normal member is sent to the login page."

**Next task (16.11):** roles member / trainer / admin with different access + trainer can mark attendance only in own classes.

## 5. Nizhat · Testing, Analytics & Integration
**Responsibility:** tests, no-show report.
**Files:** `booking/tests.py` (13 tests), `report_view` in `booking/views.py`.
**Click:** `run_tests.bat` → **Ran 13 tests, OK**. Admin → Bookings → set 2 bookings to **no-show** → No-show report.

**Say:**
> "I wrote 13 automated tests that check every member's work: overbooking, expired membership, weak password, double booking, cancel rules, admin access and the whole process in the browser. Each test starts with the owner and the requirement ID. I also made the no-show report: the manager sees which classes lose places because people book and do not come."

**Next task (16.11):** 10 manual test cases with screenshots + tests for roles; monthly report with charts.

## 6. Askhat closes
> "Our current risk was that each member had a separate database; we decided to use one shared project. Next milestone, Week 12: buy a membership, roles, and two languages. Every member has one measurable task."

---

## If the teacher asks
- **"Did you use AI?"** "Yes, for the first version. Each of us read our part, changed it for our project, and the tests check it."
- **"What does select_for_update do?"** "It locks the class row. The second request waits until the first one finishes, then counts again and gets Class is full."
- **"How does a member get a membership now?"** "Today the admin gives it in the admin panel, like a receptionist selling at the desk. Plans are already in the database and shown on the schedule page. Buying online with a Buy button is our Week 12 task (FR-14)."
- **"Why SQLite?"** "Easy to run on any laptop. Django can switch to PostgreSQL by changing one setting."
- **"What is a hash?"** "One-way transformation. We store the hash, not the password; at login we hash the typed password and compare."
