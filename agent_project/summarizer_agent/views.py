from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .agent_config import AGENT_CARD
import requests
from django.shortcuts import render

@require_http_methods(["GET"])
def get_agent_card(request):
    """
    Endpoint de Découverte : Permet aux autres de lire notre Agent Card.
    """
    return JsonResponse(AGENT_CARD)


from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
import json
import time
from .agent_config import AGENT_CARD  # Assure-toi que agent_config.py existe

@csrf_exempt  # On désactive CSRF car l'appel vient d'un autre script/agent, pas d'un navigateur
@require_http_methods(["POST"])
def handle_task(request):
    """
    Endpoint de Tâche : Reçoit un Message contenant une Tâche.
    """
    try:
        # Lecture du Payload JSON
        data = json.loads(request.body)
        
        # Validation basique du protocole A2A
        sender_id = data.get('sender_agent_id')
        task_id = data.get('task_id')
        payload = data.get('payload', {})
        content_to_process = payload.get('content')

        if not content_to_process:
            return JsonResponse({
                "error": "Le payload doit contenir un champ 'content'"
            }, status=400)

        print(f"📥 Tâche reçue de {sender_id} (ID: {task_id})")

        # On simule un délai de réflexion
        time.sleep(1)

        # Logique métier simple : on coupe le texte pour résumer
        summary = f"[Résumé par {AGENT_CARD['name']}] : {content_to_process[:50]}..."

        # Construction de la réponse
        response_data = {
            "task_id": task_id,
            "status": "completed",
            "result": {
                "summary": summary,
                "original_length": len(content_to_process)
            },
            "metadata": {
                "processor_version": AGENT_CARD['version']
            }
        }

        return JsonResponse(response_data)

    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON invalide"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)




def interface_client(request):
    summary = None
    original_text = ""

    if request.method == "POST":
        # Récupération du texte envoyé par le formulaire
        original_text = request.POST.get('text_input', '')

        # Construction du message A2A
        a2a_message = {
            "task_id": "web-req-001",
            "sender": "web-interface",
            "payload": {"content": original_text}
        }

        # Appel HTTP vers l'agent
        # Note : En prod, utiliser l'URL absolue du serveur
        api_url = "http://127.0.0.1:8000/agent/tasks/"

        try:
            response = requests.post(api_url, json=a2a_message)
            if response.status_code == 200:
                summary = response.json().get('result', {}).get('summary')
            else:
                summary = "Erreur de l'agent: " + response.text
        except Exception as e:
            summary = f"Erreur de connexion: {str(e)}"

    # Rendu du template avec les données
    return render(request, 'summarizer_agent/interface.html', {
        'summary': summary,
        'original_text': original_text
    })
