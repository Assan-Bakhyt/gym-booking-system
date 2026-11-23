# Gym Booking System · QUAT gym · Team 10 (BIS, KBTU)

Gym membership with entry by barcode, group classes with a waiting list, flames (gamification), statistics, AI coach.
Python, Django, SQLite. Installs on a phone as an app (PWA). Languages: EN, RU, KZ, 中文.

## Start (Windows)
Double click **run.bat**. It installs Django, creates the database with test data and opens http://127.0.0.1:8000

Other systems: `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py seed`, `python manage.py runserver`.

- `run_tests.bat`: 61 automated tests
- `reset_data.bat`: restore the test data (with 5 weeks of visit history)
- Logins and demo: [LOGINS.md](LOGINS.md)
- Server (Oracle Cloud): [docs/bakhyt_week13_deploy_oracle.md](docs/bakhyt_week13_deploy_oracle.md)

## What works
| Function | Where |
|---|---|
| Register with body data, log in, password hashing, 5 wrong passwords = 5 minute lock | /register/, /login/ |
| Buy membership: Kaspi / card (demo) or cash at the front desk; cancel reservation, refund within 3 days | /plans/, /checkout/, /profile/?tab=membership |
| Member app: Home, Classes, Pass (barcode, works offline), Flames, Profile; Liquid Glass tab bar; installs on the phone | /home/, /, /pass/, /flames/, /profile/ |
| Gym entry by barcode: one counted visit per day; the scan also marks class attendance | /desk/ |
| Group classes: book, cancel (2 hour rule), no overbooking, waiting list with automatic booking + notification | /, /my/, /notifications/ |
| Flames: +1 gym day, +1 class, +2 weekly goal; weekly streak; levels; monthly rating men / women | /flames/ |
| Statistics: activity calendar, month numbers, 12 week chart, weight history | /profile/ |
| Workouts: plan for the goal from the research table + AI coach (Claude API, optional) | /workouts/ |
| Roles: member, trainer, front desk, manager / admin (403 for a wrong role) | every page |
| Staff accounts with temporary password | /staff/ |
| Reports: dashboard, fill and show rate, no-shows, revenue, season winners | /report/ |
| Admin panel: CRUD for every table | /admin/ |
| 4 languages with search in every language | switch in the header |

## Team
| Member | Role | Week 13 |
|---|---|---|
| Radmir Assimzhanov | Application & Development | waiting list, refunds, app design + PWA, AI coach |
| Bakhyt Assan | Architecture & Security | login limit, gamification, deploy |
| Ruslan Myrzabayev | Data & Database | staff accounts, attendance by pass scan |
| Askhat Aushet | Systems Analysis & Requirements | Kazakh + Chinese, AI research table, prompt engineering |
| Nizhat Yussupzhanov | Testing, Analytics & Integration | member statistics, dashboard, test report |

Details: [WHO_DID_WHAT.md](WHO_DID_WHAT.md) · Week 13 report and speaking notes: [docs/WEEK13_TEAM_REPORT.md](docs/WEEK13_TEAM_REPORT.md) · Week 12: [docs/WEEK12_TEAM_REPORT.md](docs/WEEK12_TEAM_REPORT.md)

Payments are a demo, no real money is charged.
