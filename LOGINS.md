# Logins · Gym Booking System (test data) · Week 12

Site: http://127.0.0.1:8000 · Admin panel: http://127.0.0.1:8000/admin · password for everyone except admin: gym12345

| Role | Login | Opens after login | What to show |
|---|---|---|---|
| Member (active, unlimited) | member1@gym.kz | My pass | barcode, 3 past gym visits, book Yoga (last place 14/15 -> 15/15) |
| Member (12 visits plan) | member3@gym.kz | My pass | "Visits left 12", goes down by one per day at the front desk |
| Member without membership | member18@gym.kz | My pass | Choose a plan -> pay by Kaspi / card -> pass becomes active |
| Member waiting for cash | member20@gym.kz | My pass | "Waiting for cash payment", front desk activates it |
| Expired member | expired@gym.kz | My pass | booking rejected: "You need an active membership" |
| Trainer | daniyar@gym.kz | Attendance | only his classes; marks Boxing people attended / no-show |
| Trainer 2 | aliya@gym.kz | Attendance | sees Yoga and Pilates only |
| Front desk | reception@gym.kz | Front desk | scan barcode / type code or email, Check in, Cash accepted |
| Admin | admin / admin12345 | Reports | statistics, no-show report, admin panel (CRUD) |

Member code = 10000000 + user id, it is printed under the barcode on "My pass". At the front desk you can also type the email.
A USB barcode scanner works as a keyboard: it types the digits into the field and presses Enter.

## Demo in 3 minutes
1. Guest: home page -> Join. Fill the form (gender, height, weight, goal), pick "12 visits" -> Create account.
2. Checkout: choose Cash -> "Reserve and show barcode". My pass shows the barcode and "Waiting for cash payment".
3. Log in as reception@gym.kz -> type the new member's email -> "Cash accepted, activate" -> "Check in". Press Check in again: "Already counted today".
4. Log in as the new member: Visits left 11, "In the gym today". Classes -> Book CrossFit. My bookings -> Cancel.
5. member18@gym.kz: Profile -> Choose a plan -> Kaspi -> "I paid": active at once.
6. daniyar@gym.kz: mark a Boxing member as No-show. admin: Reports shows the no-show and revenue by plan.
7. member1 opens /desk/ : "No access" (403).

Data broken? Close run.bat, run reset_data.bat, wait for "Done", start run.bat again.
