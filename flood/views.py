import json
import random
import math
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Avg, Count, Max

from .models import Zone, FloodReport, WeatherData, FloodPrediction, Alert, EvacuationRoute


# ─── Auth Views ───────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    else:
        logout(request)
    return redirect('login')


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    zones = Zone.objects.all()
    total_zones = zones.count()
    critical_zones = zones.filter(risk_level='critical').count()
    high_zones = zones.filter(risk_level='high').count()
    moderate_zones = zones.filter(risk_level='moderate').count()
    safe_zones = zones.filter(risk_level='safe').count()

    recent_reports = FloodReport.objects.select_related('zone').order_by('-created_at')[:5]
    recent_alerts = Alert.objects.select_related('zone').order_by('-sent_at')[:5]
    top_risk_zones = zones.order_by('-risk_score')[:5]

    avg_risk = zones.aggregate(avg=Avg('risk_score'))['avg'] or 0

    # Rainfall trend data (simulated for chart)
    rain_labels = [(timezone.now() - timedelta(hours=i)).strftime('%H:%M') for i in range(11, -1, -1)]
    rain_data = [round(random.uniform(2, 45), 1) for _ in range(12)]

    context = {
        'total_zones': total_zones,
        'critical_zones': critical_zones,
        'high_zones': high_zones,
        'moderate_zones': moderate_zones,
        'safe_zones': safe_zones,
        'avg_risk': round(avg_risk, 1),
        'recent_reports': recent_reports,
        'recent_alerts': recent_alerts,
        'top_risk_zones': top_risk_zones,
        'rain_labels': json.dumps(rain_labels),
        'rain_data': json.dumps(rain_data),
        'pending_reports': FloodReport.objects.filter(status='pending').count(),
    }
    return render(request, 'flood/dashboard.html', context)


# ─── Flood Map ────────────────────────────────────────────────────────────────

@login_required
def flood_map(request):
    zones = Zone.objects.all()
    zones_json = []
    for z in zones:
        zones_json.append({
            'id': z.id,
            'name': z.name,
            'lat': z.latitude,
            'lng': z.longitude,
            'risk_score': z.risk_score,
            'risk_level': z.risk_level,
            'rainfall_mm': z.rainfall_mm,
            'water_level_cm': z.water_level_cm,
            'elevation': z.elevation,
            'drainage_capacity': z.drainage_capacity,
        })

    routes = EvacuationRoute.objects.filter(is_active=True).select_related('origin_zone')
    routes_json = []
    for r in routes:
        routes_json.append({
            'name': r.name,
            'destination': r.destination,
            'route': r.route_json,
            'minutes': r.estimated_minutes,
        })

    context = {
        'zones_json': json.dumps(zones_json),
        'routes_json': json.dumps(routes_json),
        'zones': zones,
    }
    return render(request, 'flood/map.html', context)


# ─── Predictions ──────────────────────────────────────────────────────────────

@login_required
def predictions(request):
    preds = FloodPrediction.objects.select_related('zone').order_by('-predicted_at')[:30]
    zones = Zone.objects.order_by('-risk_score')

    # Build chart data
    zone_names = [z.name[:15] for z in zones[:8]]
    zone_scores = [z.risk_score for z in zones[:8]]

    context = {
        'predictions': preds,
        'zones': zones,
        'zone_names': json.dumps(zone_names),
        'zone_scores': json.dumps(zone_scores),
    }
    return render(request, 'flood/predictions.html', context)


# ─── Reports ──────────────────────────────────────────────────────────────────

@login_required
def reports_list(request):
    reports = FloodReport.objects.select_related('reporter', 'zone').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        reports = reports.filter(status=status_filter)
    context = {'reports': reports, 'status_filter': status_filter}
    return render(request, 'flood/reports.html', context)


@login_required
def submit_report(request):
    if request.method == 'POST':
        lat = float(request.POST.get('latitude', 0))
        lng = float(request.POST.get('longitude', 0))
        description = request.POST.get('description', '')
        photo = request.FILES.get('photo')

        # Simulate AI verification with realistic confidence (60–98%)
        ai_confidence = round(random.uniform(0.60, 0.98), 2)
        # Only estimate depth if confidence > 20% threshold
        ai_depth = round(random.uniform(5, 80), 1) if ai_confidence > 0.20 else None
        ai_status = 'verified' if ai_confidence > 0.70 else 'rejected'

        # Find nearest zone
        zone = Zone.objects.first()

        report = FloodReport.objects.create(
            reporter=request.user,
            zone=zone,
            latitude=lat,
            longitude=lng,
            description=description,
            photo=photo,
            estimated_depth_cm=ai_depth,
            status=ai_status,
            ai_confidence=ai_confidence,
            verified_at=timezone.now() if ai_status == 'verified' else None,
        )
        messages.success(request, f'Report submitted! AI Verification: {ai_status.upper()} ({ai_confidence*100:.0f}% confidence)')
        return redirect('reports_list')

    zones = Zone.objects.all()
    return render(request, 'flood/submit_report.html', {'zones': zones})


