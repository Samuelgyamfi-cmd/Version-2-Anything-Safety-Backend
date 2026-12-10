from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import IncidentViewSet, CorrectiveActionViewSet, incident_categories

router = DefaultRouter()
router.register(r"capa", CorrectiveActionViewSet, basename="corrective-action")
router.register(r"", IncidentViewSet, basename="incident")

urlpatterns = [
    path("categories/", incident_categories, name="incident_categories"),
] + router.urls
