# Week 12 · отчёт команды 10 · Gym Booking System (QUAT gym)

Пара: понедельник 16.11, 16:00. Учитель спрашивает каждого отдельно: что сделал, покажи, объясни, что на следующую неделю.
Правило курса: часть, которую ты не можешь объяснить, тебе не засчитывают. Поэтому открой свои файлы и прочитай свой раздел до пары.

## Как запустить (каждому, 2 минуты)
1. Скачать репозиторий с GitHub (Code -> Download ZIP) или `git clone`.
2. Двойной клик `run.bat`. Откроется http://127.0.0.1:8000
3. Логины в `LOGINS.md`. Пароль у всех тестовых: `gym12345`. Админ: `admin / admin12345`.
4. Если данные сломались: закрыть окно, `reset_data.bat`, снова `run.bat`.
5. `run_tests.bat`: 28 автотестов, в конце должно быть `OK`.

## Командная часть (говорит Радмир, 30 секунд)
- Stage: **Working system**. Status: **On track**.
- EN: "Last week we had booking and cancellation. This week the main process works from start to finish: a guest registers, buys a membership, enters the gym with a barcode and books a group class. We added four roles, payment, a front desk page, statistics and two languages."
- Риск (если спросят): "The system runs only on our laptop. Next week we deploy it with a public link."

## Порядок показа (один ноутбук, 5-6 минут)
Радмир -> Руслан -> Бахыт -> Нижат -> Асхат. Каждый сам кликает свою часть.

---
## 1. Радмир · Application & Development
**В таблице:** frontend / backend / payment

**Что сделано:** весь интерфейс (новый дизайн), страницы подключены к бэкенду, страница оплаты.
**Файлы:** `booking/templates/booking/*.html`, `booking/static/booking/app.css`, `booking/templatetags/gym_tags.py` (баркод), в `booking/views.py`: `register_view`, `checkout_view`, `pass_view`, `profile_view`.

**Показать:**
1. Главная (гость) -> Join. Заполнить форму (пол, рост, вес, цель), выбрать "12 visits" -> Create account.
2. Checkout: показать три способа, выбрать Kaspi -> "I paid".
3. My pass: баркод, "Visits left 12".
4. Classes -> Book CrossFit -> My bookings.
5. Сузить окно браузера: внизу появляется навбар с красной кнопкой Pass по центру.

**Говорить (EN):**
- "I built all pages and connected them to the backend. The form sends data to a view, the view calls a service function, the function saves rows in the database."
- "Payment: the checkout page sends the chosen method to `buy_membership`. Kaspi and card are demo payments, they activate the membership at once. Cash creates a pending membership."
- "The barcode is generated on the server from the member code, format Interleaved 2 of 5, as an SVG picture."

**Не говорить:** что оплата настоящая (она тестовая, деньги не списываются); что есть готовое мобильное приложение (это адаптивная вёрстка, PWA на следующей неделе).
**Вопросы:** "Where is the card number saved?" -> "Nowhere. It is a demo form, we do not store card data." · "How does the page know the role?" -> "A context processor gives the role to every template, the menu changes by role."
**Plan week 13:** mobile PWA version / statistics dashboard on My pass.

---
## 2. Бахыт · Architecture & Security
**В таблице:** backend endpoints / roles access

**Что сделано:** 4 роли и проверка доступа на каждом endpoint.
**Файлы:** `booking/models.py` (`MemberProfile.role`, `Trainer.user`), `booking/services.py` (`get_role`, `mark_attendance`), `booking/views.py` (`role_required`, `trainer_view`, `mark_view`), `booking/urls.py` (все адреса), `booking/admin.py`. Матрица доступа с реальными ответами сервера: `docs/bakhyt_week12_endpoints_roles.md`.

