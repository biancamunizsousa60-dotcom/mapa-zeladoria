from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('ocorrencia/<int:pk>/', views.detalhe_ocorrencia, name='detalhe_ocorrencia'),
    path('nova/', views.criar_ocorrencia, name='criar_ocorrencia'),
    path('editar/<int:pk>/', views.editar_ocorrencia, name='editar_ocorrencia'),
    path('corresponsavel/<int:pk>/', views.assumir_corresponsabilidade, name='assumir_corresponsabilidade'),
    path('alertar/<int:pk>/', views.enviar_alerta_usuario, name='enviar_alerta_usuario'),
    path('perfil/<str:username>/', views.perfil_usuario, name='perfil_usuario'),
]