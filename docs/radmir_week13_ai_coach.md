# Week 13 · Radmir · AI coach on the Workouts tab (FR-21)

Teacher's task for me: "ai". Askhat made the research table and the prompt, I connected them to the page.

## What the member sees (/workouts/, also the Push / Pull / Legs cards on Home)
1. Goal, height, weight from the profile.
2. **Your week**: 3 days Push / Pull / Legs, 4-5 exercises each, with sets x reps and stars (tier) from the research table. Works always, without internet and without AI.
3. **QUAT Coach** (AI): a button that asks the Claude API for a short personal plan with advice, in the language of the interface.
4. **Top exercises** for the goal.

## How the plan is built (`booking/ai_coach.py build_plan`)
- exercises sorted by tier for the goal (5 first), no exercise twice in a week;
- beginner = fewer than 4 gym visits in 30 days (GymVisit) -> no barbell exercises;
- goal "lose weight" -> every day ends with a cardio finisher;
- sets x reps = PRESCRIPTION of the goal from `exercises.json`.

## How the AI works (`ask_ai`)
- Only if the server has the environment variable `ANTHROPIC_API_KEY` (model in `AI_MODEL`, default `claude-haiku-5-5`). The key is never in the code or on GitHub.
- Prompt = Askhat's system prompt (7 rules) + member data + the closed exercise list. So the AI cannot invent exercises.
- Limit: 3 answers per member per day (the API costs money).
- Network problem / no key -> a message, the plan without AI still works.

## Where it is stored
New table `booking_aiadvice`: user, lang, goal, text, model_name, created_at (migration 0010). The last answer is shown again without a new API call; the manager can read the answers in /admin/ to check quality and safety.
Exercises and prompts: files (`booking/data/exercises.json`, `booking/ai_prompts.py`), not tables.

## Tests
`test_radmir_FR21_plan_from_research_table`, `..._ai_answer_saved_and_limited` (the API call is replaced by a fake answer, the test checks the prompt and the daily limit), `..._without_key_plan_still_shown`.
