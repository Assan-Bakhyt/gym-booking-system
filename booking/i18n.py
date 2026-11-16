"""
Two languages: English (default) and Russian · Askhat (texts) + Radmir (switch in the header)

How it works: every page is written in English. If the visitor chose RU (saved in the session),
TranslateMiddleware takes the ready HTML and replaces each English text with the Russian one from RU below.
To translate a new text: add one line  "English text": "Русский текст"  to RU.
"""
import re

RU = {
    # navigation
    "Classes": "Занятия", "Trainers": "Тренеры", "My pass": "Мой пропуск", "Pass": "Пропуск", "Workouts": "Тренировки",
    "Profile": "Профиль", "Membership": "Абонемент", "My classes": "Мои занятия", "Schedule": "Расписание",
    "Front desk": "Ресепшн", "Desk": "Ресепшн", "Reports": "Отчёты", "Attendance": "Посещаемость", "Admin panel": "Админ-панель",
    "Log in": "Войти", "Log out": "Выйти", "Join": "Регистрация",
    # home
    "Train": "Тренируйся", "every day.": "каждый день.", "Pay once.": "Плати один раз.", "Stronger": "Сильнее",
    "One membership opens the gym floor and the group classes. Show your barcode at the front desk, book a class in two clicks.":
        "Один абонемент открывает тренажёрный зал и групповые занятия. Покажи штрихкод на ресепшене, запишись на занятие в два клика.",
    "Join the gym": "Вступить в клуб", "See plans": "Смотреть абонементы",
    "Group classes · booked separately from gym entry": "Групповые занятия · запись отдельно от входа в зал",
    "Search": "Найти", "Search: class, trainer, plan": "Поиск: занятие, тренер, абонемент", "Places": "Места",
    "Book": "Записаться", "Full": "Мест нет", "Booked ✓": "Записан ✓", "Log in to book": "Войди, чтобы записаться",
    "My bookings": "Мои записи", "Plans": "Абонементы", "Clear search": "Сбросить поиск",
    "Nothing found. Try another word.": "Ничего не найдено. Попробуй другое слово.",
    "No classes in the schedule yet.": "В расписании пока нет занятий.",
    # plans
    "Unlimited gym visits": "Безлимитные посещения зала", "Group classes included": "Групповые занятия включены",
    "Choose": "Выбрать", "Join with this plan": "Вступить с этим абонементом",
    "One active membership at a time. A visit is counted once per day: leave and come back as many times as you want.":
        "Одновременно действует один абонемент. Посещение считается один раз в день: выходи и возвращайся сколько угодно.",
    "Your membership": "Твой абонемент", "Open my pass": "Открыть пропуск", "Waiting for cash payment": "Ожидает оплаты наличными",
    "Monthly unlimited": "Месяц безлимит", "12 visits": "12 посещений", "Year unlimited": "Год безлимит",
    # login / register
    "Log": "Вход", "in.": "в клуб.", "Welcome": "Привет", "Email": "Email", "Password": "Пароль",
    "No account yet?": "Ещё нет аккаунта?", "Step 1 of 2 · account, then payment": "Шаг 1 из 2 · аккаунт, затем оплата",
    "About you": "О тебе", "Full name": "Имя и фамилия", "Phone": "Телефон",
    "Password · 8 characters or more": "Пароль · от 8 символов", "Body and goal": "Параметры и цель",
    "Optional. Used for your statistics and workout advice.": "Необязательно. Нужно для статистики и советов по тренировкам.",
    "Gender": "Пол", "Not set": "Не указано", "Male": "Мужской", "Female": "Женский", "Height, cm": "Рост, см",
    "Weight, kg": "Вес, кг", "Goal": "Цель", "Lose weight": "Похудеть", "Build muscle": "Набрать мышцы",
    "Stay fit": "Поддерживать форму", "Get stronger": "Стать сильнее",
    "Membership · you can pay right after": "Абонемент · оплатить можно сразу после", "Decide later": "Решу позже",
    "Create account": "Создать аккаунт", "Already a member?": "Уже есть аккаунт?",
    # checkout
    "Step 2 of 2 · your order": "Шаг 2 из 2 · твой заказ", "Change plan": "Сменить абонемент", "How do you pay?": "Как оплатить?",
    "QR or invoice": "QR или счёт", "Bank card": "Банковская карта", "Cash at the front desk": "Наличными на ресепшене",
    "by your barcode": "по твоему штрихкоду", "Kaspi.kz · demo": "Kaspi.kz · демо", "Bank card · demo": "Банковская карта · демо",
    "Open the Kaspi.kz app, scan the QR at the front desk or pay the invoice sent to your phone, then confirm here.":
        "Открой приложение Kaspi.kz, отсканируй QR на ресепшене или оплати счёт, отправленный на телефон, затем подтверди здесь.",
    "Card number": "Номер карты", "Expiry": "Срок", "Cash": "Наличные",
    "We reserve the plan. At the front desk show the barcode from \"My pass\": the administrator scans it, takes the cash and activates the membership.":
        "Мы бронируем абонемент. На ресепшене покажи штрихкод из «Моего пропуска»: администратор сканирует его, принимает наличные и активирует абонемент.",
    "Reserve and show barcode": "Забронировать и показать штрихкод",
    "Test payment. No real money is charged and card data is not saved.": "Тестовая оплата. Деньги не списываются, данные карты не сохраняются.",
    # pass
    "Show this at the front desk": "Покажи это на ресепшене", "QUAT gym · member": "QUAT gym · клиент",
    "waiting for payment": "ожидает оплаты", "no membership": "нет абонемента", "In the gym today": "Сегодня в зале",
    "Today is already counted. Come and go freely.": "Сегодняшний день уже засчитан. Входи и выходи свободно.",
    "Valid until": "Действует до", "Visits left": "Осталось посещений", "unlimited plan": "безлимитный абонемент",
    "Days visited": "Дней посещено", "one visit = one day": "одно посещение = один день",
    "Show the barcode at the front desk. After the payment the membership becomes active at once.":
        "Покажи штрихкод на ресепшене. После оплаты абонемент сразу станет активным.",
    "Pay online instead": "Оплатить онлайн", "No active membership": "Нет активного абонемента",
    "The barcode works after you choose a plan.": "Штрихкод заработает после выбора абонемента.", "Choose a plan": "Выбрать абонемент",
    "Next group class": "Следующее групповое занятие", "Last gym visits": "Последние посещения зала",
    "No visits yet. Your first scan at the front desk appears here.": "Посещений пока нет. Первый скан на ресепшене появится здесь.",
    "In development · week 13": "В разработке · неделя 13", "Statistics": "Статистика",
    "Visits by week, group classes attended, weight progress and other body numbers will be shown here.":
        "Здесь будут посещения по неделям, групповые занятия, прогресс веса и другие показатели.",
    # profile, bookings, trainers, workouts
    "Personal data": "Личные данные", "Save": "Сохранить", "Active": "Активен", "Unlimited gym visits": "Безлимитные посещения зала",
    "Show barcode": "Показать штрихкод", "History": "История", "My class bookings": "Мои записи на занятия",
    "All classes": "Все занятия", "Cancel": "Отменить", "No bookings yet": "Записей пока нет",
    "Cancellation closes 2 hours before the class.": "Отмена закрывается за 2 часа до занятия.",
    "No upcoming classes": "Ближайших занятий нет", "Classes of this trainer": "Занятия этого тренера",
    "Your goal": "Твоя цель", "Height": "Рост", "Weight": "Вес", "In development · week 14": "В разработке · неделя 14",
    "Exercises for your goal": "Упражнения под твою цель",
    "A selection of exercises and training advice built from your goal, height and weight will appear here.":
        "Здесь появится подборка упражнений и советы по тренировкам под твою цель, рост и вес.",
    "Update my data": "Обновить мои данные",
    # trainer, desk, reports
    "A trainer sees only own classes and marks who came.": "Тренер видит только свои занятия и отмечает, кто пришёл.",
    "Attended": "Пришёл", "No-show": "Не пришёл", "Nobody booked yet": "Пока никто не записался",
    "No classes assigned to you": "Тебе не назначены занятия",
    "Scan the barcode or type the code / email": "Отсканируй штрихкод или введи код / email", "Find member": "Найти клиента",
    "Plan": "Абонемент", "Check in": "Отметить вход", "Let in again": "Пропустить снова",
    "Already counted today. A second entry does not use a visit.": "Сегодня уже засчитано. Повторный вход не тратит посещение.",
    "Counts one visit for today.": "Засчитает одно посещение за сегодня.", "Cash payment": "Оплата наличными",
    "Cash accepted, activate": "Наличные приняты, активировать", "Nobody checked in yet": "Пока никто не отметился",
    "Waiting for cash": "Ждут оплаты наличными", "No pending payments": "Нет ожидающих оплат",
    "active": "активен", "waiting for cash": "ждёт наличные", "booked": "записан", "cancelled": "отменено",
    "attended": "пришёл", "no-show": "не пришёл",
    "Active memberships": "Активные абонементы", "Class bookings": "Записи на занятия", "No-show report": "Отчёт о неявках",
    "Trainers mark attended / no-show on the Attendance page.": "Тренеры отмечают явку на странице «Посещаемость».",
    "Class": "Занятие", "Bookings": "Записи", "No-shows": "Неявки", "No-show %": "Неявки %", "Cancelled": "Отменено",
    "Revenue by plan": "Выручка по абонементам", "Method": "Способ", "Payments": "Платежи", "Total": "Итого",
    "No payments yet": "Платежей пока нет", "Open admin panel (CRUD)": "Открыть админ-панель (CRUD)",
    "Error 403": "Ошибка 403", "No access": "Нет доступа", "Back to classes": "Назад к занятиям",
    # messages from the server
    "Account created. You are logged in.": "Аккаунт создан. Вход выполнен.", "Wrong email or password": "Неверный email или пароль",
    "Booked! See you at the class.": "Запись создана! Ждём на занятии.",
    "Booking cancelled. The place is free again.": "Запись отменена. Место снова свободно.",
    "Payment accepted. Membership is active.": "Оплата принята. Абонемент активен.",
    "Almost done. Show your barcode at the front desk and pay in cash.": "Почти готово. Покажи штрихкод на ресепшене и оплати наличными.",
    "Profile saved.": "Профиль сохранён.", "Password must have at least 8 characters": "Пароль должен быть не короче 8 символов",
    "This email is already registered": "Этот email уже зарегистрирован", "Class is full": "Мест нет",
    "You need an active membership to book": "Для записи нужен активный абонемент",
    "You already booked this class": "Ты уже записан на это занятие", "This class has already started": "Занятие уже началось",
    "Cancellation closes 2 hours before the class": "Отмена закрывается за 2 часа до занятия",
    "You already have an active membership": "У тебя уже есть активный абонемент",
    "No visits left on your membership": "Посещения по абонементу закончились", "Member not found": "Клиент не найден",
    "No active membership. Entry is not allowed": "Нет активного абонемента. Вход запрещён",
    "Choose a payment method": "Выбери способ оплаты",
}

