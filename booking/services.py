"""
Business rules of the system (one place for all rules).

  register_member()   Radmir  · password hashed by Django (PBKDF2-SHA256 + salt), min 8 chars, body data
  book_class()        Radmir  · transaction: lock the class, check membership, check places, save
  cancel_membership() Radmir  · (week 13) cancel a cash reservation or get the money back (3 days, not used)
  join_waitlist()     Radmir  · (week 13) class is full: stand in the queue
  promote_waitlist()  Radmir  · (week 13) a place became free: first in the queue is booked + notification
  cancel_booking()    Ruslan  · only own booking, only 'booked', not later than 2 hours before
  buy_membership()    Ruslan  · membership + payment in one transaction (Kaspi / card = paid, cash = pending)
  activate_cash()     Ruslan  · front desk takes cash, pending membership becomes active
  delete_account()    Ruslan  · user deletes the account: closed, future bookings cancelled, history stays
  check_in()          Ruslan  · front desk scans the barcode: one counted visit per day
                              (week 13) the scan also marks today's group classes as attended
  close_finished_classes() Ruslan · class ended: booked + scan that day = attended, no scan = no-show
  create_staff()      Ruslan  · admin creates a trainer / front desk / manager account with a temporary password
  set_staff_active()  Ruslan  · block / unblock a staff account
  reset_staff_password() Ruslan · new temporary password
  get_role()          Bakhyt  · member / trainer / reception / admin
  (week 13) Bakhyt: every new visit and attended class gives flames, see gamification.py
  mark_attendance()   Bakhyt  · trainer marks attended / no-show only in own classes
"""
import secrets
from datetime import timedelta

from django.contrib.auth.models import Group, Permission, User
from django.db import IntegrityError, transaction
from django.utils import timezone

from . import gamification
from .models import (Booking, ClassSession, GymVisit, MemberProfile, Membership, MembershipPlan, Notification, Payment,
                     Trainer, WaitlistEntry)


class BookingError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


# ---------------------------------------------------------------- Bakhyt: roles
def get_role(user):
    if not user.is_authenticated:
        return "guest"
    if user.is_superuser or user.is_staff:
        return "admin"
    profile = getattr(user, "profile", None)
    return profile.role if profile else "member"


# ---------------------------------------------------------------- Radmir: auth + hash
def register_member(full_name, email, password, phone="", gender="", height_cm=None, weight_kg=None, goal=""):
    email = (email or "").strip().lower()
    if len(password or "") < 8:
        raise BookingError("WEAK_PASSWORD", "Password must have at least 8 characters")
    if User.objects.filter(username=email).exists():
        raise BookingError("EMAIL_TAKEN", "This email is already registered")
    first, _, last = (full_name or "").partition(" ")
    user = User.objects.create_user(username=email, email=email, password=password,  # hashed here
                                    first_name=first, last_name=last)
    MemberProfile.objects.create(user=user, phone=phone, gender=gender, height_cm=height_cm,
                                 weight_kg=weight_kg, goal=goal)
    return user


def active_membership(user, day=None):
    """The membership that is valid on this day (today by default), or None."""
    day = day or timezone.localdate()
    return (Membership.objects.filter(user=user, status="active", start_date__lte=day, end_date__gte=day)
            .select_related("plan").order_by("-end_date").first())


# ---------------------------------------------------------------- Radmir: booking transaction
@transaction.atomic                       # all or nothing
def book_class(user, session_id):
    # 1. lock the class row: a second request for the same class waits here
    try:
        session = ClassSession.objects.select_for_update().get(pk=session_id)
    except ClassSession.DoesNotExist:
        raise BookingError("SESSION_NOT_FOUND", "Class not found")

    if session.start_time < timezone.now():
        raise BookingError("SESSION_IN_PAST", "This class has already started")

    # 2. active membership on the day of the class
    membership = active_membership(user, timezone.localtime(session.start_time).date())
    if not membership:
        raise BookingError("NO_ACTIVE_MEMBERSHIP", "You need an active membership to book")
    if membership.visits_left() == 0:
        raise BookingError("NO_VISITS_LEFT", "No visits left on your membership")

    # 3. capacity (cancelled bookings do not take a place)
    if session.bookings.filter(status="booked").count() >= session.capacity:
        raise BookingError("CLASS_FULL", "Class is full")

    # 4. save; Ruslan's constraint stops a double booking
    try:
        with transaction.atomic():
            return Booking.objects.create(user=user, session=session)
    except IntegrityError:
        raise BookingError("ALREADY_BOOKED", "You already booked this class")


