from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Zone(models.Model):
    """500m grid zone with flood risk data"""
    RISK_LEVELS = [
        ('safe', 'Safe'),
        ('moderate', 'Moderate'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    elevation = models.FloatField(help_text="Elevation in meters")
    drainage_capacity = models.FloatField(help_text="Drainage capacity score 0-100")
    risk_score = models.IntegerField(default=0, help_text="AI-computed flood risk 0-100")
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS, default='safe')
    rainfall_mm = models.FloatField(default=0, help_text="Current rainfall in mm")
    water_level_cm = models.FloatField(default=0, help_text="Sensor water level in cm")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (Risk: {self.risk_score})"

    class Meta:
        ordering = ['-risk_score']


class FloodReport(models.Model):
    """Citizen crowdsourced flood reports"""
    STATUS_CHOICES = [
        ('pending', 'Pending AI Verification'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected - False Report'),
    ]

    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    description = models.TextField()
    photo = models.ImageField(upload_to='reports/', blank=True, null=True)
    estimated_depth_cm = models.FloatField(null=True, blank=True, help_text="AI-estimated water depth in cm")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ai_confidence = models.FloatField(null=True, blank=True, help_text="AI verification confidence 0-1")
    created_at = models.DateTimeField(default=timezone.now)
    verified_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Report #{self.pk} - {self.get_status_display()}"

    class Meta:
        ordering = ['-created_at']


class WeatherData(models.Model):
    """Real-time weather readings"""
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='weather_readings')
    rainfall_mm = models.FloatField()
    humidity = models.FloatField()
    pressure_hpa = models.FloatField()
    temperature_c = models.FloatField()
    wind_speed_kmh = models.FloatField()
    recorded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Weather @ {self.zone.name} - {self.recorded_at}"

    class Meta:
        ordering = ['-recorded_at']


class FloodPrediction(models.Model):
    """AI model flood predictions"""
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='predictions')
    predicted_at = models.DateTimeField(default=timezone.now)
    prediction_for = models.DateTimeField(help_text="Time this prediction is for (6-12h ahead)")
    flood_probability = models.FloatField(help_text="0.0 to 1.0 probability")
    predicted_depth_cm = models.FloatField(help_text="Expected water depth in cm")
    model_version = models.CharField(max_length=50, default='ensemble_v1')
    confidence = models.FloatField(help_text="Model confidence 0-1")
    is_alert_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Prediction: {self.zone.name} @ {self.prediction_for} - {self.flood_probability:.0%}"

    class Meta:
        ordering = ['-predicted_at']


class EvacuationRoute(models.Model):
    """Safe evacuation routes (flood-aware)"""
    name = models.CharField(max_length=200)
    origin_zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='routes_from')
    destination = models.CharField(max_length=200, help_text="Safe shelter or assembly point")
    route_json = models.JSONField(help_text="GeoJSON polyline of route")
    is_active = models.BooleanField(default=True)
    last_verified = models.DateTimeField(auto_now=True)
    estimated_minutes = models.IntegerField(default=15)

    def __str__(self):
        return f"Route: {self.origin_zone.name} → {self.destination}"


class Alert(models.Model):
    """SMS/Push notifications sent"""
    ALERT_TYPES = [
        ('warning', 'Flood Warning'),
        ('evacuation', 'Evacuation Order'),
        ('all_clear', 'All Clear'),
        ('update', 'Situation Update'),
    ]

    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    message = models.TextField()
    recipients_count = models.IntegerField(default=0)
    sent_at = models.DateTimeField(default=timezone.now)
    sent_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.get_alert_type_display()} - {self.zone.name}"

    class Meta:
        ordering = ['-sent_at']
