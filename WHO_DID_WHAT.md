# Who did what · gym_django · Week 12

Standard Django layout: `gym/` = project settings, `booking/` = our app. Search the function name in the file.

## Radmir · Application & Development (frontend + connection to backend + payment pages)
| File | What |
|---|---|
| `booking/static/booking/app.css` | whole design: dark + red, poster type, phone layout with bottom tab bar |
| `booking/templates/booking/*.html` | every page: home, login, register (with body data and plan choice), plans, checkout (Kaspi / card / cash), my pass with barcode, profile, my bookings, trainers, workouts, attendance, front desk, reports, 403 |
| `booking/templatetags/gym_tags.py` | `barcode`: draws the member code as an ITF barcode (SVG) |
| `booking/views.py` | views that connect the pages to the services: `schedule`, `register_view`, `login_view`, `checkout_view`, `pass_view`, `profile_view`, `book_view`, `cancel_view` |
| `booking/services.py` | `register_member()`, `book_class()` (transaction, from week 11) |

## Bakhyt · Architecture & Security (roles and access)
| File | What |
|---|---|
| `booking/models.py` | `MemberProfile.role` (member / trainer / reception / admin), `Trainer.user` |
| `booking/services.py` | `get_role()`, `mark_attendance()`: trainer marks only own classes |
| `booking/views.py` | `role_required()`: wrong role gets 403; `trainer_view`, `mark_view` |
| `booking/admin.py` | admin gives roles, CRUD for every table |
| `docs/bakhyt_week12_endpoints_roles.md` | access matrix with real server answers, list of endpoints |

## Ruslan · Data & Database (everything that is added / changed in the database)
| File | What |
|---|---|
| `booking/models.py` | `GymVisit` + `uq_one_visit_per_day`, status "pending", `visits_used()`, `visits_left()` |
| `booking/services.py` | `buy_membership()` (Membership + Payment in one transaction), `activate_cash()`, `check_in()`, `find_member()`, `delete_account()`, `cancel_booking()` |
| `docs/ruslan_week12_database_actions.md` | every action on the site -> rows changed in the database |
| `booking/views.py` | front desk: `desk_view`, `desk_checkin`, `desk_activate` |
| `booking/migrations/0002_...py`, `management/commands/seed.py` | new columns and tables, test data |

## Nizhat · Testing, Analytics & Integration
| File | What |
|---|---|
| `booking/views.py` `report_view` + `templates/booking/report.html` | no-show report + statistics: active memberships, visits today, revenue by plan and method |
| `booking/tests.py` | 28 automated tests (13 from week 11 + 15 new) |
| `docs/nizhat_week12_test_report.md` | written test report: statistics check, test list, defects |

## Askhat · Systems Analysis & Requirements
| File | What |
|---|---|
| `docs/askhat_requirements.md` | all requirements FR-01..FR-21 with acceptance criteria, status and test name |
| `docs/use_case_diagram.svg` | use-case diagram: 5 actors, 15 use cases |
| `docs/askhat_week12_usecases_tests_languages.md` | FR-12..FR-17, 5 manual test cases with results |
| `booking/i18n.py` | Russian texts of the interface (dictionary `RU`); EN / RU switch |