# ---------------------------------------------------------------- Ruslan: cancel
CANCEL_DEADLINE = timedelta(hours=2)

@transaction.atomic
def cancel_booking(user, booking_id):
    try:
        b = Booking.objects.select_for_update().select_related("session").get(pk=booking_id)
    except Booking.DoesNotExist:
        raise BookingError("BOOKING_NOT_FOUND", "Booking not found")
    if b.user_id != user.id:
        raise BookingError("NOT_YOUR_BOOKING", "You can cancel only your own booking")
    if b.status != "booked":
        raise BookingError("CANNOT_CANCEL", "This booking cannot be cancelled")
    if b.session.start_time - timezone.now() < CANCEL_DEADLINE:
        raise BookingError("CANCEL_TOO_LATE", "Cancellation closes 2 hours before the class")
    b.status, b.cancelled_at = "cancelled", timezone.now()     # not deleted: history stays
    b.save()
    promote_waitlist(b.session_id)                              # Radmir: the free place goes to the queue
    return b


# ---------------------------------------------------------------- Ruslan: buy membership + payment
PAY_METHODS = ("kaspi", "card", "cash")

@transaction.atomic
def buy_membership(user, plan_id, method):
    """Membership row + Payment row are saved together or not at all.
    Kaspi / card: paid at once (demo payment), membership is active.
    Cash: membership waits as 'pending' until the front desk takes the money."""
    if method not in PAY_METHODS:
        raise BookingError("BAD_METHOD", "Choose a payment method")
    try:
        plan = MembershipPlan.objects.get(pk=plan_id, is_active=True)
    except (MembershipPlan.DoesNotExist, ValueError, TypeError):
        raise BookingError("PLAN_NOT_FOUND", "Plan not found")
    User.objects.select_for_update().get(pk=user.pk)          # two clicks at once wait here
    today = timezone.localdate()
    if active_membership(user, today):
        raise BookingError("ALREADY_ACTIVE", "You already have an active membership")

    paid = method != "cash"
    values = dict(plan=plan, start_date=today, end_date=today + timedelta(days=plan.duration_days),
                  status="active" if paid else "pending")
    membership = Membership.objects.filter(user=user, status="pending").first()   # reuse an unpaid choice
    if membership:
        for key, value in values.items():
            setattr(membership, key, value)
        membership.save()
        membership.payments.all().delete()
    else:
        membership = Membership.objects.create(user=user, **values)
    Payment.objects.create(membership=membership, amount=plan.price, method=method,
                           status="paid" if paid else "pending")
    return membership


@transaction.atomic
def activate_cash(staff, membership_id):
    """Front desk took the cash: pending -> active, the period starts today."""
    try:
        m = Membership.objects.select_for_update().select_related("plan").get(pk=membership_id)
    except Membership.DoesNotExist:
        raise BookingError("MEMBERSHIP_NOT_FOUND", "Membership not found")
    if m.status != "pending":
        raise BookingError("NOT_PENDING", "This membership is not waiting for payment")
    today = timezone.localdate()
    if active_membership(m.user, today):
        raise BookingError("ALREADY_ACTIVE", "This member already has an active membership")
    m.status, m.start_date, m.end_date = "active", today, today + timedelta(days=m.plan.duration_days)
    m.save()
    m.payments.filter(status="pending").update(status="paid", method="cash")
    return m


# ---------------------------------------------------------------- Ruslan: entry to the gym by barcode
def find_member(code):
    """Barcode digits (8 digit member code) or email typed by hand."""
    code = (code or "").strip().lower()
    try:
        if "@" in code:
            return User.objects.select_related("profile").get(username=code, profile__role="member")
        return User.objects.select_related("profile").get(pk=int(code) - 10000000, profile__role="member")
    except (User.DoesNotExist, ValueError):
        raise BookingError("MEMBER_NOT_FOUND", "Member not found")