# texts with a number inside
RULES = [
    (re.compile(r"^I paid (.+)$"), r"Я оплатил \1"), (re.compile(r"^Pay (.+)$"), r"Оплатить \1"),
    (re.compile(r"^(\d+) days · (\d+) gym visits, one per day · group classes included$"), r"\1 дней · \2 посещений зала, одно в день · групповые занятия включены"),
    (re.compile(r"^(\d+) days · unlimited gym visits · group classes included$"), r"\1 дней · безлимитные посещения зала · групповые занятия включены"),
    (re.compile(r"^(\d+) days left$"), r"осталось дней: \1"), (re.compile(r"^(\d+) days$"), r"\1 дней"),
    (re.compile(r"^(\d+) upcoming$"), r"ближайших: \1"), (re.compile(r"^of (\d+)$"), r"из \1"),
    (re.compile(r"^(\d+) gym visits · one visit = one day$"), r"\1 посещений зала · одно посещение = один день"),
    (re.compile(r"^(.+): entry allowed\. Visit counted for today\.$"), r"\1: вход разрешён. Посещение за сегодня засчитано."),
    (re.compile(r"^(.+): entry allowed\. Already counted today, no new visit\.$"), r"\1: вход разрешён. Сегодня уже засчитано, новое посещение не списано."),
    (re.compile(r"^Cash accepted\. (.+) is active until (.+)\.$"), r"Наличные приняты. Абонемент «\1» активен до \2."),
]

TEXT = re.compile(r">([^<>]+)<")
ATTR = re.compile(r'(placeholder|aria-label)="([^"]+)"')


def translate(text):
    core = text.strip()
    if not core:
        return text
    if core in RU:
        return text.replace(core, RU[core])
    for pattern, ru in RULES:
        if pattern.match(core):
            return text.replace(core, pattern.sub(ru, core))
    return text


def translate_html(html):
    html = TEXT.sub(lambda m: ">" + translate(m.group(1)) + "<", html)
    return ATTR.sub(lambda m: f'{m.group(1)}="{translate(m.group(2))}"', html)


class TranslateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (request.session.get("lang") == "ru" and not request.path.startswith("/admin")
                and response.get("Content-Type", "").startswith("text/html") and not response.streaming):
            response.content = translate_html(response.content.decode("utf-8")).encode("utf-8")
        return response
