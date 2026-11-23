# Week 13 · Askhat · Prompt engineering for the AI coach

File in the code: `booking/ai_prompts.py`. It is used by the Workouts tab (Radmir connects it to the page).

## How the AI coach gets its data
1. Member data from the profile table (`MemberProfile`): gender, height, weight, goal.
2. Activity from our tables: gym visits in the last 30 days (`GymVisit`), weekly streak (gamification).
3. Exercises with tier 3-5 for this goal from `booking/data/exercises.json` (my research table).
4. The answer language = language of the interface (EN / RU / KK / ZH).

## Versions
| Version | Prompt | Risk we saw | Fixed in next version |
|---|---|---|---|
| v1 | "Make a gym workout plan for a person who wants to {goal}." | The model can invent any exercise, answer is long, English only, can give diet and calorie advice | Added the exercise list and the language |
| v2 | "You are a gym coach. Use these exercises: {list}. Goal: {goal}. Answer in {language}." | No member data: a beginner and an experienced member get the same plan. No length limit, no safety rule | Added profile data and visits, beginner rule, 120 word limit, no medical advice |
| v3 (in code) | System prompt "QUAT Coach" with 7 numbered rules + user prompt with member data and exercises with tier | API can be unavailable | If there is no API key or no network, the app builds the plan itself from the tiers. The member always gets a plan |

## Rules of v3 (system prompt)
1. Only exercises from the list. 2. Prefer tier 4-5. 3. Fewer than 4 visits in 30 days = beginner: machines, dumbbells, bodyweight. 4. 3 days, 4-5 exercises, sets from PRESCRIPTION. 5. No medical advice, diets or calories. 6. Answer in the member's language. 7. At most 120 words, one motivating line, mention the streak.

## Prompt techniques used
- Role ("You are QUAT Coach") so the tone is a gym trainer.
- Closed list (grounding): the model chooses only from our data.
- Numbered rules: easier for the model to follow and for us to check.
- Output limits: number of days, exercises and words.
- Safety rule and a fallback without AI.

## How to check the answer (test list)
| Check | Expected |
|---|---|
| every exercise in the answer is in exercises.json | yes |
| language = interface language | yes |
| beginner (0-3 visits) gets no deadlift / clean and press | yes |
| no calorie numbers or diets | yes |
| length | 120 words or less |
