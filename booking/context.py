"""Values every page needs for the navigation · Radmir"""
from .services import get_role


def nav(request):
    role = get_role(request.user)
    gender = ""
    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        gender = profile.gender if profile else ""
    unread = request.user.notifications.filter(read_at__isnull=True).count() if request.user.is_authenticated else 0
    return {"unread": unread, "role": role, "photo": "f" if gender == "f" else "m", "lang": request.session.get("lang", "en")}
