from django.contrib import admin
from .models import Zone, FloodReport, WeatherData, FloodPrediction, Alert, EvacuationRoute


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'risk_level', 'risk_score', 'rainfall_mm', 'water_level_cm', 'last_updated']
    list_filter = ['risk_level']
    search_fields = ['name']
    ordering = ['-risk_score']


@admin.register(FloodReport)
class FloodReportAdmin(admin.ModelAdmin):
    list_display = ['id', 'zone', 'reporter', 'status', 'ai_confidence', 'estimated_depth_cm', 'created_at']
    list_filter = ['status']
    actions = ['verify_reports', 'reject_reports']

    def verify_reports(self, request, queryset):
        queryset.update(status='verified')
    verify_reports.short_description = "Mark selected as Verified"

    def reject_reports(self, request, queryset):
        queryset.update(status='rejected')
    reject_reports.short_description = "Mark selected as Rejected"


@admin.register(FloodPrediction)
class FloodPredictionAdmin(admin.ModelAdmin):
    list_display = ['zone', 'flood_probability', 'predicted_depth_cm', 'confidence', 'prediction_for', 'model_version']
    list_filter = ['model_version']
    ordering = ['-predicted_at']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['zone', 'alert_type', 'recipients_count', 'sent_at', 'sent_by']
    list_filter = ['alert_type']


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ['zone', 'rainfall_mm', 'humidity', 'pressure_hpa', 'temperature_c', 'recorded_at']


@admin.register(EvacuationRoute)
class EvacuationRouteAdmin(admin.ModelAdmin):
    list_display = ['name', 'origin_zone', 'destination', 'is_active', 'estimated_minutes']
