# Week 13 · Bakhyt · Gamification: flames, streak, levels, season rating (FR-27)

Idea taken from the Invictus GO app (challenge "Fitness Burn"), only the parts that make sense for our gym.

## Why
Members who come regularly stay longer and buy the next membership. Flames give a small reward for every gym day, the streak keeps the habit, the monthly rating with prizes gives a goal.

## Rules
| Action | Flames | Limit |
|---|---|---|
| Gym visit (pass scanned) | +1 | once per day, the same "one visit per day" rule as GymVisit |
| Group class attended | +1 | taken back if the class becomes no-show |
| Weekly goal: 3 gym days Monday-Sunday | +2 | once per week |

- **Streak** = weeks in a row with the weekly goal. The current week does not break the streak until it ends.
- **Level** by all flames: Start 0 · Bronze 10 · Silver 30 · Gold 60 · Black 100.
- **Season** = calendar month. Rating by flames of the month, men and women separately (like Invictus: 5 women and 5 men). Top 5 + 5 get a free month, the manager gives it from the report page. In the rating only first name + first letter of the last name are shown (privacy).

What we did NOT take from Invictus and why: likes and friends (no social part in our system), bonus money (no loyalty program), Apple Health (we have no native app), hours in the gym (we scan only the entry, not the exit, so the number would be wrong).

## Where it is stored
New table `booking_flameevent`: user, kind (visit / class / week_goal), amount, day, booking (for a class), created_at.
One row per reason, like a bank statement: total, season sum, level and rating are SUM queries over this table, so every number can be explained.
Constraint `uq_flame_once_per_day_or_week`: the database itself does not allow two flames for one day visit or two week bonuses for one week.
Streak, level and place are calculated, not stored: nothing can get out of date.

## Code
- `booking/gamification.py`: rules, `summary()`, `leaderboard()`, `streak()`, `level()`.
- Hooks in `services.py`: `check_in()` -> `on_visit()`, attendance changes -> `on_booking_status()`.
- `python manage.py rebuild_flames`: calculates everything again from the history.
- /admin/ -> Flame events (read only).

## Tests
`test_bakhyt_FR27_visit_gives_one_flame_per_day`, `..._weekly_goal_and_streak`, `..._class_flame_taken_back_on_no_show`, `..._season_rating_by_gender`.
