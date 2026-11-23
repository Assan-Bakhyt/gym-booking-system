# Week 13 · отчёт команды 10 · Gym Booking System (QUAT gym)

Пара: понедельник, 16:00. Учитель спрашивает каждого: что сделал, покажи, объясни, что на следующую неделю.
Правило курса: часть, которую ты не можешь объяснить, не засчитывают. Прочитай свой раздел и свой файл в `docs/` до пары.

## Задачи из таблицы учителя (Plan week 13)
| Участник | В таблице | Что сделано | Файл с объяснением |
|---|---|---|---|
| Радмир | if payment is cancelled / mobile version / ai | лист ожидания при отмене, отмена оплаты и возврат, новый дизайн в стиле Invictus + PWA, AI-тренер | `radmir_week13_*.md` |
| Бахыт | gamification / deployd / limited password attempts | лимит попыток пароля, огоньки + стрик + уровни + рейтинг, деплой на Oracle | `bakhyt_week13_*.md` |
| Руслан | staff account / interface of admin panel | аккаунты персонала (тренер, кассир, менеджер), отметка явки по скану пропуска | `ruslan_week13_*.md` |
| Асхат | 2 add languages / ai research / prompt engineering | казахский и китайский, Excel-таблица упражнений, промпт для AI | `askhat_week13_*.md` |
| Нижат | user: attendance / statistics / dashboard / gamification | статистика участника (календарь, графики, вес), дашборд менеджера, отчёт тестов | `nizhat_week13_*.md` |

## Как запустить
1. `git pull` (или скачать ZIP). 2. `reset_data.bat` (новые тестовые данные с историей посещений), потом `run.bat`.
3. Логины: `LOGINS.md`, пароль `gym12345`, админ `admin / admin12345`. 4. `run_tests.bat`: 61 тест, в конце `OK`.
5. Телефон: открыть публичную ссылку (после деплоя Бахыта) -> "На экран Домой".

## Командная часть (Радмир, 30 секунд)
- Stage: **Working system**, Status: **On track**.
- EN: "This week we did every task from the sheet. The main new things: a waiting list when somebody cancels, refunds, attendance by the pass scan, staff accounts, gamification with flames like Invictus GO, statistics, four languages, an AI coach, and the app can be installed on a phone. All with tests: 61 automated tests pass."

## Порядок показа (5-7 минут)
Радмир (дизайн + телефон, лист ожидания) -> Бахыт (пароль, огоньки) -> Руслан (персонал, скан = явка) -> Нижат (статистика, дашборд) -> Асхат (языки, Excel, промпт) -> Радмир (AI-тренер на этих данных).

---
## 1. Радмир
**Показать:**
1. Телефон (или узкое окно): нижний стеклянный бар (Liquid Glass): Главная · Занятия · Пропуск · Огоньки · Профиль.
2. Пропуск: штрихкод на весь экран. Выключить интернет -> пропуск всё равно открывается (PWA, service worker).
3. Лист ожидания: войти `member13@gym.kz` -> Pilates (2/2 мест) -> "Встать в лист ожидания". Войти `member10@gym.kz` -> Мои записи -> отменить Pilates. Первый в очереди (`member12`) записан автоматически, у него колокольчик с уведомлением.
4. Возврат: `member18@gym.kz` купить картой -> Профиль -> Мой абонемент -> "Отменить и вернуть деньги".
5. Тренировки: план Push / Pull / Legs по цели, кнопка QUAT Coach.

**Говорить (EN):** "When a member cancels, the place goes to the first person in the queue in the same database transaction, and he gets a notification. A refund is possible within 3 days if the membership was not used: the payment becomes refunded and the future bookings are cancelled. The app is a PWA: manifest plus service worker, so it installs on the phone and the pass works offline. The AI coach uses only exercises from Askhat's table."

**Не говорить:** что деньги реально возвращаются (оплата демо, меняется статус); что есть push-уведомления (уведомления внутри приложения).

## 2. Бахыт
**Показать:** 5 раз неверный пароль для `member1@gym.kz` -> "осталось попыток", потом блок 5 минут с таймером. /admin/ -> Login attempts -> действие Unlock. Огоньки: вкладка "Огоньки" у `member1`: 33 огонька, стрик, рейтинг мужчины / женщины. Деплой: ссылка или файлы `deploy/`.
**Говорить (EN):** "Every login try is a row in LoginAttempt. Five wrong passwords in a row lock the email for five minutes, even for the correct password; the check is in an authentication backend, so it also protects the admin login. Flames are rows in FlameEvent: plus one for a gym day, plus one for a class, plus two for the weekly goal. The total, the streak and the rating are calculated from this table. The server is Oracle Cloud free tier: nginx, gunicorn, systemd, HTTPS by Let's Encrypt."
**Не говорить:** что рейтинг сам выдаёт призы (менеджер выдаёт по списку на странице отчётов).

## 3. Руслан
**Показать:** `admin` -> Персонал -> добавить кассира -> показать временный пароль -> войти им -> система требует новый пароль. Заблокировать. Потом: `reception@gym.kz` сканирует `member2@gym.kz` (код 10000005) -> у тренера `daniyar@gym.kz` в Boxing у этого человека стало "пришёл · скан пропуска".
**Говорить (EN):** "The manager creates staff accounts in one transaction: user, profile with the role and, for a trainer, a Trainer row. The temporary password is shown once and stored only as a hash. Attendance: the teacher's idea, the pass scan means the member came. Classes within two hours of the scan become attended, and when a class ends without a scan it becomes no-show automatically. The trainer can still change it, and we store who set it."

## 4. Нижат
**Показать:** `member1` -> Профиль: календарь активности (огонёк = день в зале, точка = занятие, красная рамка = неявка), кольца, плитки месяца, график 12 недель, график веса. `admin` -> Отчёты: посещения по дням, загруженные часы, заполняемость и явка по занятиям, победители сезона. `run_tests.bat`.
**Говорить (EN):** "Statistics are not stored, every number is a query over visits, bookings, flames and payments, so they never disagree with the data. Only the weight history is a new table, because the profile keeps only the current weight. 61 tests pass, the test report is in docs."

## 5. Асхат
**Показать:** переключить EN / RU / KZ / 中文, поиск "瑜伽" находит Yoga. Excel `docs/ai_research/AI_Research_Exercises.xlsx`: листы по целям, звёзды. Промпт: `booking/ai_prompts.py`.
**Говорить (EN):** "I added Kazakh and Chinese dictionaries: 449 texts and 69 rules each, a test checks that every language has every text. The AI research table rates 45 exercises from 1 to 5 for four goals with four criteria. The prompt went through three versions: the final one gives the AI only our exercise list, member data, a beginner rule, a safety rule and a word limit."
**Не говорить:** что оценки упражнений научно точные (это учебная оценка по общим рекомендациям ACSM).

---
## Plan week 14 (для таблицы)
| Участник | Plan week 14 |
|---|---|
| Радмир | UI fixes after feedback / push notifications / final demo flow |
| Бахыт | security test: CSRF, roles, SQL injection / monitoring of the server |
| Руслан | ERD of all 14 tables / backup and restore / data flow |
| Асхат | feedback of 3 real users / competitors analysis with Invictus GO / final slides |
| Нижат | regression test report / test on 2 phones / defect list |
