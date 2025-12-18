from django.urls import path
from . import views

urlpatterns = [
    path('discovery/', views.get_agent_card, name='discovery'),  # Endpoint de découverte
    path('tasks/', views.handle_task, name='agent_tasks'), 
    path('interface/', views.interface_client, name='interface_client'),  # Interface Web
]# Endpoint de tâche
