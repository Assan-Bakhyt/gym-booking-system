# Week 13 · Radmir · Waiting list and notifications (FR-25)

## Teacher's case
A class has 15 of 15 places. During the day somebody cancels, but the people who wanted to come saw "Full" and left. The place stays empty.

## Rules
| Step | What happens |
|---|---|
| Class is full | instead of "Full" the member sees **Join waiting list** and how many people wait |
| Join | allowed with an active membership (and visits left), not if already booked, only until 2 hours before the class |
| Queue order | by the time of joining: first come, first served. "In queue · #2" on the button and on My bookings |
| Somebody cancels (or closes the account, or the admin makes the class bigger) | in the SAME transaction the first person in the queue gets a booking and a notification "You got a place in Yoga on 25.11 at 19:00. You are booked." |
| First person has no membership any more | he is skipped (status expired, he gets a message), the next one gets the place |
| 2 hours before the class | cancelling is closed (2 hour rule), so the queue is closed too. After the start all waiting entries become expired |
| Leave queue | button on the class or on My bookings |

Why 2 hours: a cancel is possible only until 2 hours before the class. After that no place can become free, so waiting has no sense, and a person who is booked automatically still has 2 hours to come.

## Where it is stored
| Table | Columns |
|---|---|
| booking_waitlistentry (new) | user, session, status (waiting / promoted / left / expired), created_at (= queue order), changed_at, booking (the booking that was created) |
| booking_notification (new) | user, kind (waitlist / payment / system), text, link, created_at, read_at |
Constraint `uq_one_place_in_queue`: one waiting place per member per class (database level, like the booking constraint).

## Notifications
Bell in the header with the number of unread messages. Opening /notifications/ marks them read. Texts are translated by the language switch. Next step (not now): push notifications of the PWA.

## Code
`services.py`: `join_waitlist()`, `leave_waitlist()`, `promote_waitlist()` (locks the class row like `book_class`, so two cancels at once cannot give one place twice), called from `cancel_booking()`, `delete_account()`, admin capacity change.

## Tests
`test_radmir_FR25_cancel_gives_place_to_first_in_queue`, `..._queue_rules`, `..._member_without_membership_is_skipped`, `..._waitlist_in_browser`.
