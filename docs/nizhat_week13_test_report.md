# Nizhat · Week 13 · test report and checks of the new functions

Run: `run_tests.bat` (or `python manage.py test booking -v 2`). Result: **61 tests, all OK, about 2 seconds**.
Week 12 had 28 tests. This week: **33 new tests** + the language test now checks 13 pages in RU, KK and ZH.
Tests run with a fast password hasher (same algorithm pbkdf2_sha256, fewer rounds, only during tests): 1 minute -> 2 seconds.

## 1. New tests (week 13)
| Owner | Requirement | What is tested | Result |
|---|---|---|---|
| Askhat | FR-16 | all dictionaries have the same texts | OK |
| Askhat | FR-16 | kazakh and chinese | OK |
| Askhat | FR-16 | search in kazakh and chinese | OK |
| Nizhat | FR-19 | club dashboard numbers | OK |
| Nizhat | FR-19 | dashboard page | OK |
| Nizhat | FR-19 | month calendar and numbers | OK |
| Nizhat | FR-19 | weeks chart and weight history | OK |
| Radmir | FR-20 | member tabs | OK |
| Radmir | FR-20 | pwa files | OK |
| Radmir | FR-21 | ai answer saved and limited | OK |
| Radmir | FR-21 | plan from research table | OK |
| Radmir | FR-21 | without key plan still shown | OK |
| Bakhyt | FR-22 | admin unlock | OK |
| Bakhyt | FR-22 | five wrong passwords lock the email | OK |
| Bakhyt | FR-22 | lock ends after 5 minutes and success resets | OK |
| Ruslan | FR-23 | admin creates trainer and cashier | OK |
| Ruslan | FR-23 | block and only admin opens staff | OK |
| Ruslan | FR-23 | manager opens admin panel | OK |
| Ruslan | FR-23 | temporary password must be changed | OK |
| Ruslan | FR-24 | class end without scan is no show | OK |
| Ruslan | FR-24 | scan marks class attended | OK |
| Ruslan | FR-24 | trainer can still change | OK |
| Radmir | FR-25 | cancel gives place to first in queue | OK |
| Radmir | FR-25 | member without membership is skipped | OK |
| Radmir | FR-25 | queue rules | OK |
| Radmir | FR-25 | waitlist in browser | OK |
| Radmir | FR-26 | cash reservation cancel | OK |
| Radmir | FR-26 | no refund after use or 3 days | OK |
| Radmir | FR-26 | refund within 3 days frees places | OK |
| Bakhyt | FR-27 | class flame taken back on no show | OK |
| Bakhyt | FR-27 | season rating by gender | OK |
| Bakhyt | FR-27 | visit gives one flame per day | OK |
| Bakhyt | FR-27 | weekly goal and streak | OK |

## 2. Checks by hand on the test data (`reset_data.bat`)
Dashboard `/report/` as admin:
| Indicator | Page | Check by hand |
|---|---|---|
| Active memberships | 17 | members 1-17 bought a plan, member 20 waits for cash, 18-19 have none, expired@ is expired: 17 |
| Fill rate Boxing (30 days) | 50% | 4 past classes x 12 places + today 10 places = 58 places, 29 booked: 29 / 58 = 50% |
| Fill rate Pilates | 100% | 2 of 2 places, and 1 person in the waiting list |
| Show rate Yoga | 29% | 7 came, 17 no-show: 7 / 24 = 29% |
Member statistics `/profile/` as member1: calendar marks the same days as the "Last gym visits" list on the pass; flames 33 = visits + week bonuses + classes (checked row by row in /admin/ -> Flame events).

## 3. Scenario checks in the browser
| # | Scenario | Result |
|---|---|---|
| 1 | Pilates full: member13 joins the queue (#2), member10 cancels -> member12 booked + notification, member13 becomes #1 | OK |
| 2 | 5 wrong passwords -> countdown, correct password refused, admin Unlock -> login works | OK |
| 3 | New cashier: temporary password -> forced to /password/ -> desk opens | OK |
| 4 | Scan member2 at the desk -> Boxing in 1.5 hours shows "attended · pass scan" for the trainer | OK |
| 5 | Refund: member18 buys by card -> cancel -> payment refunded, revenue of the month does not count it | OK |
| 6 | Phone width 390 px: glass tab bar, pass full screen, calendar 7 columns | OK |
| 7 | Languages: every page in EN / RU / KZ / 中文, search "瑜伽" and "йога" find Yoga | OK |
| 8 | Workouts: beginner gets no barbell exercises, "lose weight" gets a cardio finisher every day | OK |

## 4. Defects found and fixed this week
| # | Defect | How it was found | Fix |
|---|---|---|---|
| 1 | "Уровень Start" stayed half English: the rule "Level ..." took the whole text with " · Stay fit" | language test | rule matches only up to " · ", each part is translated |
| 2 | New pages (home, flames, profile) had about 60 English texts in RU mode | language test with the new page list | texts added to RU, then to KK and ZH |
| 3 | Rating showed "Member 1." for "Member 12" (first name + first letter of the last name) | test data review | test data uses real looking names |
| 4 | On a laptop the top menu went to 2 lines (6 links + 4 languages + name) | screenshot at 1280 px | the name in the header is hidden below 1300 px |
| 5 | Without a domain `SESSION_COOKIE_SECURE` blocks login over plain http | deploy check | secure cookies only after `DJANGO_HTTPS=1` (after certbot) |

## 5. Limits (say honestly if asked)
- Payments and refunds are demo (status changes, no bank).
- Notifications are inside the app, not push.
- AI coach answers only if the server has an API key; without it the plan is built from the table.
- Time in the gym is not counted: only the entry is scanned.
