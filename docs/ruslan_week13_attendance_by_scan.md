# Week 13 · Ruslan · Attendance from the pass scan (FR-24)

## Teacher's idea
The trainer called names at every class and pressed attended / no-show: slow. But every member scans the pass at the front desk anyway. Scan = he came.

## Rules
| When | What happens with "booked" places |
|---|---|
| Front desk scans the pass (`check_in`) | classes of this member that run now or start within 2 hours -> **attended**, source "pass scan" |
| Class ended (`close_finished_classes`) | member scanned the pass that day -> **attended**; no scan -> **no-show**, source "auto" |
| Trainer presses a button | his choice wins, source "trainer" (member came without a scan, scanner broken) |

`close_finished_classes` runs when the trainer page or the reports open, and on the server every 15 minutes: `python manage.py close_classes` (cron, see the deploy guide).

## Where it is stored
`booking_booking.status` (booked / attended / no-show / cancelled, as before) + new column `attendance_source` ("scan" / "auto" / "trainer", migration 0005). The visit itself is a row in `booking_gymvisit` (one per member per day).
Because of the source column the manager sees which marks are automatic and which were changed by hand.

## Result
- No-show report and statistics work without the trainer.
- No-shows feed the waiting list logic (a place that is not used) and the member statistics.

## Tests
`test_ruslan_FR24_scan_marks_class_attended`, `..._class_end_without_scan_is_no_show`, `..._trainer_can_still_change`.
