# Bakhyt · Week 12 · backend endpoints / roles access

Checked on 16.11.2026 with real requests to the running system (every role opened every page).

## 1. Roles
| Role | Who | Stored in |
|---|---|---|
| member | client of the gym | `MemberProfile.role` (default) |
| trainer | runs group classes | `MemberProfile.role` + link `Trainer.user` |
| reception | front desk administrator | `MemberProfile.role` |
| admin | manager | Django superuser |

The admin gives a role in Admin panel -> Member profiles -> column "role".

## 2. Access matrix (actual HTTP answers)
| Endpoint | Page | Guest | Member | Trainer | Front desk | Admin |
|---|---|---|---|---|---|---|
| `/` | Classes (home) | 200 opens | 200 opens | 200 opens | 200 opens | 200 opens |
| `/plans/` | Plans | 200 opens | 200 opens | 200 opens | 200 opens | 200 opens |
| `/pass/` | My pass (barcode) | 302 to login | 200 opens | 403 no access | 403 no access | 200 opens |
| `/profile/` | Profile | 302 to login | 200 opens | 200 opens | 200 opens | 200 opens |
| `/my/` | My bookings | 302 to login | 200 opens | 200 opens | 200 opens | 200 opens |
| `/trainer/` | Attendance | 302 to login | 403 no access | 200 opens | 403 no access | 200 opens |
| `/desk/` | Front desk | 302 to login | 403 no access | 403 no access | 200 opens | 200 opens |
| `/report/` | Reports | 302 to login | 302 to login | 302 to login | 302 to login | 200 opens |
| `/admin/` | Admin panel | 302 to login | 302 to login | 302 to login | 302 to login | 200 opens |

How to read: 200 = the page opens, 403 = "No access" page, 302 = sent to the login page.

## 3. Protection of actions (POST requests)
| Check | Result | Expected |
|---|---|---|
| Member sends POST /trainer/mark/ by hand | 403 | 403 |
| Member sends POST /desk/checkin/ by hand | 403 | 403 |
| Guest sends POST /book/ (not logged in) | 302 | 302 to login |
| Trainer Daniyar marks a booking in Aliya's Yoga class | rejected: "You can mark attendance only in your own classes", status stays `booked` | rejected |
| Trainer Daniyar marks a booking in his own Boxing class | saved, status = `attended` | saved |

## 4. All endpoints (`booking/urls.py`)
| Endpoint | Method | Who | What it does |
|---|---|---|---|
| `/` | GET | everyone | classes + search (classes, trainers, plans) |
| `/register/`, `/login/`, `/logout/` | GET, POST | everyone | account |
| `/plans/` | GET | everyone | membership plans |
| `/checkout/<plan>/` | GET, POST | logged in | buy membership: kaspi / card / cash |
| `/pass/` | GET | member | barcode, visits left |
| `/profile/` | GET, POST | logged in | edit personal and body data |
| `/profile/delete/` | POST | member | close the account |
| `/book/<class>/`, `/cancel/<booking>/`, `/my/` | POST, GET | logged in | group classes |
| `/trainers/`, `/workouts/` | GET | everyone / logged in | trainers list, workouts placeholder |
| `/trainer/`, `/trainer/mark/<booking>/` | GET, POST | trainer, admin | attendance: attended / no-show |
| `/desk/`, `/desk/checkin/`, `/desk/activate/<membership>/` | GET, POST | reception, admin | scan barcode, entry, accept cash |
| `/report/` | GET | admin | statistics and reports |
| `/lang/<en or ru>/` | GET | everyone | language switch |
| `/admin/` | GET, POST | admin | CRUD for every table |

## 5. Where it is in the code
- `booking/views.py` -> `role_required(*roles)`: checks the role before the page code runs. Not logged in: redirect to login. Wrong role: page 403.
- `booking/services.py` -> `get_role(user)`, `mark_attendance()`: compares `booking.session.trainer.user_id` with the logged in user.
- Every POST form has `{% csrf_token %}`. Passwords are stored as PBKDF2-SHA256 hashes.

## 6. Limits (say honestly if asked)
No login attempts limit yet, no HTTPS (the system runs locally). Both are in the plan for week 13.
