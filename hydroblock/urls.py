# hydroblock/urls.py
from django.urls import path
from . import views

app_name = 'hydroblock'

urlpatterns = [
    # Pages web
    path('', views.dashboard, name='dashboard'),
    path('chatbot/', views.chatbot_page, name='chatbot'), # Page pour afficher le chat

    # APIs et Webhooks
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    path('twilio-webhook/', views.twilio_webhook, name='twilio_webhook'),
]