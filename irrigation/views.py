# irrigation/views.py
import os
import requests
import google.generativeai as genai
from django.shortcuts import render
from django.db.models import Avg, Max, Min, Sum
from django.utils import timezone
from datetime import timedelta
from rest_framework.generics import CreateAPIView
from .models import SensorData
from .serializers import SensorDataSerializer
from dotenv import load_dotenv
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json
from twilio.twiml.messaging_response import MessagingResponse
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

# Charger les variables d'environnement (clés API)
load_dotenv()

# --- Vue API (déjà créée) ---
class SensorDataCreateView(CreateAPIView):
    queryset = SensorData.objects.all()
    serializer_class = SensorDataSerializer

# --- Vues de l'interface Web ---

def get_weather_data():
    """Récupère les données météo d'une API (ex: OpenWeatherMap)."""
    api_key = os.getenv("WEATHER_API_KEY")
    city = "Martil" # À configurer
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=fr"
    try:
        response = requests.get(url)
        response.raise_for_status() # Lève une exception si erreur HTTP
        return response.json()
    except requests.RequestException:
        return None

def dashboard(request):
    # Données des capteurs
    latest_data = SensorData.objects.first() # Le plus récent grâce au 'ordering' dans le modèle
    
    # Résumé des dernières 24h
    last_24h = timezone.now() - timedelta(hours=24)
    data_24h = SensorData.objects.filter(timestamp__gte=last_24h)
    
    summary = data_24h.aggregate(
        avg_temp=Avg('temperature'),
        max_humidity=Max('humidity'),
        total_rain=Sum('rain_quantity')
    )

    # Données de l'API Météo
    weather_data = get_weather_data()

    context = {
        'latest_data': latest_data,
        'summary': summary,
        'weather_data': weather_data,
    }
    return render(request, 'irrigation/dashboard.html', context)


def get_ai_response(question: str, history: list) -> str:
    """
    Interroge le modèle Gemini avec une question et un historique,
    et retourne la réponse textuelle.
    """
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    # Note : J'utilise gemini-1.5-flash, qui est un modèle valide et performant.
    model = genai.GenerativeModel('gemini-2.0-flash')
    
    latest_data = SensorData.objects.first()
    system_context = ""

    if latest_data:
        system_context = f"""
        Tu es un assistant expert pour un système d'irrigation urbain intelligent nommé smartilab.
        CONtexte de données ACTUELLES:
        - Température: {latest_data.temperature}°C, Humidité: {latest_data.humidity}%, Pression: {latest_data.pressure} hPa, Luminosité: {latest_data.luminosity} lux, Pluie (24h): {latest_data.rain_quantity} mm
        Base tes réponses sur ces données. Sois concis et direct.
        """
    else:
        system_context = f"""
        Tu es un assistant expert pour un système d'irrigation urbain intelligent nommé smartilab.
        IMPORTANT: Tu n'as pas accès aux données des capteurs. Dis à l'utilisateur que le prototype n'est pas allumé si il demande des données chiffrées. Sinon, réponds en te basant sur des connaissances générales.
        """
    
    chat = model.start_chat(history=history)
    full_prompt = system_context + "\n---\n" + question
    response = chat.send_message(full_prompt)
    return response.text


def chatbot_page(request):
    """Sert simplement le template HTML du chatbot."""
    return render(request, 'irrigation/chatbot.html')

# irrigation/views.py

@require_POST
def chatbot_api(request):
    """Endpoint API pour le web, utilise maintenant la fonction réutilisable."""
    try:
        data = json.loads(request.body)
        question = data.get('question')
        history = data.get('history', [])

        if not question:
            return JsonResponse({'error': 'Question manquante'}, status=400)

        # Appel de notre nouvelle fonction centralisée
        ai_text_response = get_ai_response(question, history)
        
        return JsonResponse({'response': ai_text_response})

    except Exception as e:
        print(f"Erreur API Chatbot: {e}")
        return JsonResponse({'error': f'Erreur interne du serveur: {str(e)}'}, status=500)
    

@csrf_exempt # Nécessaire car Twilio ne vous enverra pas de token CSRF
@require_POST
def twilio_webhook(request):
    """
    Reçoit les messages entrants de Twilio (SMS/WhatsApp) et répond.
    """
    # 1. Récupérer le message de l'utilisateur et son numéro
    incoming_msg = request.POST.get('Body', '').strip()
    from_number = request.POST.get('From', '')

    # 2. Récupérer l'historique de la conversation depuis la session Django
    # Chaque numéro de téléphone aura son propre historique
    chat_history = request.session.get(f'chat_history_{from_number}', [])

    # 3. Obtenir la réponse de l'IA en utilisant notre fonction réutilisable
    ai_response_text = get_ai_response(incoming_msg, chat_history)

    # 4. Mettre à jour l'historique dans la session
    chat_history.append({'role': 'user', 'parts': [{'text': incoming_msg}]})
    chat_history.append({'role': 'model', 'parts': [{'text': ai_response_text}]})
    
    # Limiter la taille de l'historique pour ne pas surcharger la session
    # Garde les 10 derniers messages (5 échanges)
    request.session[f'chat_history_{from_number}'] = chat_history[-10:]

    # 5. Préparer la réponse au format TwiML
    response = MessagingResponse()
    response.message(ai_response_text)

    return HttpResponse(str(response), content_type='application/xml')