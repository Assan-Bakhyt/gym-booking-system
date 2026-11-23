# Week 13 · Bakhyt · Limited password attempts (FR-22)

## Problem
Without a limit a bot can try thousands of passwords for one email (brute force).

## Rule
| Situation | What happens |
|---|---|
| 1-2 wrong passwords | "Wrong email or password" |
| 3-4 wrong passwords | + "Attempts left before a 5 minute pause: N" |
| 5 wrong passwords in a row | email locked for 5 minutes, even the correct password is refused, the button shows a countdown |
| 30 wrong tries from one IP in 15 minutes | this IP is locked for 15 minutes (one computer trying many emails) |
| correct password | the count starts again |
| admin: /admin/ -> Login attempts -> action "Unlock" | the email can log in at once |

## Where it is stored
New table `booking_loginattempt`: username (typed email), ip, success, note, created_at. One row per try. Old rows stay as a security log.

## How it works
- `booking/security.py`: `LockoutBackend` checks the lock before the password is checked. It is set in `settings.AUTHENTICATION_BACKENDS`, so the limit also protects the Django admin login.
- Django signals `user_login_failed` / `user_logged_in` write every try into the table.
- `booking/views.py login_view`: shows the messages and the countdown.

## Tests
`test_bakhyt_FR22_five_wrong_passwords_lock_the_email`, `test_bakhyt_FR22_lock_ends_after_5_minutes_and_success_resets`, `test_bakhyt_FR22_admin_unlock`.
Tests use a faster hasher (same pbkdf2_sha256 algorithm, fewer rounds) only when `manage.py test` runs: 31 tests now take about 1 second instead of 1 minute.
