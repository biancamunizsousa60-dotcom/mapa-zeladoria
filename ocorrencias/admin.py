from django.contrib import admin
from .models import Ocorrencia, NotificacaoAlerta, Comentario

@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'urgencia', 'status', 'autor', 'criado_em', 'publicado_redes')
    list_filter = ('status', 'categoria', 'urgencia')
    search_fields = ('titulo', 'endereco_referencia', 'descricao')

@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('ocorrencia', 'autor', 'texto', 'criado_em')

@admin.register(NotificacaoAlerta)
class NotificacaoAlertaAdmin(admin.ModelAdmin):
    list_display = ('ocorrencia', 'remetente', 'destinatario', 'lida', 'criado_em')