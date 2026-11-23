# Week 13 · Askhat · AI research: best exercises for each goal

Teacher's task: "ai research / prompt engineering". This file is the research part.

## What was made
| File | What |
|---|---|
| `docs/ai_research/AI_Research_Exercises.xlsx` | 45 exercises, one sheet per goal (Lose weight, Build muscle, Stay fit, Get stronger), tier 1-5 with stars, sets x reps, reason for every score |
| `booking/data/exercises.json` | the same list for the app: names in EN / RU / KK / ZH, group, equipment, tier for 4 goals, sets x reps per goal |

## Why we need it
The Workouts tab gives every member a plan for the goal he chose at registration. The plan is built ONLY from this list, so the AI coach cannot invent an exercise that is unsafe or that our gym does not have.

## Tier scale
5 = best for this goal, put it in every workout · 4 = core of the program · 3 = fine, rotate · 2 = weak for this goal · 1 = only to add variety.

## How a score was given (4 criteria)
1. How many muscles work (multi-joint > single-joint).
2. Match with the goal: lose weight = energy use and heart rate; muscle = load on the muscle and adding weight over time; strength = maximum weight; stay fit = benefit and safety.
3. Safety for a beginner (does it need complex technique).
4. Possible in our gym (barbells, dumbbells, cables, machines, kettlebells, cardio).
Base: general ACSM advice (strength 2-3 times a week, 150 min of moderate cardio a week) and normal trainer practice. It is our study estimate, not medical advice.

## Example (top 3 per goal)
| Goal | Tier 5 examples |
|---|---|
| Lose weight | air bike intervals, rowing machine, burpees, kettlebell swing |
| Build muscle | back squat, Romanian deadlift, bench press, pull-ups, barbell row |
| Stay fit | goblet squat, push-ups, plank, rowing machine, farmer's walk |
| Get stronger | back squat, deadlift, bench press, overhead press, pull-ups |

## Where it is stored
Only in files (JSON in the code + Excel for people). No database table: the list changes rarely and is the same for every member. To change a score: edit the tier in the Excel sheet "All exercises" and the same number in `exercises.json`.
