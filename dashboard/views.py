from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from incidents.models import Incident
from policies.models import Policy
from notifications.models import Notification
from blog.models import Post
from django.contrib.auth import get_user_model

User = get_user_model()


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    data = {
        "posts_count": Post.objects.count(),
        "policies_count": Policy.objects.count(),
        "incidents_count": Incident.objects.count(),
        "notifications_count": Notification.objects.filter(user=request.user).count(),
        "staff_count": User.objects.filter(is_staff=True).count(),
    }
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_activity(request):
    user = request.user
    try:
        limit = min(int(request.query_params.get("limit", 15)), 50)
    except (TypeError, ValueError):
        limit = 15

    incidents = Incident.objects.order_by("-created_at")[:limit]
    notifications = Notification.objects.filter(user=user).order_by("-created_at")[:limit]
    posts = Post.objects.order_by("-published_date")[:limit]
    policies = Policy.objects.order_by("-created_at")[:limit]

    activity = []

    for inc in incidents:
        activity.append({
            "type": "incident",
            "message": f"Incident reported: {inc.title}",
            "timestamp": inc.created_at,
        })

    for note in notifications:
        activity.append({
            "type": "notification",
            "message": note.message,
            "timestamp": note.created_at,
        })

    for post in posts:
        activity.append({
            "type": "post",
            "message": f"New post: {post.title}",
            "timestamp": post.published_date,
        })

    for policy in policies:
        activity.append({
            "type": "policy",
            "message": f"Policy created: {policy.title}",
            "timestamp": policy.created_at,
        })

    # Sort by timestamp descending
    activity = sorted(activity, key=lambda x: x["timestamp"], reverse=True)

    return Response(activity[:limit])
