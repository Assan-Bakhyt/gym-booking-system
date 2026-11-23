# Logins · Gym Booking System (test data) · Week 13

Site: http://127.0.0.1:8000 · Admin panel: /admin · password for everyone except admin: **gym12345**
Run `reset_data.bat` first: the test data now has 5 weeks of gym visits, past classes, flames, weights and a waiting list.

| Role | Login | Opens after login | What to show |
|---|---|---|---|
| Member, active, 33 flames, streak, weight history | member1@gym.kz | Home | Flames tab, Profile: calendar, rings, charts. Pass: barcode (works offline) |
| Member, 12 visits plan | member3@gym.kz | Home | "12 visits left", goes down by one per day at the front desk |
| Member in the waiting list of Pilates | member12@gym.kz | Home | My bookings: "#1 in queue" |
| Member booked in Pilates (full 2/2) | member10@gym.kz | Home | cancel Pilates -> member12 gets the place + notification |
| Member, active, not in Pilates | member13@gym.kz | Home | Pilates: "Join waiting list" |
| Member without membership | member18@gym.kz | Home | choose a plan -> card -> Profile -> My membership -> "Cancel and get money back" |
| Member waiting for cash | member20@gym.kz | Home | front desk activates or cancels the reservation |
| Expired member | expired@gym.kz | Home | booking rejected: "You need an active membership" |
| Trainer | daniyar@gym.kz | Attendance | Boxing today: marks come from the pass scan, can change by hand |
| Front desk / cashier | reception@gym.kz | Front desk | scan / type code (member2 = 10000005), Check in, cash |
| Manager | manager@gym.kz | Reports | dashboard, staff, admin panel (Managers group) |
| Admin | admin / admin12345 | Reports | everything, /staff/ to add staff |

Member code = 10000000 + user id, printed under the barcode. A USB barcode scanner works as a keyboard.
Login limit: 5 wrong passwords for one email = 5 minutes pause (admin: /admin/ -> Login attempts -> Unlock).

## Demo in 4 minutes
1. member13: Classes -> Pilates "Join waiting list" (#2). member10: My bookings -> cancel Pilates. member12: bell -> "You got a place in Pilates".
2. reception: type 10000005 -> Check in. daniyar: Attendance -> Boxing: that member is "attended · pass scan".
3. member1: Flames tab, Profile calendar. Switch RU / KZ / 中文.
4. admin: Staff -> add a cashier -> temporary password -> log in with it -> must set a new password.
5. Phone: open the public link -> Share -> Add to Home Screen -> the app opens without the browser bar.

Data broken? Close run.bat, run reset_data.bat, wait for "Done", start run.bat again.