**Показать:**
1. Открыть `booking/urls.py`: список endpoints (21 адрес).
2. Войти как `member1@gym.kz`, в адресной строке набрать `/desk/` -> "No access", ошибка 403. То же с `/trainer/`.
3. Войти как `daniyar@gym.kz`: видит только Boxing, CrossFit, Functional. Нажать No-show у одного человека.
4. Войти как `aliya@gym.kz`: видит только Yoga и Pilates.
5. `admin` -> Admin panel -> Member profiles: колонка role, её можно менять.

**Говорить (EN):**
- "Every account has one role: member, trainer, reception or admin. The decorator `role_required` checks the role before the page opens. A wrong role gets error 403."
- "A trainer is linked to a user account. In `mark_attendance` we compare the trainer of the class with the logged in user, so a trainer cannot mark another trainer's class."
- "All POST forms use a CSRF token, passwords are stored as hashes."

**Не говорить:** что есть двухфакторка, лимит попыток входа или HTTPS (этого нет, лимит попыток в плане).
**Вопросы:** "What if a member sends the POST request by hand?" -> "The same decorator protects the POST endpoint, he gets 403." · "Who gives roles?" -> "Only the admin, in the admin panel."
**Plan week 13:** deploy with a public link / login attempts limit.

---
## 3. Руслан · Data & Database
**В таблице:** всё что регистрируют, удаляют, добавляют, отдельно юзер и админ, должно интегрироваться с базой данных

**Что сделано:** каждое действие на сайте меняет строки в базе; новая таблица посещений; покупка абонемента одной транзакцией.
**Файлы:** `booking/models.py` (`GymVisit`, статус `pending`, `visits_left`), `booking/services.py` (`buy_membership`, `activate_cash`, `check_in`, `delete_account`, `cancel_booking`), `booking/migrations/0002_...py`, `seed.py`. Готовая таблица с реальными результатами: `docs/ruslan_week12_database_actions.md`.

**Показать:** два окна: сайт и Admin panel (это и есть вид на таблицы базы). После каждого действия обновить таблицу.

| Кто | Действие на сайте | Что меняется в базе (Admin panel) |
|---|---|---|
| User | Регистрация | Users +1 строка, Member profiles +1 (рост, вес, цель) |
| User | Покупка абонемента картой | Memberships +1 (active), Payments +1 (paid) |
| User | Покупка наличными | Memberships +1 (pending), Payments +1 (pending) |
| User | Запись на занятие | Bookings +1 (booked) |
| User | Отмена записи | Bookings: status = cancelled, строка не удаляется |
| User | Delete my account (в Profile) | Users: is_active = False, будущие записи cancelled, платежи остаются |
| Front desk | Check in | Gym visits +1; второй раз в тот же день строка не добавляется |
| Front desk | Cash accepted | Memberships: pending -> active, Payments: pending -> paid |
| Admin | Add class session / изменить цену плана / удалить тренера без занятий | Class sessions +1 / Membership plans обновлён / Trainers -1 |

**Говорить (EN):**
- "`buy_membership` is one transaction: the membership row and the payment row are saved together or not at all."
- "The table GymVisit has a unique constraint on user and day. So the database itself keeps only one visit per day, even if the barcode is scanned twice."
- "We do not delete bookings or payments. We change the status, so the history stays for reports."
- "Delete is protected: a trainer with classes cannot be deleted, the foreign key uses PROTECT."

**Не говорить:** что база PostgreSQL (сейчас SQLite, один файл; переход на PostgreSQL это одна настройка).
**Вопросы:** "What if the member has 0 visits left?" -> "`check_in` returns the error NO_VISITS_LEFT and no row is added." · "Why status instead of delete?" -> "To keep history and count no-shows and revenue."
**Plan week 13:** freeze membership / visit history queries for the dashboard / 50 test records.

---
## 4. Нижат · Testing, Analytics & Integration
**В таблице:** report: no-show report, statistics

**Что сделано:** страница Reports со статистикой и отчётом о неявках; 28 автотестов; письменный тест-репорт `docs/nizhat_week12_test_report.md`.
**Файлы:** `booking/views.py` (`report_view`), `booking/templates/booking/report.html`, `booking/tests.py`, `run_tests.bat`.