@transaction.atomic
def check_in(staff, code):
    """Returns (visit, counted). counted=False: the member already came today, the visit is not counted twice."""
    user = find_member(code)
    today = timezone.localdate()
    membership = active_membership(user, today)
    if not membership:
        raise BookingError("NO_ACTIVE_MEMBERSHIP", "No active membership. Entry is not allowed")
    visit = GymVisit.objects.filter(user=user, day=today).first()
    if visit:
        mark_by_scan(user)
        return visit, False
    if membership.visits_left() == 0:
        raise BookingError("NO_VISITS_LEFT", "No visits left on this membership")
    try:
        with transaction.atomic():
            visit, counted = GymVisit.objects.create(user=user, membership=membership, day=today, checked_by=staff), True
    except IntegrityError:                # two scans in the same second: the constraint keeps one row
        visit, counted = GymVisit.objects.get(user=user, day=today), False
    if counted:
        gamification.on_visit(visit)                            # Bakhyt: +1 flame, weekly goal
    mark_by_scan(user)
    return visit, counted


# ---------------------------------------------------------------- Ruslan (week 13): attendance from the pass scan
SCAN_BEFORE_CLASS = timedelta(hours=2)     # a scan up to 2 hours before the start counts for the class


def mark_by_scan(user):
    """The member scanned the pass: his classes that run now or start within 2 hours are 'attended'.
    The trainer does not need to call names any more. Returns how many bookings were marked."""
    now = timezone.now()
    n = 0
    for b in (Booking.objects.select_for_update().select_related("session")
              .filter(user=user, status="booked", session__start_time__lte=now + SCAN_BEFORE_CLASS,
                      session__start_time__date=timezone.localdate())):
        if b.session.start_time + timedelta(minutes=b.session.duration_min) >= now:
            b.status, b.attendance_source = "attended", "scan"
            b.save(update_fields=["status", "attendance_source"])
            gamification.on_booking_status(b)
            n += 1
    return n


@transaction.atomic
def close_finished_classes():
    """Runs when the trainer / report / front desk page opens and by `manage.py close_classes` on the server.
    Every 'booked' place of an ended class: scan that day -> attended, no scan -> no-show."""
    now = timezone.now()
    marked = {"attended": 0, "no-show": 0}
    for b in (Booking.objects.select_for_update().select_related("session")
              .filter(status="booked", session__start_time__lt=now)):
        end = b.session.start_time + timedelta(minutes=b.session.duration_min)
        if end > now:
            continue
        day = timezone.localtime(b.session.start_time).date()
        came = GymVisit.objects.filter(user_id=b.user_id, day=day).exists()
        b.status = "attended" if came else "no-show"
        b.attendance_source = "scan" if came else "auto"
        b.save(update_fields=["status", "attendance_source"])
        gamification.on_booking_status(b)
        marked[b.status] += 1
    WaitlistEntry.objects.filter(status="waiting", session__start_time__lt=now).update(status="expired", changed_at=now)
    return marked


# ---------------------------------------------------------------- Bakhyt: trainer marks attendance
@transaction.atomic
def mark_attendance(user, booking_id, status):
    if status not in ("attended", "no-show"):
        raise BookingError("BAD_STATUS", "Unknown status")
    try:
        b = Booking.objects.select_for_update().select_related("session__trainer").get(pk=booking_id)
    except Booking.DoesNotExist:
        raise BookingError("BOOKING_NOT_FOUND", "Booking not found")
    if get_role(user) != "admin" and b.session.trainer.user_id != user.id:
        raise BookingError("NOT_YOUR_CLASS", "You can mark attendance only in your own classes")
    if b.status == "cancelled":
        raise BookingError("CANNOT_MARK", "This booking was cancelled")
    b.status, b.attendance_source = status, "trainer"
    b.save()
    gamification.on_booking_status(b)                           # attended +1, no-show takes it back
    return b


# ---------------------------------------------------------------- Ruslan: user deletes the account
@transaction.atomic
def delete_account(user):
    """We do not erase the rows (payments and visits are needed for reports).
    The account is closed (cannot log in), future bookings are cancelled and the places become free."""
    future = Booking.objects.filter(user=user, status="booked", session__start_time__gt=timezone.now())
    sessions = list(future.values_list("session_id", flat=True))
    n = future.update(status="cancelled", cancelled_at=timezone.now())
    WaitlistEntry.objects.filter(user=user, status="waiting").update(status="left", changed_at=timezone.now())
    for session_id in sessions:                                 # Radmir: freed places go to the queue
        promote_waitlist(session_id)
    Membership.objects.filter(user=user, status="pending").update(status="expired")
    user.is_active = False
    user.save(update_fields=["is_active"])
    return n


