# Week 13 · Ruslan · Staff accounts and admin panel interface (FR-23)

## Why
Before, a trainer or a cashier could only appear if somebody registered as a member and the admin changed the role by hand. Now the manager adds staff in one screen.

## Page /staff/ (only the admin / manager)
| Part | What it does |
|---|---|
| 4 counters | active trainers, front desk (cashiers), managers, filter by role |
| Team table | name, role, email, last login, status (active / temporary password / blocked) |
| Add staff | full name, email (= login), phone, role, specialization for a trainer |
| New password | creates a new temporary password (employee forgot it) |
| Block / Unblock | a fired employee cannot log in, but his history stays |

## Roles
| Role | Opens |
|---|---|
| Trainer | own classes and attendance (/trainer/). A row in the Trainer table is created and linked, so his classes show his name |
| Front desk / cashier | /desk/: scan barcode, gym entry, cash payment |
| Manager | reports, staff, front desk, attendance, Django admin (/admin/) through the group "Managers" (only our tables, not a superuser) |

## Temporary password
1. The system makes a 10 character password (no 0/O and 1/l), shows it ONCE on the screen.
2. In the database only the hash is stored (PBKDF2), like every password.
3. At the first login the employee must set an own password: `ForcePasswordChangeMiddleware` lets him open only /password/.

## Where it is stored
| Table | What |
|---|---|
| auth_user | login, hash of the password, is_active (block), is_staff (manager) |
| booking_memberprofile | role, phone, new column `must_change_password` (migration 0004) |
| booking_trainer | only for a trainer: specialization, hire date, link to the user |
| auth_group "Managers" | permissions of a manager in /admin/ |

All rows are created in one transaction (`create_staff()` in services.py): no user without a profile.

## Django admin
Header "QUAT gym · administration", user list with the role column and role filter, profile inside the user form.

## Tests
`test_ruslan_FR23_admin_creates_trainer_and_cashier`, `..._temporary_password_must_be_changed`, `..._block_and_only_admin_opens_staff`, `..._manager_opens_admin_panel`.
