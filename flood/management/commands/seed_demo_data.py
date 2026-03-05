"""
Management command to seed the database with demo data.
Run: python manage.py seed_demo_data
"""
import random
import json
import math
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from flood.models import Zone, FloodReport, WeatherData, FloodPrediction, Alert, EvacuationRoute


MUMBAI_ZONES = [
    ("Dharavi", 19.0422, 72.8563, 3.2, 35),
    ("Kurla", 19.0726, 72.8826, 4.1, 42),
    ("Sion", 19.0395, 72.8618, 3.8, 38),
    ("Matunga", 19.0258, 72.8608, 5.2, 55),
    ("Bandra", 19.0596, 72.8295, 6.1, 62),
    ("Andheri", 19.1136, 72.8697, 7.3, 70),
    ("Borivali", 19.2307, 72.8567, 12.1, 82),
    ("Worli", 18.9987, 72.8158, 4.5, 45),
    ("Colaba", 18.9067, 72.8147, 2.1, 28),
    ("Malad", 19.1871, 72.8487, 8.4, 68),
    ("Goregaon", 19.1663, 72.8526, 9.2, 74),
    ("Vikhroli", 19.1093, 72.9249, 5.8, 52),
]


class Command(BaseCommand):
    help = 'Seed database with demo AquaShield data'

    def handle(self, *args, **options):
        self.stdout.write('🌊 Seeding AquaShield AI demo data...')

        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@aquashield.ai', 'admin123')
            self.stdout.write('  ✅ Admin user: admin / admin123')

        # Demo user
        if not User.objects.filter(username='citizen').exists():
            User.objects.create_user('citizen', 'citizen@aquashield.ai', 'citizen123')
            self.stdout.write('  ✅ Citizen user: citizen / citizen123')

        citizen = User.objects.get(username='citizen')
        admin = User.objects.get(username='admin')

        # Clear existing
        Zone.objects.all().delete()

        # Create zones
        zones = []
        for name, lat, lng, elev, drain in MUMBAI_ZONES:
            rainfall = round(random.uniform(5, 75), 1)
            water_level = round(random.uniform(10, 130), 1)
            risk = min(100, int(rainfall * 0.5 + water_level * 0.3 + (100 - drain) * 0.2))

            if risk >= 75:
                risk_level = 'critical'
            elif risk >= 50:
                risk_level = 'high'
            elif risk >= 25:
                risk_level = 'moderate'
            else:
                risk_level = 'safe'

            z = Zone.objects.create(
                name=name,
                latitude=lat,
                longitude=lng,
                elevation=elev,
                drainage_capacity=drain,
                rainfall_mm=rainfall,
                water_level_cm=water_level,
                risk_score=risk,
                risk_level=risk_level,
            )
            zones.append(z)

        self.stdout.write(f'  ✅ {len(zones)} zones created')

        # Weather readings
        for zone in zones:
            for i in range(12):
                WeatherData.objects.create(
                    zone=zone,
                    rainfall_mm=round(random.uniform(0, 80), 1),
                    humidity=round(random.uniform(60, 98), 1),
                    pressure_hpa=round(random.uniform(990, 1013), 1),
                    temperature_c=round(random.uniform(24, 34), 1),
                    wind_speed_kmh=round(random.uniform(5, 45), 1),
                    recorded_at=timezone.now() - timedelta(hours=i),
                )

        self.stdout.write(f'  ✅ Weather data seeded')

        # Predictions
        for zone in zones:
            for h in [6, 9, 12]:
                prob = min(1.0, zone.risk_score / 100 + random.uniform(-0.1, 0.15))
                FloodPrediction.objects.create(
                    zone=zone,
                    prediction_for=timezone.now() + timedelta(hours=h),
                    flood_probability=round(prob, 2),
                    predicted_depth_cm=round(prob * 120, 1),
                    model_version='ensemble_v1',
                    confidence=round(random.uniform(0.78, 0.96), 2),
                )

        self.stdout.write(f'  ✅ Predictions seeded')

        # Reports
        statuses = ['pending', 'verified', 'rejected', 'verified', 'verified']
        descs = [
            "Street completely flooded, water up to knee level. Cars stuck.",
            "Water entering ground floor of buildings near drainage nala.",
            "Overhead bridge blocked, massive waterlogging.",
            "Railway underpass submerged. Traffic diverted.",
            "Colony roads under 2 feet of water. Residents stranded.",
            "Drain overflow near market area causing flooding.",
        ]
        for i, zone in enumerate(zones[:8]):
            FloodReport.objects.create(
                reporter=citizen,
                zone=zone,
                latitude=zone.latitude + random.uniform(-0.005, 0.005),
                longitude=zone.longitude + random.uniform(-0.005, 0.005),
                description=random.choice(descs),
                estimated_depth_cm=round(random.uniform(10, 80), 1),
                status=random.choice(statuses),
                ai_confidence=round(random.uniform(0.55, 0.97), 2),
                created_at=timezone.now() - timedelta(hours=random.randint(0, 8)),
            )

        self.stdout.write(f'  ✅ Reports seeded')

        # Alerts
        alert_msgs = [
            "🚨 Critical flood risk detected. Evacuate low-lying areas immediately.",
            "⚠️ Heavy rainfall forecast. Avoid underpasses and flood-prone streets.",
            "✅ Water levels receding. Situation improving. Remain cautious.",
            "📢 Emergency teams deployed. Stay indoors if possible.",
        ]
        alert_types = ['warning', 'evacuation', 'all_clear', 'update']
        for zone in random.sample(zones, 5):
            Alert.objects.create(
                zone=zone,
                alert_type=random.choice(alert_types),
                message=random.choice(alert_msgs),
                recipients_count=random.randint(500, 8000),
                sent_by=admin,
                sent_at=timezone.now() - timedelta(hours=random.randint(0, 6)),
            )

        self.stdout.write(f'  ✅ Alerts seeded')

        # Evacuation routes
        safe_points = ["Dharavi MCGM School", "BKC Emergency Shelter", "Andheri Sports Complex",
                       "Borivali National Park Gate", "Bandra-Kurla Relief Camp"]
        for i, zone in enumerate(zones[:5]):
            route_points = [
                [zone.longitude, zone.latitude],
                [zone.longitude + 0.01, zone.latitude + 0.005],
                [zone.longitude + 0.02, zone.latitude + 0.01],
            ]
            EvacuationRoute.objects.create(
                name=f"Route {i+1}: {zone.name} Evacuation",
                origin_zone=zone,
                destination=safe_points[i],
                route_json={"type": "LineString", "coordinates": route_points},
                estimated_minutes=random.randint(8, 25),
            )

        self.stdout.write(f'  ✅ Evacuation routes seeded')
        self.stdout.write(self.style.SUCCESS('\n🌊 AquaShield AI demo data ready!'))
        self.stdout.write('  👉 python manage.py runserver')
        self.stdout.write('  🔑 Admin: admin / admin123')
        self.stdout.write('  👤 Citizen: citizen / citizen123')
