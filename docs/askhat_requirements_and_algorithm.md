# Requirements, Membership Plans and Booking Transaction Algorithm
Gym Booking System · Team 10 · Week 11
Owner: **Aushet Askhat** (Systems Analysis & Requirements)
Week 11 plan: "requirements / membership plan / sql transaction algorithm"

---

## 1. Users (actors)

| Actor | Goal |
|---|---|
| Member | Register, buy a membership, book and cancel classes |
| Trainer | See the list of people in own class, mark attendance |
| Receptionist | Help members, check memberships and bookings |
| Admin | Manage plans, classes, trainers, users; see reports |

## 2. Functional requirements

Every requirement has an acceptance criterion that can be checked. The "Test" column links to Nizhat's test report.

| ID | Requirement | Acceptance criterion | Owner | Status | Test |
|---|---|---|---|---|---|
| FR-01 | A new member can register | Email is unique (case does not matter), password has 8+ characters; otherwise a clear error | Radmir / Bakhyt | Done | T07, T18, T19 |
| FR-02 | A member can log in | Correct password logs in; wrong password is denied; the password is never stored in plain text | Radmir | Done | T04–T06, T20 |
| FR-03 | A member can see the schedule | List shows class, trainer, room, time and free places | Bakhyt | Done (API) | T21 |
| FR-04 | Only a member with an active membership can book | Expired or frozen membership gets "You need an active membership" | Radmir | Done | T03 |
| FR-05 | A class is never overbooked | With N parallel requests for the last place exactly 1 succeeds | Radmir | Done | T01, T02, T22 |
| FR-06 | One member cannot book the same class twice | Second booking is rejected; after a cancel booking again is allowed | Ruslan | Done | T08, T09, T13 |
| FR-07 | A member can cancel a booking | Only own booking, only status "booked", at least 2 hours before the class; place becomes free | Ruslan | Done | T10–T12, T14, T23 |
| FR-08 | A member can see own bookings | List of bookings with status | Bakhyt | Done (API) | — |
| FR-09 | Plans are stored once | Price change of a plan = 1 update; a membership cannot point to a missing plan | Bakhyt | Done | T15, T16, T17 |
| FR-10 | Manager sees no-shows | Monthly report: bookings, no-shows, % per class | Nizhat | Done (SQL) | T24 |
| FR-11 | Roles and admin panel | Admin can create, edit and delete classes, trainers, plans; a member cannot open admin pages | — | Week 12–13 | — |
| FR-12 | Search | Search classes, trainers and members by name | — | Week 13 | — |
| FR-13 | Two languages | Interface in English and Russian, switch without reload | — | Week 13–14 | — |
| FR-14 | Buy a membership | Member chooses a plan on the Plans page and presses Buy; payment (simulated) and membership are saved in one transaction; membership becomes active at once. Now: admin creates memberships in the admin panel | Ruslan | Week 12 | — |
| FR-15 | Trainer marks attendance | Trainer sets "attended" or "no-show" after the class | — | Week 13 | — |

FR-11 to FR-15 come from the final exam requirements (more than 5 functions, admin panel, search, multilanguage).

## 3. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 Security | Passwords hashed with bcrypt; a member sees only own data (Task 9 access table) |
| NFR-02 Integrity | All booking rules are inside database transactions; foreign keys with ON DELETE RESTRICT |
| NFR-03 Performance | Booking answer in under 1 second for 20 parallel users |
| NFR-04 Usability | Every error has a human message ("Class is full"), not a code |

## 4. Membership plan rules

Table `MEMBERSHIP_PLANS` (built by Bakhyt) keeps each plan once.

| Plan | Price (KZT) | Duration | Visits |
|---|---|---|---|
| Monthly | 15 000 | 30 days | unlimited |
| 8 visits | 10 000 | 30 days | 8 |
| Year | 150 000 | 365 days | unlimited |

Rules:
1. `start_date` = payment date, `end_date` = start_date + duration_days.
2. A membership is **active** only between start_date and end_date and with status `active`.
3. Status `frozen` (for example, illness): the member cannot book; admin can unfreeze.
4. After end_date the status becomes `expired`.
5. If the admin changes a plan price, **old payments do not change**: the paid price is saved in `PAYMENTS.amount` at the moment of purchase.
6. A plan that is no longer sold is not deleted (old memberships point to it), it gets `is_active = false`.
7. "8 visits" plan: bookings with status `booked` or `attended` count as visits (to build in week 12).

## 5. Booking transaction algorithm

Implemented by Radmir in `db/03_radmir_book_class_transaction.sql`.

```mermaid
flowchart TD
    A[Member presses Book] --> B[BEGIN transaction]
    B --> C[Lock the class session row<br/>SELECT ... FOR UPDATE]
    C --> D{Session exists<br/>and not started?}
    D -- no --> X[ROLLBACK<br/>SESSION_NOT_FOUND / SESSION_IN_PAST]
    D -- yes --> E{Active membership<br/>on the class date?}
    E -- no --> Y[ROLLBACK<br/>NO_ACTIVE_MEMBERSHIP]
    E -- yes --> F{Free place<br/>left?}
    F -- no --> Z[ROLLBACK<br/>CLASS_FULL]
    F -- yes --> G[INSERT booking]
    G --> H{Already booked<br/>this class?}
    H -- yes --> W[ROLLBACK<br/>ALREADY_BOOKED]
    H -- no --> I[COMMIT<br/>return booking_id]
```

Steps in words:
1. **BEGIN**: everything below is one unit, all or nothing.
2. **Lock** the class session. A second request for the same class waits here until the first one finishes. Other classes are not blocked.
3. **Check the session** exists and has not started.
4. **Check the membership** is active on the class date.
5. **Count** bookings with status `booked` and compare with capacity. Cancelled bookings do not take a place.
6. **Insert** the booking. The unique index stops a double booking.
7. **COMMIT**, and the lock is released. If any step failed: **ROLLBACK**, nothing is saved.

Why each step matters:
| Step | Without it |
|---|---|
| Lock | Two people take the last place, 16 in a class for 15 (test T01: 20 of 15) |
| Membership check | People without paying book classes |
| Count only `booked` | Cancelled bookings block free places |
| Transaction | Half-saved data: payment saved but no booking |
