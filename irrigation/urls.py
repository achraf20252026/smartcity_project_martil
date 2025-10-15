# irrigation/urls.py
from django.urls import path
from . import views

app_name = 'irrigation' # Important pour la navigation !

urlpatterns = [
    # URLs pour l'interface web
    path('', views.dashboard, name='dashboard'),
    path('chatbot/', views.chatbot_page, name='chatbot'),
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),

    # URL pour l'API
    path('api/sensor-data/', views.SensorDataCreateView.as_view(), name='api_sensor_data'),
    path('twilio-webhook/', views.twilio_webhook, name='twilio_webhook'),
]