# Askhat · Week 12 · use-case diagram / 5 tests / languages

## 1. Use-case diagram
File: `docs/use_case_diagram.svg` (open in the browser). 5 actors, 15 use cases.

| Actor | Who is it | Use cases |
|---|---|---|
| Guest | visitor without an account | register / log in, search, switch language |
| Member | client with an account | buy membership (Kaspi / card), reserve for cash, show barcode pass, book and cancel a group class, edit profile, delete account |
| Trainer | runs group classes | mark attended / no-show, only in own classes |
| Front desk | administrator at the entrance | check in a member by barcode (1 visit per day), accept cash and activate membership |
| Admin | manager | reports and statistics, CRUD for all data, gives roles |

What changed since week 11: two new actors (front desk, trainer with an own account) and the gym entry process. Before, the system only booked classes.

## 2. New requirements (continue FR-01..FR-11 from week 11)
| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-12 | Member buys a membership | Kaspi / card: Membership "active" + Payment "paid" are saved together. Cash: Membership "pending" until the front desk accepts cash. A second active membership is rejected |
| FR-13 | Gym entry by barcode | Front desk types or scans the 8 digit code. First scan of the day counts 1 visit. A second scan the same day is allowed and counts nothing. No membership or 0 visits left: entry rejected |
| FR-14 | Roles | member, trainer, front desk, admin. A page of another role returns 403. Trainer marks attendance only in own classes |
| FR-15 | Pages | register with body data and plan choice -> checkout -> pass with barcode; all pages open without errors |
| FR-16 | Two languages | EN / RU switch in the header, the choice is kept between pages. In RU every menu, button, message, class name and date is in Russian. Search works with Russian words |
| FR-17 | Member deletes the account | The account is closed, future bookings are cancelled, payment history stays |

## 3. Five manual test cases
Tested on 16.11.2026 in Google Chrome, fresh test data (`reset_data.bat`), password of test users `gym12345`.

| # | Req. | Steps | Expected result | Actual result | Pass |
|---|---|---|---|---|---|
| TC-1 | FR-12 | Log in as member18@gym.kz -> Profile -> Choose a plan -> 12 visits -> Kaspi.kz -> "I paid" | Membership becomes active at once, pass shows 12 visits | Message "Payment accepted. Membership is active." My pass: "Visits left 12 of 12" | Yes |
| TC-2 | FR-12 | Log in as member19@gym.kz -> Membership -> Monthly unlimited -> Cash -> "Reserve and show barcode". Then Classes -> Book CrossFit | Membership waits for payment, booking is not allowed yet | Message "Almost done. Show your barcode at the front desk and pay in cash." My pass: "Waiting for cash payment". Booking: "You need an active membership to book" | Yes |
| TC-3 | FR-13 | Log in as reception@gym.kz -> type member19@gym.kz -> Find member -> "Cash accepted, activate" -> "Check in" -> "Let in again" | Membership active; first scan counts a visit, second scan the same day does not | "Cash accepted. Monthly unlimited is active until 16.12.2026." Then "Member 19: entry allowed. Visit counted for today." Then "Member 19: entry allowed. Already counted today, no new visit." List "In the gym today" shows Member 19 once | Yes |
| TC-4 | FR-14 | Log in as member1@gym.kz, open /desk/ and /trainer/ by typing the address | Access denied | Both pages: error 403, page "No access" | Yes |
| TC-5 | FR-16 | Home page as a guest -> press RU -> open Membership -> Log in with a wrong password -> press EN | All texts in Russian, error message in Russian, EN returns English | Menu: "Занятия, Тренеры, Абонемент", button "Вступить в клуб", title "Абонемент", error "Неверный email или пароль". After EN: "Classes, Trainers, Membership" | Yes |

Result: 5 of 5 passed. During the first run of TC-5 some texts stayed in English (class names, dates, roles); they were added to the dictionary and the test was repeated.

Before the lesson: repeat TC-1 and TC-5 yourself once (2 minutes), so you can show them live. After `reset_data.bat` the data is the same as in this table.

## 4. Languages
- All Russian texts are in `booking/i18n.py`. Dictionary `RU`: one line = one text, for example `"Book": "Записаться"`.
- `RULES` in the same file: texts with a changing part, for example `"(\d+) days left"` -> `"осталось дней: {0}"`.
- Week days in dates are translated too ("Wed 18.11" -> "Ср 18.11").
- The switch EN / RU is in the header of every page. The language is saved in the session.
- Search understands Russian: "йога" finds the class "Yoga".
- An automated test checks that no English text is left on the main pages in RU.

Limit to say honestly: a new class or trainer added by the admin is shown as typed until one line is added to the dictionary. Kazakh is not added yet.
