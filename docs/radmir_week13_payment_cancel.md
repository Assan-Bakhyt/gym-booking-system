# Week 13 · Radmir · If the payment is cancelled (FR-26)

Teacher's task for me: "if payment is cancelled". Three cases:

| Case | Who | Result |
|---|---|---|
| Cash reservation, the member changed his mind | member (Profile) or front desk (Desk page) | membership `cancelled`, payment `cancelled`, nothing to return. He can reserve again later |
| Paid by Kaspi / card, within 3 days, membership NOT used (no gym visit, no attended class) | member: Profile -> "Cancel and get money back" | membership `cancelled`, payment `refunded` + time, future class bookings cancelled, their places go to the waiting list, notification "Refund of 15000 KZT ..." |
| Paid, but older than 3 days or already used | nobody in the app | message why; only the manager can decide in /admin/ |
| Payment failed in Kaspi / card form | - | nothing is saved: Membership and Payment rows are created in ONE transaction only after a successful payment |

Why 3 days and "not used": the gym does not lose money on a membership that was used, and a member who bought by mistake gets the money back quickly. The numbers are constants in services.py (`REFUND_DAYS`).

## Where it is stored
- `booking_membership.status`: new value `cancelled` (migration 0007).
- `booking_payment.status`: paid / pending / cancelled / refunded; new column `refunded_at`.
- Revenue in the reports counts only `paid`, so a refund is removed from revenue automatically.
- Rows are never deleted: the history of the money stays.

Demo note: Kaspi and card are demo payments, so the refund is a status change. With a real provider `cancel_membership()` is the place to call its refund API.

## Tests
`test_radmir_FR26_refund_within_3_days_frees_places`, `..._no_refund_after_use_or_3_days`, `..._cash_reservation_cancel`.
