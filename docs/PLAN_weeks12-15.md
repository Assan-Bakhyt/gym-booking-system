# Plan to Week 15 · Gym Booking System · Team 10 (Django) · v2, updated 16.11

Design demo (desktop + mobile PWA): https://claude.ai/artifact/MfQFjhfr3yCNGZSu8WSZs5

## Where we are (code state of 09.11)
| Done | Not done yet |
|---|---|
| Register / login, password hashing | Buy membership + payment page |
| Schedule, booking transaction (no overbooking, no double booking) | New design (poster style), mobile PWA |
| Cancel with 2 hour rule, rebooking after cancel | Roles: trainer page, access rules |
| My bookings page | Search over 3 entity types |
| Django admin: CRUD, search, filters | EN / RU switch |
| No-show report (staff only), 13 automated tests | Statistics reports, use-case diagram, deploy |

Rule stays: Radmir owns ALL frontend (templates, pages, design). Teammates give the logic behind each page.

## Week 12 · check on Mon 16.11 · tasks from the teacher's sheet
| Member | Teacher wrote | Measurable task | Evidence to show |
|---|---|---|---|
| Radmir | frontend / backend / payment | New design on schedule, login, register, my bookings (connected to the real views) + Plans and Checkout pages with a test payment | In the browser: register, choose Monthly, Pay, book Yoga. Payment and Membership rows appear in the database |
| Bakhyt | backend endpoints / roles access | Groups member / trainer / admin, `Trainer.user` link, endpoints: trainer marks attended / no-show only in own classes | Member opens trainer or report page: 403. Trainer marks a no-show in own class only |
| Ruslan | every add / delete / register action, user and admin separately, integrated with the database | `buy_membership()` in one transaction (Membership + Payment, no second active membership). Table "action on the site -> row in the database" for user side and admin side | User: register, buy, book, cancel. Admin: add class, edit plan, delete trainer. After each action he shows the changed row |
| Askhat | use-case diagram / test 5 / add languages | Use-case diagram (4 actors, 8+ use cases), 5 manual test cases with results, Russian text for every UI string | Diagram, test table, file with RU strings |
| Nizhat | report: no-show, statistics | Queries: no-shows by class, fill rate by class, revenue by plan, most popular class | Reports page with his numbers + tests that check the numbers |

## Week 13 · 23.11 · "Complete product + phone"
| Member | Task | Evidence |
|---|---|---|
| Radmir | Mobile version as PWA (manifest, icons, service worker, offline schedule, bottom tab bar), EN / RU switch on every page, search field UI, trainer check-in page UI | Phone: installed from the public link, opens full screen, schedule visible offline, language switch works |
| Bakhyt | Deploy online with HTTPS (PythonAnywhere), deployment guide. Needed for the PWA install | Public link, guide, second computer run |
| Ruslan | `search()` over classes, trainers, plans (+ members for admin), `visits_left()` and the limit for "8 visits", 50+ realistic test records | Search finds 3 entity types, 9th booking on "8 visits" is rejected |
| Askhat | Competitive analysis (3 real competitors, 6+ criteria), acceptance criteria for payment, roles, search | Table + updated requirements |
| Nizhat | 10+ new tests (payment, roles, search, visits limit), test on 2 phones, defect log | run_tests.bat all OK, defect log |

## Week 14 · 30.11 · "Quality + feedback"
| Member | Task |
|---|---|
| Radmir | UI fixes from feedback, empty / loading / error states, accessibility (contrast, labels, keyboard) |
| Bakhyt | Security check: CSRF, wrong role, login attempts limit, SQL injection in search. Architecture diagram |
| Ruslan | Backup and restore script, final ERD (7+ tables), data flow explanation |
| Askhat | Aim, objectives, SWOT, feedback from 2 real users and 3 changed requirements |
| Nizhat | Regression run, final test report: what failed, what changed |

## Week 15 · 07.12 · "Final defence"
| Member | Task |
|---|---|
| Radmir | Live demo of the full process under 3 minutes, on laptop and on phone |
| Bakhyt | Roles and security part of the demo, offline run in case the network fails |
| Ruslan | Database part: ERD, transactions, offline copy of the data |
| Askhat | Final slides with the 7 required items, rehearsal |
| Nizhat | Test report and statistics page in the demo |

## Final exam checklist (all LIVE)
| Requirement | Points | Owner of the demo | Ready |
|---|---|---|---|
| 5+ functions: register, login, buy membership, book, cancel, check-in, reports | 10 | Radmir + all | W12-13 |
| Multilanguage EN + RU | 5 | Radmir (switch), Askhat (texts) | W13 |
| Search over 3 entity types | 5 | Ruslan (query), Radmir (UI) | W13 |
| Admin panel: CRUD + roles | 5 | Bakhyt | W12 |
| Slides: topic, aim, objectives, competitors, SWOT, use case, ERD | 15 | Askhat + Ruslan | W13-15 |

## Short lines for the teacher's sheet (Plan week 13)
| Member | Plan week 13 |
|---|---|
| Radmir | mobile PWA version / EN-RU switch / search and trainer pages |
| Bakhyt | deploy with public link / deployment guide |
| Ruslan | search 3 entities / visits limit / 50 test records |
| Askhat | competitive analysis / acceptance criteria for payment, roles, search |
| Nizhat | 10 new tests / phone test / defect log |

---
# v3 · 16.11 · what changed after the redesign
Done in code for the week 12 check: red design, separate login / register pages, register -> choose plan -> pay (Kaspi / card demo, cash through the front desk), My pass with barcode, gym entry counted once per day, plans with a visits limit, roles member / trainer / front desk / admin, attendance page, reports with revenue, search over classes + trainers + plans, 24 tests.

Moved to week 13 (not shown this week): full mobile version as PWA (layout already works on a phone), statistics dashboard on My pass (placeholder "in development" is on the page), photos in the hero (slots `booking/static/booking/img/hero-m.jpg`, `hero-f.jpg`), EN / RU switch.
Moved to week 14: Workouts tab with exercises for the member's goal (placeholder is on the page).

| Member | Plan week 13 (new) |
|---|---|
| Radmir | mobile PWA version / statistics dashboard / EN-RU switch |
| Bakhyt | deploy with public link / login attempts limit |
| Ruslan | freeze membership / visits history queries for the dashboard / 50 test records |
| Askhat | competitive analysis / FR-12..15 acceptance criteria / RU texts |
| Nizhat | 10 new tests / phone test / defect log |

Added later on 16.11: full Russian translation and Russian search (moved from week 13 into week 12), member can delete the account, written evidence for every member in `docs/`.
