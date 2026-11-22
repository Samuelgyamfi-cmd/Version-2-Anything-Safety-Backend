from django.urls import path
from .views import dashboard_stats, dashboard_activity

urlpatterns = [
    path("stats/", dashboard_stats, name="dashboard_stats"),
    path("activity/", dashboard_activity, name="dashboard_activity"),
]