# ---------------------------------------------------------------- Ruslan: staff accounts (week 13)
STAFF_ROLES = ("trainer", "reception", "admin")      # trainer / front desk (cashier) / manager


def temp_password():
    """10 characters, no similar looking letters (0/O, 1/l): easy to read from the screen."""
    abc = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(abc) for _ in range(10))


def managers_group():
    """Group with every permission of our app: a manager can work in /admin/ without being a superuser."""
    group, created = Group.objects.get_or_create(name="Managers")
    if created:
        group.permissions.set(Permission.objects.filter(content_type__app_label="booking"))
    return group


@transaction.atomic
def create_staff(admin, full_name, email, role, phone="", specialization=""):
    """User + profile (+ Trainer row for a trainer) in one transaction. Returns (user, temporary password)."""
    email = (email or "").strip().lower()
    full_name = (full_name or "").strip()
    if role not in STAFF_ROLES:
        raise BookingError("BAD_ROLE", "Choose a role")
    if not full_name or "@" not in email:
        raise BookingError("BAD_DATA", "Full name and email are required")
    if User.objects.filter(username=email).exists():
        raise BookingError("EMAIL_TAKEN", "This email is already registered")
    password = temp_password()
    first, _, last = full_name.partition(" ")
    user = User.objects.create_user(username=email, email=email, password=password, first_name=first, last_name=last)
    MemberProfile.objects.create(user=user, phone=phone[:20], role=role, must_change_password=True)
    if role == "trainer":
        Trainer.objects.create(full_name=full_name, phone=phone[:20], specialization=specialization[:50],
                               hire_date=timezone.localdate(), user=user)
    if role == "admin":
        user.is_staff = True                    # opens /admin/ and the reports
        user.save(update_fields=["is_staff"])
        user.groups.add(managers_group())
    return user, password


def _staff(user_id):
    try:
        return User.objects.select_related("profile").get(pk=user_id, profile__role__in=STAFF_ROLES)
    except User.DoesNotExist:
        raise BookingError("STAFF_NOT_FOUND", "Staff account not found")


def set_staff_active(admin, user_id, active):
    user = _staff(user_id)
    if user == admin:
        raise BookingError("SELF", "You cannot block your own account")
    user.is_active = bool(active)
    user.save(update_fields=["is_active"])
    return user


def reset_staff_password(admin, user_id):
    user = _staff(user_id)
    password = temp_password()
    user.set_password(password)
    user.save(update_fields=["password"])
    user.profile.must_change_password = True
    user.profile.save(update_fields=["must_change_password"])
    return user, password


# ---------------------------------------------------------------- Radmir (week 13): waiting list
def notify(user, text, kind="system", link=""):
    return Notification.objects.create(user=user, text=text, kind=kind, link=link)


def can_book(user, session):
    """Same membership rules as book_class(), without saving. Returns an error code or None."""
    membership = active_membership(user, timezone.localtime(session.start_time).date())
    if not membership:
        return "NO_ACTIVE_MEMBERSHIP"
    if membership.visits_left() == 0:
        return "NO_VISITS_LEFT"
    return None


@transaction.atomic
def join_waitlist(user, session_id):
    try:
        session = ClassSession.objects.select_for_update().get(pk=session_id)
    except ClassSession.DoesNotExist:
        raise BookingError("SESSION_NOT_FOUND", "Class not found")
    if session.start_time - timezone.now() < CANCEL_DEADLINE:
        # after this moment nobody can cancel, so a place cannot become free
        raise BookingError("QUEUE_CLOSED", "The waiting list closes 2 hours before the class")
    error = can_book(user, session)
    if error == "NO_ACTIVE_MEMBERSHIP":
        raise BookingError(error, "You need an active membership to book")
    if error:
        raise BookingError(error, "No visits left on your membership")
    if session.bookings.filter(user=user, status="booked").exists():
        raise BookingError("ALREADY_BOOKED", "You already booked this class")
    if session.bookings.filter(status="booked").count() < session.capacity:
        raise BookingError("HAS_PLACES", "There are free places. Just book the class")
    try:
        with transaction.atomic():
            return WaitlistEntry.objects.create(user=user, session=session)
    except IntegrityError:
        raise BookingError("ALREADY_WAITING", "You are already in the waiting list")


