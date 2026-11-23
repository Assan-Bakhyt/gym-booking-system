"""Pages of the site · Radmir (all pages) · Bakhyt (role checks) · Nizhat (report)"""
from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from . import gamification, stats
from .i18n import RU
from .models import (Booking, ClassSession, GymVisit, MemberProfile, Membership, MembershipPlan, Notification, Payment,
                     Trainer, WaitlistEntry)
from .security import MAX_FAILS, WARN_FROM, attempts_left, client_ip, lock_seconds
from .services import (STAFF_ROLES, BookingError, activate_cash, active_membership, book_class, buy_membership,
                       cancel_booking, cancel_membership, check_in, close_finished_classes, create_staff, delete_account, find_member, get_role,
                       join_waitlist, leave_waitlist, mark_attendance, refund_info, register_member, reset_staff_password, set_staff_active)

HOME = {"member": "pass", "trainer": "trainer", "reception": "desk", "admin": "report"}


def role_required(*roles):
    """Bakhyt: page opens only for these roles (admin opens everything). Others get 403."""
    def deco(fn):
        @wraps(fn)
        def inner(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(f"{reverse('login')}?next={request.path}")
            role = get_role(request.user)
            if role != "admin" and role not in roles:
                return render(request, "booking/403.html", status=403)
            return fn(request, *args, **kwargs)
        return inner
    return deco


def to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def to_float(value):
    try:
        return round(float(str(value).replace(",", ".")), 1)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- classes (home)
def schedule(request):
    q = (request.GET.get("q") or "").strip()
    sessions = (ClassSession.objects.filter(start_time__gt=timezone.now())
                .select_related("trainer")
                .annotate(taken=Count("bookings", filter=Q(bookings__status="booked"))))
    found_trainers = found_plans = []
    if q:           # search over 3 entity types: classes, trainers, plans
        # a Russian word also finds English data: "йога" -> "Yoga" (dictionary from booking/i18n.py)
        words = [q] + [en for en, ru in RU.items() if q.lower() in ru.lower() and len(en) < 40]
        in_class, in_trainer, in_plan = Q(), Q(), Q()
        for w in words:
            in_class |= Q(class_name__icontains=w) | Q(trainer__full_name__icontains=w) | Q(room__icontains=w)
            in_trainer |= Q(full_name__icontains=w) | Q(specialization__icontains=w)
            in_plan |= Q(name__icontains=w)
        sessions = sessions.filter(in_class)
        found_trainers = Trainer.objects.filter(in_trainer)
        found_plans = MembershipPlan.objects.filter(in_plan, is_active=True)
    sessions = list(sessions)
    for s in sessions:
        s.pct = min(100, round(100 * s.taken / s.capacity))
        s.full = s.taken >= s.capacity
    my_ids, my_queue = set(), {}
    if request.user.is_authenticated:
        my_ids = set(request.user.bookings.filter(status="booked").values_list("session_id", flat=True))
        my_queue = {e.session_id: e for e in request.user.waitlist.filter(status="waiting")}
    waiting = dict(WaitlistEntry.objects.filter(status="waiting").values("session_id")
                   .annotate(n=Count("id")).values_list("session_id", "n"))
    for s in sessions:                       # Radmir (week 13): waiting list on a full class
        s.waiting = waiting.get(s.id, 0)
        s.queue = my_queue.get(s.id)
        s.queue_open = s.start_time - timezone.now() >= timedelta(hours=2)
    return render(request, "booking/schedule.html", {
        "sessions": sessions, "my_ids": my_ids, "q": q, "found_trainers": found_trainers, "found_plans": found_plans,
        "plans": MembershipPlan.objects.filter(is_active=True).order_by("price")})


# ---------------------------------------------------------------- auth
def register_view(request):
    plans = MembershipPlan.objects.filter(is_active=True).order_by("price")
    if request.method == "POST":
        p = request.POST
        try:
            user = register_member(p.get("full_name"), p.get("email"), p.get("password"), p.get("phone", ""),
                                   gender=p.get("gender", "") if p.get("gender") in ("m", "f") else "",
                                   height_cm=to_int(p.get("height_cm")), weight_kg=to_float(p.get("weight_kg")),
                                   goal=p.get("goal", "") if p.get("goal") in dict(MemberProfile.GOAL) else "")
            login(request, user)
            stats.log_weight(user, user.profile.weight_kg)        # Nizhat: first point of the weight chart
            messages.success(request, "Account created. You are logged in.")
            plan_id = to_int(p.get("plan"))
            if plan_id:
                return redirect("checkout", plan_id=plan_id)
            return redirect("plans")
        except BookingError as e:
            messages.error(request, e.message)
    return render(request, "booking/register.html", {"plans": plans, "goals": MemberProfile.GOAL,
                                                     "picked": to_int(request.GET.get("plan")), "form": request.POST})


def login_view(request):
    wait = 0
    if request.method == "POST":
        email = (request.POST.get("email") or "").strip().lower()
        wait = lock_seconds(email, client_ip(request))          # Bakhyt: brute force limit
        if wait:
            messages.error(request, f"Too many wrong passwords. Try again in {wait // 60}:{wait % 60:02d}")
        else:
            user = authenticate(request, username=email, password=request.POST.get("password"))
            if user:
                login(request, user)
                if getattr(getattr(user, "profile", None), "must_change_password", False):
                    return redirect("password_change")          # Ruslan: staff with a temporary password
                return redirect(request.GET.get("next") or HOME.get(get_role(user), "schedule"))
            messages.error(request, "Wrong email or password")
            left = attempts_left(email)
            wait = lock_seconds(email, client_ip(request))
            if wait:
                messages.error(request, f"Too many wrong passwords. Try again in {wait // 60}:{wait % 60:02d}")
            elif left <= MAX_FAILS - WARN_FROM:
                messages.error(request, f"Attempts left before a 5 minute pause: {left}")
    return render(request, "booking/login.html", {"wait": wait, "email": request.POST.get("email", "")})


def logout_view(request):
    logout(request)
    return redirect("schedule")


# ---------------------------------------------------------------- group classes: book / cancel
@login_required
def book_view(request, session_id):
    if request.method == "POST":
        try:
            book_class(request.user, session_id)
            messages.success(request, "Booked! See you at the class.")
        except BookingError as e:
            messages.error(request, e.message)
            if e.code == "NO_ACTIVE_MEMBERSHIP":
                return redirect("plans")
            if e.code == "CLASS_FULL":
                messages.info(request, "You can join the waiting list. If somebody cancels, you are booked automatically.")
    return redirect("schedule")


# ---------------------------------------------------------------- Radmir (week 13): waiting list, notifications
@login_required
def waitlist_join_view(request, session_id):
    if request.method == "POST":
        try:
            e = join_waitlist(request.user, session_id)
            messages.success(request, f"You are number {e.position()} in the waiting list. We will notify you.")
        except BookingError as e:
            messages.error(request, e.message)
            if e.code == "NO_ACTIVE_MEMBERSHIP":
                return redirect("plans")
    return redirect(request.POST.get("back") or "schedule")


@login_required
def waitlist_leave_view(request, entry_id):
    if request.method == "POST":
        try:
            leave_waitlist(request.user, entry_id)
            messages.success(request, "You left the waiting list.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect(request.POST.get("back") or "my_bookings")


@login_required
def notifications_view(request):
    items = list(request.user.notifications.all()[:50])
    request.user.notifications.filter(read_at__isnull=True).update(read_at=timezone.now())   # opened = read
    return render(request, "booking/notifications.html", {"items": items})


@login_required
def cancel_view(request, booking_id):
    if request.method == "POST":
        try:
            cancel_booking(request.user, booking_id)
            messages.success(request, "Booking cancelled. The place is free again.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect("my_bookings")


@login_required
def my_bookings(request):
    queue = list(request.user.waitlist.filter(status="waiting", session__start_time__gt=timezone.now())
                 .select_related("session", "session__trainer"))
    return render(request, "booking/my_bookings.html", {
        "bookings": request.user.bookings.select_related("session", "session__trainer").order_by("-session__start_time"),
        "queue": queue})


# ---------------------------------------------------------------- membership: plans, checkout
def plans_view(request):
    current = pending = None
    if request.user.is_authenticated:
        current = active_membership(request.user)
        pending = Membership.objects.filter(user=request.user, status="pending").select_related("plan").first()
    return render(request, "booking/plans.html", {
        "plans": MembershipPlan.objects.filter(is_active=True).order_by("price"), "current": current, "pending": pending})


@login_required
def checkout_view(request, plan_id):
    plan = MembershipPlan.objects.filter(pk=plan_id, is_active=True).first()
    if not plan:
        messages.error(request, "Plan not found")
        return redirect("plans")
    if request.method == "POST":
        try:
            m = buy_membership(request.user, plan.id, request.POST.get("method"))
            if m.status == "active":
                messages.success(request, "Payment accepted. Membership is active.")
            else:
                messages.success(request, "Almost done. Show your barcode at the front desk and pay in cash.")
            return redirect("pass")
        except BookingError as e:
            messages.error(request, e.message)
            if e.code == "ALREADY_ACTIVE":
                return redirect("pass")
    return render(request, "booking/checkout.html", {"plan": plan})


# ---------------------------------------------------------------- member: pass (barcode), profile, extra tabs
@role_required("member")
def pass_view(request):
    profile, _ = MemberProfile.objects.get_or_create(user=request.user)
    membership = active_membership(request.user)
    today = timezone.localdate()
    return render(request, "booking/pass.html", {
        "profile": profile, "membership": membership,
        "pending": Membership.objects.filter(user=request.user, status="pending").select_related("plan").first(),
        "left": membership.visits_left() if membership else None,
        "used": membership.visits_used() if membership else 0,
        "days_left": (membership.end_date - today).days if membership else 0,
        "in_today": GymVisit.objects.filter(user=request.user, day=today).exists(),
        "visits": request.user.visits.all()[:7],
        "game": gamification.summary(request.user),               # Bakhyt: flames, streak, level
        "next_booking": request.user.bookings.filter(status="booked", session__start_time__gt=timezone.now())
                               .select_related("session").order_by("session__start_time").first()})


@login_required
def profile_view(request):
    profile = getattr(request.user, "profile", None)
    if request.method == "POST" and profile:
        p = request.POST
        first, _, last = (p.get("full_name") or "").strip().partition(" ")
        request.user.first_name, request.user.last_name = first, last
        request.user.save()
        profile.phone = p.get("phone", "")[:20]
        profile.gender = p.get("gender") if p.get("gender") in ("m", "f") else ""
        profile.height_cm, profile.weight_kg = to_int(p.get("height_cm")), to_float(p.get("weight_kg"))
        profile.goal = p.get("goal") if p.get("goal") in dict(MemberProfile.GOAL) else ""
        profile.save()
        stats.log_weight(request.user, profile.weight_kg)            # Nizhat: weight history
        messages.success(request, "Profile saved.")
        return redirect("profile")
    membership = active_membership(request.user)
    refund_ok, refund_reason = refund_info(membership) if membership else (False, "")
    return render(request, "booking/profile.html", {
        "profile": profile, "goals": MemberProfile.GOAL, "membership": membership,
        "refund_ok": refund_ok, "refund_reason": refund_reason,
        "left": membership.visits_left() if membership else None,
        "pending": Membership.objects.filter(user=request.user, status="pending").select_related("plan").first(),
        "history": Membership.objects.filter(user=request.user).select_related("plan").order_by("-start_date")[:5]})


@role_required("member")
def membership_cancel_view(request, membership_id):
    """Radmir (week 13): cancel a cash reservation or get the money back."""
    if request.method == "POST":
        try:
            m, was_paid = cancel_membership(request.user, membership_id)
            messages.success(request, "Membership cancelled. The money goes back to the same card or Kaspi."
                             if was_paid else "Reservation cancelled.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect("profile")


@role_required("member")
def delete_account_view(request):
    """Ruslan: the member deletes the account from the profile page."""
    if request.method == "POST":
        delete_account(request.user)
        logout(request)
        messages.success(request, "Your account is closed. Future bookings were cancelled.")
    return redirect("schedule")


def trainers_view(request):
    trainers = Trainer.objects.all().order_by("full_name")
    now = timezone.now()
    for t in trainers:
        t.upcoming = t.sessions.filter(start_time__gt=now)[:4]
    return render(request, "booking/trainers.html", {"trainers": trainers})


@login_required
def workouts_view(request):
    return render(request, "booking/workouts.html", {"profile": getattr(request.user, "profile", None)})


# ---------------------------------------------------------------- trainer: own classes, attendance
@role_required("trainer")
def trainer_view(request):
    close_finished_classes()                  # Ruslan: ended classes get attended / no-show from the scans
    sessions = ClassSession.objects.filter(start_time__gt=timezone.now() - timedelta(days=1)).select_related("trainer")
    if get_role(request.user) != "admin":
        sessions = sessions.filter(trainer__user=request.user)      # only own classes
    for s in sessions:
        s.people = s.bookings.exclude(status="cancelled").select_related("user").order_by("booked_at")
    return render(request, "booking/trainer.html", {"sessions": sessions})


@role_required("trainer")
def mark_view(request, booking_id):
    if request.method == "POST":
        try:
            b = mark_attendance(request.user, booking_id, request.POST.get("status"))
            messages.success(request, f"{b.user.get_full_name() or b.user.username}: {b.status}")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect("trainer")


# ---------------------------------------------------------------- front desk: scan barcode, entry, cash
@role_required("reception")
def desk_view(request):
    code = (request.GET.get("code") or "").strip()
    member = membership = pending = None
    in_today = False
    today = timezone.localdate()
    if code:
        try:
            member = find_member(code)
            membership = active_membership(member)
            pending = Membership.objects.filter(user=member, status="pending").select_related("plan").first()
            in_today = GymVisit.objects.filter(user=member, day=today).exists()
        except BookingError as e:
            messages.error(request, e.message)
    return render(request, "booking/desk.html", {
        "code": code, "member": member, "membership": membership, "pending": pending, "in_today": in_today,
        "left": membership.visits_left() if membership else None,
        "today_visits": GymVisit.objects.filter(day=today).select_related("user", "membership__plan").order_by("-checked_at"),
        "waiting": Membership.objects.filter(status="pending").select_related("user", "plan")})


@role_required("reception")
def desk_checkin(request):
    code = request.POST.get("code", "")
    if request.method == "POST":
        try:
            visit, counted = check_in(request.user, code)
            name = visit.user.get_full_name() or visit.user.username
            if counted:
                messages.success(request, f"{name}: entry allowed. Visit counted for today.")
            else:
                messages.success(request, f"{name}: entry allowed. Already counted today, no new visit.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect(f"{reverse('desk')}?code={code}")


@role_required("reception")
def desk_cancel(request, membership_id):
    """Radmir (week 13): the member changed his mind at the front desk, the cash reservation is cancelled."""
    code = request.POST.get("code", "")
    if request.method == "POST":
        try:
            cancel_membership(request.user, membership_id, by_staff=request.user)
            messages.success(request, "Reservation cancelled.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect(f"{reverse('desk')}?code={code}")


@role_required("reception")
def desk_activate(request, membership_id):
    code = request.POST.get("code", "")
    if request.method == "POST":
        try:
            m = activate_cash(request.user, membership_id)
            messages.success(request, f"Cash accepted. {m.plan.name} is active until {m.end_date:%d.%m.%Y}.")
        except BookingError as e:
            messages.error(request, e.message)
    return redirect(f"{reverse('desk')}?code={code}")


# ---------------------------------------------------------------- admin: reports
@staff_member_required
def report_view(request):
    """Nizhat: which classes lose places because people book and do not come + basic statistics."""
    close_finished_classes()
    rows = (ClassSession.objects.values("class_name")
            .annotate(total=Count("bookings", filter=~Q(bookings__status="cancelled")),
                      no_shows=Count("bookings", filter=Q(bookings__status="no-show")),
                      cancelled=Count("bookings", filter=Q(bookings__status="cancelled")))
            .order_by("-no_shows"))
    for r in rows:
        r["pct"] = round(100 * r["no_shows"] / r["total"], 1) if r["total"] else 0
    revenue = (Payment.objects.filter(status="paid").values("membership__plan__name", "method")
               .annotate(n=Count("id"), total=Sum("amount")).order_by("-total"))
    return render(request, "booking/report.html", {
        "rows": rows, "revenue": revenue,
        "visits_today": GymVisit.objects.filter(day=timezone.localdate()).count(),
        "active_members": Membership.objects.filter(status="active", end_date__gte=timezone.localdate()).count(),
        "pending_cash": Membership.objects.filter(status="pending").count(),
        "bookings_active": Booking.objects.filter(status="booked").count()})


# ---------------------------------------------------------------- language switch EN / RU (texts: Askhat, booking/i18n.py)
def set_lang(request, code):
    request.session["lang"] = "ru" if code == "ru" else "en"
    back = request.META.get("HTTP_REFERER") or ""
    return redirect(back if back.startswith(("http://" + request.get_host(), "https://" + request.get_host())) else "schedule")


# ---------------------------------------------------------------- Ruslan: staff accounts (admin only)
STAFF_LABEL = {"trainer": "Trainer", "reception": "Front desk / cashier", "admin": "Manager"}


@role_required()                     # no roles listed = only the admin
def staff_view(request):
    created = None
    if request.method == "POST":
        p = request.POST
        try:
            user, password = create_staff(request.user, p.get("full_name"), p.get("email"), p.get("role"),
                                          p.get("phone", ""), p.get("specialization", ""))
            created = {"user": user, "password": password, "role": STAFF_LABEL[user.profile.role]}
            messages.success(request, "Staff account created.")
        except BookingError as e:
            messages.error(request, e.message)
    role = request.GET.get("role", "")
    staff = (User.objects.filter(profile__role__in=STAFF_ROLES).select_related("profile", "trainer")
             .order_by("-is_active", "profile__role", "first_name"))
    if role in STAFF_ROLES:
        staff = staff.filter(profile__role=role)
    counts = {r: User.objects.filter(profile__role=r, is_active=True).count() for r in STAFF_ROLES}
    for u in staff:
        u.role_label = STAFF_LABEL[u.profile.role]
    return render(request, "booking/staff.html", {
        "staff": staff, "created": created, "role": role, "counts": counts, "labels": STAFF_LABEL,
        "form": request.POST if request.method == "POST" and not created else {}})


@role_required()
def staff_action(request, user_id):
    if request.method == "POST":
        action = request.POST.get("action")
        try:
            if action in ("block", "unblock"):
                u = set_staff_active(request.user, user_id, action == "unblock")
                messages.success(request, f"{u.get_full_name()}: {'active' if u.is_active else 'blocked'}")
            elif action == "reset":
                u, password = reset_staff_password(request.user, user_id)
                return render(request, "booking/staff.html", {
                    "staff": [], "created": {"user": u, "password": password, "role": STAFF_LABEL[u.profile.role],
                                             "reset": True}, "labels": STAFF_LABEL, "counts": {}, "form": {}})
        except BookingError as e:
            messages.error(request, e.message)
    return redirect("staff")


@login_required
def password_change_view(request):
    """Ruslan: a staff member with a temporary password sets an own password (also open for everyone)."""
    if request.method == "POST":
        p = request.POST
        if not request.user.check_password(p.get("current", "")):
            messages.error(request, "Current password is wrong")
        elif len(p.get("new", "")) < 8:
            messages.error(request, "Password must have at least 8 characters")
        elif p.get("new") != p.get("again"):
            messages.error(request, "The two new passwords are different")
        elif p.get("new") == p.get("current"):
            messages.error(request, "The new password must be different from the temporary one")
        else:
            request.user.set_password(p["new"])
            request.user.save()
            update_session_auth_hash(request, request.user)          # stay logged in
            profile = getattr(request.user, "profile", None)
            if profile and profile.must_change_password:
                profile.must_change_password = False
                profile.save(update_fields=["must_change_password"])
            messages.success(request, "Password changed.")
            return redirect(HOME.get(get_role(request.user), "schedule"))
    return render(request, "booking/password_change.html")
