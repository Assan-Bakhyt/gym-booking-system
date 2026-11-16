# Askhat · Week 12 · use-case diagram / 5 tests / languages

## 1. Use-case diagram
File: `docs/use_case_diagram.svg` (open in the browser). 5 actors, 14 use cases.

| Actor | Who is it | Use cases |
|---|---|---|
| Guest | visitor without an account | register / log in, search, switch language |
| Member | client with an account | buy membership (Kaspi / card), reserve for cash, show barcode pass, book and cancel a group class, edit profile |
| Trainer | runs group classes | mark attended / no-show, only in own classes |
| Front desk | administrator at the entrance | check in a member by barcode (1 visit per day), accept cash and activate membership |
| Admin | manager | reports and statistics, CRUD for all data, gives roles |

## 2. New requirements (continue FR-01..FR-11 from week 11)
| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-12 | Member buys a membership | Kaspi / card: Membership "active" + Payment "paid" are saved together. Cash: Membership "pending" until the front desk accepts cash. A second active membership is rejected |
| FR-13 | Gym entry by barcode | Front desk types or scans the 8 digit code. First scan of the day counts 1 visit. A second scan the same day is allowed and counts nothing. No membership or 0 visits left: entry rejected |
| FR-14 | Roles | member, trainer, front desk, admin. A page of another role returns 403. Trainer marks attendance only in own classes |
| FR-15 | Pages | register with body data and plan choice -> checkout -> pass with barcode; all pages open without errors |
| FR-16 | Two languages | EN / RU switch in the header, the choice is kept while the visitor moves between pages |

## 3. Five manual test cases (run them yourself before the lesson and fill "Actual")
Start: `run.bat`, password of test users: `gym12345`.

| # | Requirement | Steps | Expected result | Actual | Pass? |
|---|---|---|---|---|---|
| TC-1 | FR-12 | Log in as member18@gym.kz -> Profile -> Choose a plan -> 12 visits -> Kaspi -> "I paid" | Message "Payment accepted. Membership is active.", My pass shows "Visits left 12" | | |
| TC-2 | FR-12 | Log in as member19@gym.kz -> choose Monthly unlimited -> Cash -> "Reserve and show barcode" | My pass shows "Waiting for cash payment"; Classes -> Book gives "You need an active membership to book" | | |
| TC-3 | FR-13 | Log in as reception@gym.kz -> type member19@gym.kz -> "Cash accepted, activate" -> "Check in" -> "Check in" again | 1st: "Visit counted for today". 2nd: "Already counted today, no new visit". "In the gym today" shows the member once | | |
| TC-4 | FR-14 | Log in as member1@gym.kz, open http://127.0.0.1:8000/desk/ and /trainer/ | Page "No access", error 403 | | |
| TC-5 | FR-16 | On the home page press RU, open Classes, Membership, Log in; press EN | All menu items, buttons and messages are in Russian; EN returns English | | |

## 4. Languages
All Russian texts are in `booking/i18n.py`, dictionary `RU`: one line = one text, for example `"Book": "Записаться"`.
To add a translation: add a line. The switch EN / RU is in the header of every page (Radmir built the switch, the texts are mine).
Known limit to say honestly: names from the database (class names, trainer names) are not translated yet.
