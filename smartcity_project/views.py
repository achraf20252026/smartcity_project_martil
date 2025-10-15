# Fichier : smartcity_project/views.py

from django.shortcuts import render

def custom_404_view(request, exception):
    """
    Vue personnalisée pour gérer les erreurs 404 (Page Introuvable).
    """
    context = {
        'error_code': '404',
        'error_title': 'Page Introuvable',
        'error_message': "Oups ! Il semblerait que la page que vous cherchez n'existe pas ou a été déplacée.",
    }
    return render(request, 'error_page.html', context, status=404)

def custom_500_view(request):
    """
    Vue personnalisée pour gérer les erreurs 500 (Erreur Interne du Serveur).
    """
    context = {
        'error_code': '500',
        'error_title': 'Erreur du Serveur',
        'error_message': "Nous rencontrons un problème technique. Notre équipe a été notifiée et travaille à sa résolution.",
    }
    return render(request, 'error_page.html', context, status=500)


def test_500_error(request):
    """
    Cette vue est uniquement pour les tests. Elle lève une exception
    pour nous permettre de voir notre page d'erreur 500 personnalisée.
    """
    # Cette ligne va intentionnellement causer une erreur serveur
    raise Exception("Test volontaire pour vérifier la page d'erreur 500.")