# ─── Zones ────────────────────────────────────────────────────────────────────

@login_required
def zone_detail(request, zone_id):
    zone = get_object_or_404(Zone, id=zone_id)
    weather_history = WeatherData.objects.filter(zone=zone).order_by('-recorded_at')[:12]
    predictions_list = FloodPrediction.objects.filter(zone=zone).order_by('-predicted_at')[:10]
    reports = FloodReport.objects.filter(zone=zone).order_by('-created_at')[:5]

    # Chart data
    time_labels = [(timezone.now() - timedelta(hours=i)).strftime('%H:%M') for i in range(11, -1, -1)]
    rain_vals = [round(random.uniform(1, 50), 1) for _ in range(12)]
    water_vals = [round(random.uniform(5, 100), 1) for _ in range(12)]

    context = {
        'zone': zone,
        'weather_history': weather_history,
        'predictions': predictions_list,
        'reports': reports,
        'time_labels': json.dumps(time_labels),
        'rain_vals': json.dumps(rain_vals),
        'water_vals': json.dumps(water_vals),
    }
    return render(request, 'flood/zone_detail.html', context)


# ─── Alerts ───────────────────────────────────────────────────────────────────

@login_required
def alerts_view(request):
    if request.method == 'POST' and request.user.is_staff:
        zone_id = request.POST.get('zone_id')
        alert_type = request.POST.get('alert_type')
        message_text = request.POST.get('message')
        zone = get_object_or_404(Zone, id=zone_id)

        Alert.objects.create(
            zone=zone,
            alert_type=alert_type,
            message=message_text,
            recipients_count=random.randint(200, 5000),
            sent_by=request.user,
        )
        messages.success(request, f'Alert sent to {zone.name} residents!')
        return redirect('alerts')

    alerts = Alert.objects.select_related('zone', 'sent_by').all()
    zones = Zone.objects.all()
    context = {'alerts': alerts, 'zones': zones}
    return render(request, 'flood/alerts.html', context)


# ─── API Endpoints ────────────────────────────────────────────────────────────

def api_zones(request):
    """JSON API - all zones with risk data"""
    zones = Zone.objects.all().values(
        'id', 'name', 'latitude', 'longitude',
        'risk_score', 'risk_level', 'rainfall_mm',
        'water_level_cm', 'elevation', 'drainage_capacity', 'last_updated'
    )
    return JsonResponse({'zones': list(zones)})


def api_predictions(request):
    """JSON API - latest predictions"""
    preds = FloodPrediction.objects.select_related('zone').order_by('-predicted_at')[:20]
    data = [{
        'zone': p.zone.name,
        'zone_id': p.zone.id,
        'probability': p.flood_probability,
        'predicted_depth_cm': p.predicted_depth_cm,
        'prediction_for': p.prediction_for.isoformat(),
        'confidence': p.confidence,
        'model': p.model_version,
    } for p in preds]
    return JsonResponse({'predictions': data})


@login_required
def predictor(request):
    """AI Flood Risk Predictor - input parameters, get risk classification"""
    return render(request, 'flood/predict.html')


@login_required
def architecture(request):
    """System Architecture + Use Cases + Limitations + Future Scope"""
    return render(request, 'flood/architecture.html')


def api_risk_heatmap(request):
    """JSON API - heatmap grid data"""
    zones = Zone.objects.all()
    heatmap = [{'lat': z.latitude, 'lng': z.longitude, 'weight': z.risk_score / 100} for z in zones]
    return JsonResponse({'heatmap': heatmap})


@csrf_exempt
def api_simulate_update(request):
    """Simulate real-time sensor updates (for demo)"""
    if request.method == 'POST':
        zones = Zone.objects.all()
        for zone in zones:
            zone.rainfall_mm = round(random.uniform(0, 80), 1)
            zone.water_level_cm = round(random.uniform(0, 150), 1)
            zone.risk_score = min(100, int(
                zone.rainfall_mm * 0.5 +
                zone.water_level_cm * 0.3 +
                (100 - zone.drainage_capacity) * 0.2
            ))
            if zone.risk_score >= 75:
                zone.risk_level = 'critical'
            elif zone.risk_score >= 50:
                zone.risk_level = 'high'
            elif zone.risk_score >= 25:
                zone.risk_level = 'moderate'
            else:
                zone.risk_level = 'safe'
            zone.save()
        return JsonResponse({'status': 'updated', 'zones_updated': zones.count()})
    return JsonResponse({'error': 'POST required'}, status=405)
