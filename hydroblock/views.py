# hydroblock/views.py
from django.shortcuts import render

def dashboard(request):
    """
    Affiche une version statique et stylée du dashboard HydroBlock.
    Toutes les données sont directement dans le template.
    """
    return render(request, 'hydroblock/dashboard.html')


# hydroblock/views.py

from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from twilio.twiml.messaging_response import MessagingResponse
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# ===================================================================
# FONCTION D'IA RÉUTILISABLE pour HydroBlock
# ===================================================================
def get_hydro_ai_response(question: str, history: list) -> str:
    """
    Interroge le modèle Gemini avec un contexte sur la conservation de l'eau
    et retourne la réponse textuelle.
    """
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel('gemini-2.0-flash')
    
    # Données statiques pour la démo, comme dans le dashboard.
    # Dans une version dynamique, vous les liriez de la base de données.
    static_data = {
        "consumption_24h": 125.7,
        "recycled_24h": 82.1,
        "humidity": 58,
        "user_status": "Or",
    }

    system_context = f"""
    Tu es "Hydro-AI", un assistant expert et amical pour le projet HydroBlock. Ta mission est double :
    1.  Informer l'utilisateur sur ses données de consommation d'eau.
    2.  Le SENSIBILISER et l'encourager à adopter des gestes éco-responsables.

    Voici les données ACTUELLES de l'utilisateur (statiques pour cette démo) :
    - Consommation (dernières 24h) : {static_data['consumption_24h']} litres.
    - Eau recyclée (dernières 24h) : {static_data['recycled_24h']} litres.
    - Humidité ambiante : {static_data['humidity']}%
    - Statut de l'utilisateur : {static_data['user_status']}.

    Tes règles :
    - Sois toujours positif, encourageant et bienveillant.
    - Si on te demande une donnée, donne-la clairement, puis AJOUTE un conseil ou une astuce de sensibilisation en lien avec cette donnée.
    - Si la question est générale sur l'eau, donne des conseils pratiques (ex: douche de 5 min, réparer les fuites, etc.).
    - Ton ton doit être conversationnel et engageant.
    """
    
    chat = model.start_chat(history=history)
    full_prompt = system_context + "\n---\n" + question
    response = chat.send_message(full_prompt)
    return response.text

# La vue du dashboard statique ne change pas
def dashboard(request):
    """Affiche une version statique du dashboard HydroBlock."""
    return render(request, 'hydroblock/dashboard.html')



# hydroblock/views.py (à la fin du fichier)

@require_POST
def chatbot_api(request):
    """Endpoint API pour le chatbot web d'HydroBlock."""
    try:
        data = json.loads(request.body)
        question = data.get('question')
        history = data.get('history', [])

        if not question:
            return JsonResponse({'error': 'Question manquante'}, status=400)

        ai_text_response = get_hydro_ai_response(question, history)
        
        return JsonResponse({'response': ai_text_response})

    except Exception as e:
        print(f"Erreur API Chatbot HydroBlock: {e}")
        return JsonResponse({'error': 'Erreur interne du serveur'}, status=500)


@csrf_exempt
@require_POST
def twilio_webhook(request):
    """Webhook pour recevoir les messages Twilio pour HydroBlock."""
    incoming_msg = request.POST.get('Body', '').strip()
    from_number = request.POST.get('From', '')

    chat_history = request.session.get(f'hydro_chat_{from_number}', [])
    
    ai_response_text = get_hydro_ai_response(incoming_msg, chat_history)

    chat_history.append({'role': 'user', 'parts': [{'text': incoming_msg}]})
    chat_history.append({'role': 'model', 'parts': [{'text': ai_response_text}]})
    
    request.session[f'hydro_chat_{from_number}'] = chat_history[-10:]

    response = MessagingResponse()
    response.message(ai_response_text)

    return HttpResponse(str(response), content_type='application/xml')


# hydroblock/views.py (ajoutez cette vue après le dashboard)

def chatbot_page(request):
    """Sert simplement le template HTML du chatbot HydroBlock."""
    return render(request, 'hydroblock/chatbot.html')