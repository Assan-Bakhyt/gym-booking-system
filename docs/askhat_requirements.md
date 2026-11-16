# Requirements · Gym Booking System (QUAT gym) · Askhat · updated in week 12

## Problem
A gym sells memberships and runs group classes with a limited number of places. Without a system the administrator keeps lists by hand: people come without a paid membership, classes get overbooked, nobody knows who did not come.

## Actors
Guest, Member, Trainer, Front desk, Admin. Diagram: `use_case_diagram.svg`.

## Functional requirements
The test column is the name of the automated test in `booking/tests.py` (it contains the same ID).

| ID | Requirement | Acceptance criteria | Owner | Status | Test |
|---|---|---|---|---|---|
| FR-01 | A new member can register | Unique email, password 8+ characters, optional gender / height / weight / goal; otherwise a clear error | Radmir | Done | radmir_FR01 |
| FR-02 | A member can log in | Wrong password is denied; passwords are stored only as salted hashes | Radmir | Done | radmir_FR02 (2 tests) |
| FR-03 | Everyone sees the class schedule | Class, trainer, room, time, taken / all places | Radmir | Done | nizhat_FR03 |
| FR-04 | Only a member with an active membership can book | Expired, pending or missing membership: "You need an active membership to book" | Radmir | Done | radmir_FR04 |
| FR-05 | A class is never overbooked | When the class is full the next booking gets "Class is full" | Radmir | Done | radmir_FR05 (2 tests) |
| FR-06 | One member cannot book the same class twice | Second booking rejected; after a cancel booking again is allowed | Ruslan | Done | ruslan_FR06 (2 tests) |
| FR-07 | A member can cancel a booking | Only own, only "booked", at least 2 hours before; the place becomes free | Ruslan | Done | ruslan_FR07 (2 tests) |
| FR-08 | A member sees own bookings | List with status and a Cancel button | Radmir | Done | radmir_FR15 pages |
| FR-09 | Plans are stored once | A price change is one update; old payments keep the old amount | Bakhyt | Done | bakhyt_FR09 |
| FR-10 | Manager sees no-shows and statistics | Bookings, no-shows, percent per class; revenue by plan; visits today | Nizhat | Done | checked by hand, see `nizhat_week12_test_report.md` |
| FR-11 | Admin panel | CRUD for every table; a member cannot open admin pages | Bakhyt | Done | bakhyt_FR11 |
| FR-12 | Member buys a membership | Kaspi / card: active + paid in one transaction. Cash: pending until the front desk accepts it. No second active membership | Ruslan | Done | ruslan_FR12 (3 tests) |
| FR-13 | Gym entry by barcode | One counted visit per day; plans with a visits limit; no membership or 0 visits: rejected | Ruslan | Done | ruslan_FR13 (3 tests) |
| FR-14 | Roles | member, trainer, front desk, admin; wrong role gets 403; trainer marks only own classes | Bakhyt | Done | bakhyt_FR14 (2 tests) |
| FR-15 | Pages of the main process | Register -> choose plan -> pay -> pass with barcode; front desk flow; all pages open | Radmir | Done | radmir_FR15 (3 tests) |
| FR-16 | Two languages | EN / RU switch, full Russian interface, search with Russian words | Askhat | Done | askhat_FR16 (3 tests) |
| FR-17 | Member deletes the account | Account closed, future bookings cancelled, history stays | Ruslan | Done | ruslan_FR17 |
| FR-18 | Search | One field finds classes, trainers and plans | Ruslan / Radmir | Done | askhat_FR16 search, radmir_FR15 pages |
| FR-19 | Statistics dashboard for the member | Visits by week, classes attended, weight progress | Radmir | Week 13 | not yet |
| FR-20 | Mobile app (PWA) | Installs on a phone, schedule works offline | Radmir | Week 13 | not yet |
| FR-21 | Workout advice by goal | Exercises selected from goal, height, weight | Radmir | Week 14 | not yet |

## Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-01 Security | Passwords hashed (PBKDF2-SHA256 with salt); CSRF token in every form; pages checked by role |
| NFR-02 Integrity | Booking, payment and entry rules run inside database transactions; unique constraints in the database |
| NFR-03 Usability | Every error is a human message in the chosen language; works on a phone screen |
| NFR-04 Testability | 28 automated tests, one click run |

## Business rules
1. One active membership per member at a time.
2. A visit is counted once per day, however many times the member enters.
3. A plan with a visits limit stops gym entry and class booking at 0 visits left.
4. Cancellation of a class closes 2 hours before the start.
5. Nothing with money or attendance is deleted: statuses change, history stays.
