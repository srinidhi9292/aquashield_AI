from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('map/', views.flood_map, name='flood_map'),
    path('predictions/', views.predictions, name='predictions'),
    path('reports/', views.reports_list, name='reports_list'),
    path('reports/submit/', views.submit_report, name='submit_report'),
    path('zones/<int:zone_id>/', views.zone_detail, name='zone_detail'),
    path('alerts/', views.alerts_view, name='alerts'),

    path('predict/', views.predictor, name='predictor'),
    path('architecture/', views.architecture, name='architecture'),

    # API
    path('api/zones/', views.api_zones, name='api_zones'),
    path('api/predictions/', views.api_predictions, name='api_predictions'),
    path('api/heatmap/', views.api_risk_heatmap, name='api_heatmap'),
    path('api/simulate/', views.api_simulate_update, name='api_simulate'),
]
