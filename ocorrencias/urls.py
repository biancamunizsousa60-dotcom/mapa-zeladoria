from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pesquisar/', views.pesquisar, name='pesquisar'),
    path('nova/', views.criar_ocorrencia, name='criar_ocorrencia'),
    path('ocorrencia/<int:pk>/', views.detalhe_ocorrencia, name='detalhe_ocorrencia'),
    path('editar/<int:pk>/', views.editar_ocorrencia, name='editar_ocorrencia'),
    path('ajudar/<int:pk>/', views.assumir_corresponsabilidade, name='assumir_corresponsabilidade'),
    path('alertar/<int:pk>/', views.enviar_alerta_usuario, name='enviar_alerta_usuario'),
    path('seguir/<str:username>/', views.toggle_seguir_usuario, name='toggle_seguir_usuario'),
    path('perfil/<str:username>/', views.perfil_usuario, name='perfil_usuario'),
    path('api/buscar-enderecos/', views.buscar_enderecos, name='buscar_enderecos'),
    path('sobre/', views.sobre, name='sobre'),
    path('privacidade/', views.privacidade, name='privacidade'),
    path('ocorrencia/<int:pk>/aprovar-responsavel/<int:user_id>/', views.aprovar_corresponsabilidade, name='aprovar_corresponsabilidade'),
    path('ocorrencia/<int:pk>/recusar-responsavel/<int:user_id>/', views.recusar_corresponsabilidade, name='recusar_corresponsabilidade'),
]