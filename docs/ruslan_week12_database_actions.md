# Ruslan · Week 12 · every action on the site is saved in the database

Teacher's task: everything that is registered, added or deleted, separately for the user and for the admin, must be integrated with the database.
Checked on 16.11.2026: each action was done through the site, then the tables were counted before and after.

## 1. Action -> what changed in the database (actual result)
| Who | Action on the site | Rows changed | Detail from the database |
|---|---|---|---|
| User | Register (form with gender, height, weight, goal) | Users +1, Profiles +1 | profile: height 165, weight 58.0, goal fit; password saved as hash `pbkdf2_sha256$100000...` |
| User | Buy membership, cash | Memberships +1, Payments +1 | membership status `pending`, payment status `pending` |
| Front desk | Cash accepted, activate | no new rows | same rows updated: membership `active`, payment `paid` |
| Front desk | Check in (first scan today) | Visits +1 | visits left 11 of 12 |
| Front desk | Check in (second scan the same day) | no new rows | constraint `uq_one_visit_per_day`: still 1 visit today, visits left 11 |
| User | Book a group class | Bookings +1 | booking status `booked` |
| User | Book the same class again | no new rows | rejected: constraint `uq_one_active_booking` |
| User | Cancel the booking | no new rows | row is not deleted: status `cancelled`, cancelled_at saved |
| User | Buy membership, card | Memberships +1, Payments +1 | membership `active`, payment `paid`, amount 15000.00 |
| User | Buy a second membership | no new rows | rejected: only one active membership |
| User | Edit profile | no new rows | profile row updated: height 166, weight 57.5, goal muscle |
| User | Delete my account | no new rows | user row kept with is_active = False, future booking -> `cancelled`, payments kept |
| Admin | Add a class (admin panel) | Classes +1 | new class `Zumba` is on the schedule: True |
| Admin | Change the price of a plan (admin panel) | no new rows | plan price now 16000.00; old payments keep the old amount 15000.00 |
| Admin | Delete the class without bookings | Classes -1 | row removed |
| Admin | Try to delete a trainer who has classes | no new rows | blocked by the foreign key (PROTECT): trainer still exists = True |

## 2. Tables (9) and what protects the data
| Table | Purpose | Protection |
|---|---|---|
| User (Django) | login, password hash | unique email; closed account: `is_active = False` |
| MemberProfile | phone, role, gender, height, weight, goal | one profile per user |
| MembershipPlan | name, price, days, visits limit | price is copied into Payment at the moment of purchase |
| Membership | user, plan, dates, status active / pending / expired / frozen | only one active membership (checked in `buy_membership`) |
| Payment | amount, method kaspi / card / cash, status | saved in the same transaction as the membership |
| Trainer | name, specialization, account | cannot be deleted while classes exist (PROTECT) |
| ClassSession | class, trainer, room, time, capacity | capacity > 0 |
| Booking | user, class, status | `uq_one_active_booking`: one active booking per class |
| GymVisit (new) | user, membership, day | `uq_one_visit_per_day`: one counted visit per day |

## 3. Functions to explain (`booking/services.py`)
- `buy_membership(user, plan, method)`: one transaction. Kaspi / card: membership `active` + payment `paid`. Cash: both `pending`.
- `activate_cash(staff, membership)`: front desk took the money: `pending` -> `active`, the period starts today.
- `check_in(staff, code)`: finds the member by the barcode digits, checks the membership, adds a GymVisit. A second scan the same day returns the same row.
- `delete_account(user)`: the rows are not erased, because payments and visits are needed for reports. The account is closed and future bookings are cancelled.
- `cancel_booking()`: status changes to `cancelled`, the row stays.

## 4. Limits (say honestly if asked)
The database is SQLite (one file). Moving to PostgreSQL is one setting, planned later. Freeze of a membership has a status but no button yet (week 13).
