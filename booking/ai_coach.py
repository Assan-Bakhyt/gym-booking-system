"""
AI coach for the Workouts tab · Radmir (week 13), data and prompts by Askhat (booking/data/exercises.json,
booking/ai_prompts.py).

1. build_plan()  ALWAYS works, without internet: 3 days (Push / Pull / Legs) from the exercises with the best
   tier for the member's goal. Beginner (fewer than 4 gym visits in 30 days): no barbell exercises.
   Goal "lose weight": every day ends with a cardio finisher.
2. ask_ai()      only if the server has ANTHROPIC_API_KEY: sends Askhat's prompt (member data + the closed
   exercise list) to the Claude API and saves the answer in AiAdvice. 3 answers per member per day.
"""
import json
import os
import urllib.request
from datetime import timedelta

from django.utils import timezone

from .ai_prompts import build_messages, load_exercises, ranked

DAYS = [("push", "Push", ("push",), "core"), ("pull", "Pull", ("pull",), "core"), ("legs", "Legs", ("legs",), "full")]
BEGINNER_VISITS = 4
DAILY_LIMIT = 3
API_URL = "https://api.anthropic.com/v1/messages"


def visits_30(user):
    return user.visits.filter(day__gte=timezone.localdate() - timedelta(days=30)).count()


def build_plan(profile, lang="en", visits=None):
    goal = profile.goal or "fit"
    data = load_exercises()
    visits = visits_30(profile.user) if visits is None else visits
    beginner = visits < BEGINNER_VISITS
    pool = [e for e in ranked(goal) if not (beginner and e["equipment"] == "barbell")]
    strength_sets, cardio_sets = data["prescription"][goal]
    used, days = set(), []

    def pick(groups, n):
        out = []
        for e in pool:
            if e["group"] in groups and e["id"] not in used and len(out) < n:
                out.append(e)
                used.add(e["id"])
        return out

    for key, title, groups, extra in DAYS:
        items = pick(groups, 3) + pick((extra,), 1)
        if goal == "lose":
            items += pick(("cardio",), 1)
        days.append({"key": key, "title": title, "items": [
            {"name": e["name"].get(lang) or e["name"]["en"], "tier": e["tier"][goal], "group": e["group"],
             "sets": cardio_sets if e["group"] == "cardio" else strength_sets} for e in items]})
    return {"goal": goal, "beginner": beginner, "visits": visits, "days": days}


def top_exercises(goal, lang="en", n=10):
    return [{"name": e["name"].get(lang) or e["name"]["en"], "tier": e["tier"][goal or "fit"], "group": e["group"],
             "equipment": e["equipment"]} for e in ranked(goal or "fit", n)]


def ai_enabled():
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def answers_today(user):
    return user.ai_advice.filter(created_at__date=timezone.localdate()).count()


def ask_ai(user, lang="en", streak=0):
    """Returns the saved AiAdvice or raises RuntimeError with a short reason."""
    from .models import AiAdvice
    if not ai_enabled():
        raise RuntimeError("AI is not connected on this server")
    if answers_today(user) >= DAILY_LIMIT:
        raise RuntimeError("Daily limit reached")
    system, prompt = build_messages(user.profile, lang, visits_30(user), streak)
    model = os.environ.get("AI_MODEL", "claude-haiku-5-5")
    body = json.dumps({"model": model, "max_tokens": 500, "system": system,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "content-type": "application/json", "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = json.loads(r.read().decode())
        text = "".join(part.get("text", "") for part in data.get("content", [])).strip()
    except Exception as e:                       # network, key, limits: the page shows the plan without AI
        raise RuntimeError("AI is not available now") from e
    if not text:
        raise RuntimeError("AI is not available now")
    return AiAdvice.objects.create(user=user, lang=lang, goal=user.profile.goal, text=text, model_name=model)
