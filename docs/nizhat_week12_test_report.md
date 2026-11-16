# Nizhat · Week 12 · no-show report, statistics, test report

Checked on 16.11.2026.

## 1. Reports page (`/report/`, admin only)
Steps: trainer Daniyar marked 2 people in Boxing as no-show and 1 as attended, then the admin opened Reports.

**Statistics (numbers from the page)**
| Indicator | Value | How it is counted |
|---|---|---|
| Active memberships | 17 | memberships with status active and end date not passed |
| In the gym today | 0 | GymVisit rows with today's date |
| Class bookings | 19 | bookings with status booked |
| Waiting for cash | 1 | memberships with status pending |

**No-show report (numbers from the page)**
| Class | Bookings | No-shows | No-show % | Cancelled |
|---|---|---|---|---|
| Boxing | 5 | 2 | 40.0% | 0 |
| Yoga | 14 | 0 | 0.0% | 0 |
| Pilates | 0 | 0 | 0% | 0 |
| Functional | 0 | 0 | 0% | 0 |
| CrossFit | 3 | 0 | 0.0% | 0 |

Check by hand: Boxing has 5 bookings, 2 no-shows, 2 / 5 = 40%. The page shows the same.

**Revenue by plan and payment method (numbers from the page)**
| Plan | Method | Payments | Total, KZT |
|---|---|---|---|
| Monthly unlimited | card | 8 | 120000 |
| Monthly unlimited | kaspi | 8 | 120000 |
| 12 visits | kaspi | 1 | 10000 |

Check by hand: 16 Monthly payments x 15 000 = 240 000 and 1 payment of 10 000 for "12 visits". The sums on the page match.

## 2. Automated tests: 28 tests, all passed
Run: `run_tests.bat` (or `python manage.py test booking -v 2`). The test name starts with the owner of the function and the requirement ID.

| Owner of the function | Requirement | What is tested | Result |
|---|---|---|---|
| Askhat | FR-16 | russian switch | OK |
| Askhat | FR-16 | search in russian | OK |
| Bakhyt | FR-09 | price change is one update | OK |
| Bakhyt | FR-11 | member cannot open admin | OK |
| Bakhyt | FR-14 | pages by role | OK |
| Bakhyt | FR-14 | trainer marks only own class | OK |
| Nizhat | FR-03 | full process in browser | OK |
| Radmir | FR-01 | weak password and email taken | OK |
| Radmir | FR-02 | login correct and wrong | OK |
| Radmir | FR-02 | password is hashed and salted | OK |
| Radmir | FR-04 | expired membership cannot book | OK |
| Radmir | FR-05 | no overbooking | OK |
| Radmir | FR-05 | past class and missing class | OK |
| Radmir | FR-15 | all pages open | OK |
| Radmir | FR-15 | front desk flow in browser | OK |
| Radmir | FR-15 | register pay and see barcode | OK |
| Ruslan | FR-06 | database constraint also blocks | OK |
| Ruslan | FR-06 | double booking rejected | OK |
| Ruslan | FR-07 | cancel frees place and rebook allowed | OK |
| Ruslan | FR-07 | cancel rules | OK |
| Ruslan | FR-12 | bad method and bad plan | OK |
| Ruslan | FR-12 | card payment creates membership and payment | OK |
| Ruslan | FR-12 | cash waits until front desk activates | OK |
| Ruslan | FR-13 | no membership and unknown code | OK |
| Ruslan | FR-13 | one visit per day | OK |
| Ruslan | FR-13 | visits limit | OK |
| Ruslan | FR-17 | delete account keeps history | OK |

New this week: 15 tests (payment, cash, one visit per day, visits limit, roles, pages, front desk flow, languages, Russian search, delete account).

## 3. Defects found during testing and fixed
| # | Defect | How it was found | Fix |
|---|---|---|---|
| 1 | On the checkout page the blocks for Kaspi, card and cash were all visible at once | browser check of the page | CSS rule `[hidden]{display:none}` |
| 2 | In Russian the title "12 ПОСЕЩЕНИЙ" went over the payment column | browser check with RU | smaller title + word wrap |
| 3 | Search with a Russian word ("йога") found nothing | test `search_in_russian` | search also looks through the translation dictionary |
| 4 | Parts of the pages stayed in English after RU was chosen | test `no_english_left_on_main_pages` | 60+ texts and rules added to `booking/i18n.py` |

## 4. Where it is in the code
- `booking/views.py` -> `report_view`: queries with `Count`, `Sum` and filters by status.
- `booking/templates/booking/report.html`: the page.
- `booking/tests.py`: all tests. `run_tests.bat`: one click run.

## 5. Limits (say honestly if asked)
The report is for all time, there is no period filter and no charts yet. Planned for week 13 together with the statistics dashboard.
