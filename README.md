# Gym Booking System · QUAT gym · Team 10 (BIS, KBTU)

Membership with gym entry by barcode + booking of group classes. Python, Django, SQLite.

## Start (Windows)
Double click **run.bat**. It installs Django, creates the database with test data and opens http://127.0.0.1:8000

Other systems: `pip install "django>=5.1"`, `python manage.py migrate`, `python manage.py seed`, `python manage.py runserver`.

- `run_tests.bat`: 28 automated tests
- `reset_data.bat`: restore the test data
- Logins and a 3 minute demo: [LOGINS.md](LOGINS.md)

## What works
| Function | Where |
|---|---|
| Register with body data, log in, password hashing | /register/, /login/ |
| Buy membership: Kaspi / card (demo) or cash at the front desk | /plans/, /checkout/ |
| Pass with barcode, visits left, last visits | /pass/ |
| Gym entry: one counted visit per day | /desk/ (front desk) |
| Group classes: book, cancel (2 hour rule), no overbooking | /, /my/ |
| Search over classes, trainers, plans | search field on / |
| Roles: member, trainer, front desk, admin (403 for a wrong role) | every page |
| Trainer marks attended / no-show in own classes | /trainer/ |
| Reports: statistics, no-shows, revenue | /report/ |
| Admin panel: CRUD for every table | /admin/ |
| Two languages EN / RU (full translation, Russian search) | switch in the header |
| Member deletes the account (history stays) | /profile/ |

## Team
| Member | Role | Files |
|---|---|---|
| Radmir Assimzhanov | Application & Development | templates, CSS, pages, barcode |
| Bakhyt Assan | Architecture & Security | roles, access, endpoints |
| Ruslan Myrzabayev | Data & Database | tables, transactions, gym visits |
| Askhat Aushet | Systems Analysis & Requirements | requirements, use-case diagram, RU texts |
| Nizhat Yussupzhanov | Testing, Analytics & Integration | tests, reports |

Evidence per member: [Bakhyt](docs/bakhyt_week12_endpoints_roles.md) · [Ruslan](docs/ruslan_week12_database_actions.md) · [Nizhat](docs/nizhat_week12_test_report.md) · [Askhat](docs/askhat_week12_usecases_tests_languages.md) · [use-case diagram](docs/use_case_diagram.svg)

Details: [WHO_DID_WHAT.md](WHO_DID_WHAT.md) · Week 12 report and speaking notes: [docs/WEEK12_TEAM_REPORT.md](docs/WEEK12_TEAM_REPORT.md) · Plan: [docs/PLAN_weeks12-15.md](docs/PLAN_weeks12-15.md)

In development: mobile PWA, statistics dashboard, workout advice, hero photos. Payments are a demo, no real money is charged.
