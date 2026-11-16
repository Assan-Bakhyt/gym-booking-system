"""python manage.py seed  ->  fresh test data (password for all test users: gym12345)"""
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from booking.models import Booking, ClassSession, GymVisit, Membership, MembershipPlan, Payment, Trainer
from booking.services import buy_membership, register_member


class Command(BaseCommand):
    help = "Create test data"

    def staff(self, name, email, role):
        u = register_member(name, email, "gym12345")
        u.profile.role = role
        u.profile.save()
        return u

    def handle(self, *args, **opts):
        GymVisit.objects.all().delete(); Booking.objects.all().delete(); Payment.objects.all().delete()
        Membership.objects.all().delete(); ClassSession.objects.all().delete(); Trainer.objects.all().delete()
        MembershipPlan.objects.all().delete(); User.objects.all().delete()

        monthly = MembershipPlan.objects.create(name="Monthly unlimited", price=15000, duration_days=30)
        v12 = MembershipPlan.objects.create(name="12 visits", price=10000, duration_days=30, visits_limit=12)
        MembershipPlan.objects.create(name="Year unlimited", price=150000, duration_days=365)

        aliya = Trainer.objects.create(full_name="Aliya Nurlanovna", specialization="Yoga, pilates", phone="+7 777 333 4455",
                                       user=self.staff("Aliya Nurlanovna", "aliya@gym.kz", "trainer"))
        dan = Trainer.objects.create(full_name="Daniyar Seitov", specialization="CrossFit, boxing", phone="+7 701 222 1100",
                                     user=self.staff("Daniyar Seitov", "daniyar@gym.kz", "trainer"))
        self.staff("Front Desk", "reception@gym.kz", "reception")

        now = timezone.localtime().replace(minute=0, second=0, microsecond=0)
        yoga = ClassSession.objects.create(trainer=aliya, class_name="Yoga", room="Hall A",
                                           start_time=now + timedelta(days=2, hours=3), capacity=15)
        cross = ClassSession.objects.create(trainer=dan, class_name="CrossFit", room="Hall B",
                                            start_time=now + timedelta(days=3, hours=4), capacity=12)
        boxing = ClassSession.objects.create(trainer=dan, class_name="Boxing", room="Hall B",
                                             start_time=now + timedelta(hours=1, minutes=30), capacity=10)
        ClassSession.objects.create(trainer=aliya, class_name="Pilates", room="Hall A",
                                    start_time=now + timedelta(days=4, hours=2), capacity=2)
        ClassSession.objects.create(trainer=dan, class_name="Functional", room="Hall B",
                                    start_time=now + timedelta(days=5, hours=1), capacity=12)

        today = date.today()
        users = []
        for i in range(1, 21):
            u = register_member(f"Member {i}", f"member{i}@gym.kz", "gym12345", f"+7 700 000 {i:04d}",
                                gender="f" if i % 2 == 0 else "m", height_cm=160 + i, weight_kg=55 + i, goal="fit")
            if i <= 17:                                        # 18, 19, 20 stay without an active membership
                buy_membership(u, (v12 if i == 3 else monthly).id, "kaspi" if i % 2 else "card")
            users.append(u)
        buy_membership(users[19], v12.id, "cash")              # member20: waits for cash at the front desk
        exp = register_member("Expired Member", "expired@gym.kz", "gym12345")
        Membership.objects.create(user=exp, plan=monthly, status="expired",
                                  start_date=today - timedelta(days=60), end_date=today - timedelta(days=30))

        m1 = users[0].memberships.get()
        m1.start_date = today - timedelta(days=6); m1.save()
        for d in (5, 3, 1):                                    # member1 already visited the gym 3 days
            GymVisit.objects.create(user=users[0], membership=m1, day=today - timedelta(days=d))

        for u in users[1:15]:                                  # Yoga: 14 of 15 taken (members 2..15)
            Booking.objects.create(user=u, session=yoga)
        for u in users[1:6]:                                   # Boxing (today): 5 people for the trainer to mark
            Booking.objects.create(user=u, session=boxing)
        for u in users[6:9]:
            Booking.objects.create(user=u, session=cross)

        User.objects.create_superuser("admin", "admin@gym.kz", "admin12345")
        self.stdout.write(self.style.SUCCESS(
            "Done. Member: member1@gym.kz · Trainer: daniyar@gym.kz · Front desk: reception@gym.kz "
            "(password gym12345) · Admin: admin / admin12345"))