@transaction.atomic
def leave_waitlist(user, entry_id):
    n = WaitlistEntry.objects.filter(pk=entry_id, user=user, status="waiting").update(
        status="left", changed_at=timezone.now())
    if not n:
        raise BookingError("NOT_IN_QUEUE", "You are not in this waiting list")


@transaction.atomic
def promote_waitlist(session_id):
    """Fill free places from the queue, first come first served. Called after a cancel, after an account
    is closed and after the admin makes a class bigger. Returns the new bookings."""
    session = ClassSession.objects.select_for_update().get(pk=session_id)
    now = timezone.now()
    created = []
    if session.start_time <= now:
        return created
    for entry in session.waitlist.select_for_update().filter(status="waiting").select_related("user"):
        if session.bookings.filter(status="booked").count() >= session.capacity:
            break
        when = timezone.localtime(session.start_time)
        if session.bookings.filter(user=entry.user, status="booked").exists():
            entry.status, entry.changed_at = "left", now
            entry.save()
            continue
        if can_book(entry.user, session):
            entry.status, entry.changed_at = "expired", now          # membership ended while waiting
            entry.save()
            notify(entry.user, f"A place in {session.class_name} became free, but you have no active membership.",
                   "waitlist", "/plans/")
            continue
        booking = Booking.objects.create(user=entry.user, session=session)
        entry.status, entry.changed_at, entry.booking = "promoted", now, booking
        entry.save()
        notify(entry.user, f"You got a place in {session.class_name} on {when:%d.%m} at {when:%H:%M}. You are booked.",
               "waitlist", "/my/")
        created.append(booking)
    return created


# ---------------------------------------------------------------- Radmir (week 13): payment cancelled / refund
REFUND_DAYS = 3          # money back only within 3 days after the payment and only if the membership was not used


def refund_info(membership):
    """(allowed, reason). Used by the page to show the button and by cancel_membership() to check."""
    if membership.status == "pending":
        return True, ""
    if membership.status != "active":
        return False, "This membership cannot be cancelled"
    paid = membership.payments.filter(status="paid").order_by("-paid_at").first()
    if not paid:
        return False, "This membership cannot be cancelled"
    if timezone.now() - paid.paid_at > timedelta(days=REFUND_DAYS):
        return False, "Money back is possible only within 3 days after the payment"
    if membership.visits.exists() or Booking.objects.filter(
            user_id=membership.user_id, status="attended", session__start_time__date__gte=membership.start_date).exists():
        return False, "The membership was already used, money back is not possible"
    return True, ""


@transaction.atomic
def cancel_membership(user, membership_id, by_staff=None):
    """Member (or front desk for a cash reservation) cancels.
    pending (cash not paid yet) -> membership cancelled, payment cancelled, nothing to return.
    active, paid by Kaspi / card -> payment refunded (demo: the money goes back to the same card / Kaspi),
    future class bookings are cancelled and their places go to the waiting list."""
    try:
        m = Membership.objects.select_for_update().select_related("plan", "user").get(pk=membership_id)
    except Membership.DoesNotExist:
        raise BookingError("MEMBERSHIP_NOT_FOUND", "Membership not found")
    if by_staff is None and m.user_id != user.id:
        raise BookingError("NOT_YOURS", "This is not your membership")
    if by_staff is not None and m.status != "pending":
        raise BookingError("NOT_PENDING", "This membership is not waiting for payment")
    allowed, reason = refund_info(m)
    if not allowed:
        raise BookingError("CANNOT_REFUND", reason)
    now = timezone.now()
    was_paid = m.status == "active"
    m.status = "cancelled"
    m.save(update_fields=["status"])
    if was_paid:
        amount = sum(p.amount for p in m.payments.filter(status="paid"))
        m.payments.filter(status="paid").update(status="refunded", refunded_at=now)
        future = Booking.objects.filter(user=m.user, status="booked", session__start_time__gt=now)
        sessions = list(future.values_list("session_id", flat=True))
        future.update(status="cancelled", cancelled_at=now)
        for session_id in sessions:
            promote_waitlist(session_id)
        WaitlistEntry.objects.filter(user=m.user, status="waiting").update(status="left", changed_at=now)
        notify(m.user, f"Refund of {amount:.0f} KZT for {m.plan.name} is sent to the same card or Kaspi.", "payment", "/profile/")
    else:
        m.payments.filter(status="pending").update(status="cancelled")
        notify(m.user, f"Reservation of {m.plan.name} is cancelled.", "payment", "/plans/")
    return m, was_paid
