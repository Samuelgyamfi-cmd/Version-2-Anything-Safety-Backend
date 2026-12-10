from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, compliance_summary, export_audit_csv

router = DefaultRouter()
router.register(r"audit-logs", AuditLogViewSet, basename="audit-log")

urlpatterns = [
    path("summary/", compliance_summary, name="compliance_summary"),
    path("export/csv/", export_audit_csv, name="export_audit_csv"),
] + router.urls
