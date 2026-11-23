# Week 13 · Nizhat · Member attendance and statistics (FR-19)

Teacher's task: "user: attendance / statistics / dashboard / gamification". Week 12 had a placeholder "Statistics · in development" on My pass. Now the numbers are real.

## Member statistics (`booking/stats.py`, shown on Profile -> My profile)
| Function | What the member sees |
|---|---|
| `month_calendar()` | activity calendar of a month (like Invictus): gym day, class attended, no-show, today; arrows to other months |
| `month_numbers()` | gym visits, classes attended, no-shows, attendance rate = attended / (attended + no-show), flames of the month |
| `weeks_chart()` | gym days per week, last 12 weeks (bar chart) |
| `year_chart()` | gym days per month of the year |
| `weight_chart()` | weight line from the weight history |
Gamification numbers (flames, streak, level, place) come from Bakhyt's `gamification.summary()`, the attendance marks from Ruslan's pass scan.

## Club dashboard for the manager (`club_dashboard()`, Reports page)
Visits per day (14 days), busiest hours by the scan time (30 days), fill rate and show rate by class, active and new members, revenue and refunds of the month, memberships that end in 7 days (people to call).

## Where it is stored
Statistics are NOT stored: every number is a query over GymVisit, Booking, FlameEvent, Payment, Membership. So the statistics cannot disagree with the real data.
One new table: `booking_weightlog` (user, day, weight_kg), because the profile keeps only the current weight and the history would be lost. A row is written when the member saves a weight at registration or in the profile; one row per day (constraint `uq_one_weight_per_day`, a second save the same day updates it).

## Tests
`test_nizhat_FR19_month_calendar_and_numbers`, `..._weeks_chart_and_weight_history`, `..._club_dashboard_numbers`.

## Dashboard page (/report/, manager)
6 counters (active memberships + new this month, in the gym today + 14 days, revenue and refunds of the month, memberships ending in 7 days, class bookings, waiting for cash), 2 bar charts (visits per day, busiest hours), class table with fill rate and show rate, no-show report, season winners (top 5 women / top 5 men from Bakhyt's rating), revenue by plan.
Test: `test_nizhat_FR19_dashboard_page`.