**Показать:**
1. Войти как `daniyar@gym.kz` -> отметить двух человек в Boxing как No-show.
2. Войти как `admin` -> Reports: 4 показателя сверху, в таблице No-show report у Boxing 2 неявки и процент, ниже Revenue by plan (по абонементу и способу оплаты).
3. Запустить `run_tests.bat`: `Ran 28 tests ... OK`. Показать, что имя теста начинается с владельца и номера требования.

**Говорить (EN):**
- "The no-show report counts bookings with status no-show for each class and the percent of all bookings. It shows which classes lose places."
- "Statistics: active memberships, visits today, class bookings, payments waiting for cash, revenue by plan and by payment method."
- "We have 28 automated tests, 15 are new this week: payment, cash, one visit per day, visits limit, roles, pages, languages, delete account."

**Не говорить:** что есть графики (пока таблицы и числа); что отчёт за выбранный период (он за всё время).
**Вопросы:** "How do you know the numbers are right?" -> "The tests create known data and compare the result. I also checked by hand: 2 no-shows of 5 bookings is 40 percent." · "What failed during testing?" -> "The hidden payment blocks were all visible on the checkout page. It was fixed in CSS."
**Plan week 13:** 10 new tests / test on a phone / defect log.

---
## 5. Асхат · Systems Analysis & Requirements
**В таблице:** usecase diagram / test 5 / add languages

**Что сделано:** use-case диаграмма, 5 ручных тест-кейсов, русские тексты всего интерфейса.
**Файлы:** `docs/use_case_diagram.svg`, `docs/askhat_week12_usecases_tests_languages.md`, `booking/i18n.py` (словарь `RU`).

**Сделать до пары (5 минут):** результаты 5 тест-кейсов уже вписаны в твой файл. Прочитай их и повтори сам TC-1 и TC-5, чтобы показать вживую.

**Показать:**
1. Диаграмму: 5 акторов, 15 use cases.
2. Таблицу 5 тест-кейсов с результатами.
3. На сайте нажать RU: меню, кнопки, сообщения, названия занятий и даты на русском. В поиске набрать «йога». Нажать EN.
4. Открыть `booking/i18n.py`: одна строка = один перевод.

**Говорить (EN):**
- "Compared with last week we have two new actors: front desk and trainer. The front desk checks members in and accepts cash."
- "I wrote requirements FR-12 to FR-17 with acceptance criteria and tested five cases by hand, all five passed."
- "The Russian texts are in one dictionary. The switch saves the language in the session."

**Не говорить:** что есть казахский язык (нет). Если админ добавит новое занятие, его название будет как введено, пока в словарь не добавят строку.
**Вопросы:** "Why is cash a separate use case?" -> "Because another actor finishes it: the front desk accepts the money and activates the membership."
**Plan week 13:** competitive analysis (3 competitors) / acceptance criteria for new functions / Kazakh language.

---
## Общее: чего не говорить никому
- Не обещать то, чего нет в коде: настоящая оплата, деплой, приложение в App Store, графики.
- Не говорить "я не знаю, это делал другой" про свою часть. Скажи, что делает функция, и покажи её в файле.
- Про ИИ честно. По правилам курса AI assisted development разрешён, если ты проверил, протестировал и можешь объяснить. Формулировка: "Part of the code was generated with AI. I reviewed it, ran it, tested these cases and I can explain how it works." И назови, что именно ты проверял.

## Строки для таблицы учителя (Plan week 13)
| Member | Plan week 13 |
|---|---|
| Radmir | mobile PWA version / statistics dashboard |
| Bakhyt | deploy public link / login attempts limit |
| Ruslan | freeze membership / visit history queries / 50 test records |
| Askhat | competitive analysis / acceptance criteria / Kazakh language |
| Nizhat | 10 new tests / phone test / defect log |
