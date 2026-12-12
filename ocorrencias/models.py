from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Ocorrencia(models.Model):
    CATEGORIA_CHOICES = [
        ('LIXO', 'Lixo / Entulho / Zeladoria'),
        ('ANIMAL', 'Animal Abandonado / Resgate'),
    ]

    URGENCIA_CHOICES = [
        ('BAIXA', 'Baixa'),
        ('MEDIA', 'Média'),
        ('ALTA', 'Alta'),
        ('CRITICA', 'Crítica / Risco Imediato'),
    ]

    STATUS_CHOICES = [
        ('PENDENTE', 'Não Resolvido'),
        ('RESOLVIDO', 'Resolvido'),
    ]

    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ocorrencias_criadas')
    co_responsaveis = models.ManyToManyField(
        User, 
        blank=True, 
        related_name='ocorrencias_compartilhadas',
        help_text="Usuários que também se comprometeram a ajudar neste alerta."
    )
    
    titulo = models.CharField(max_length=150)
    categoria = models.CharField(max_length=10, choices=CATEGORIA_CHOICES, default='LIXO')
    descricao = models.TextField()
    
    # Até 3 fotos
    foto = models.ImageField(upload_to='ocorrencias/', verbose_name="Foto 1 (Principal)")
    foto2 = models.ImageField(upload_to='ocorrencias/', blank=True, null=True, verbose_name="Foto 2 (Opcional)")
    foto3 = models.ImageField(upload_to='ocorrencias/', blank=True, null=True, verbose_name="Foto 3 (Opcional)")
    
    # Localização
    endereco_referencia = models.CharField(max_length=255, verbose_name="Localização / Ponto de Referência")
    latitude = models.FloatField(default=-3.5622)
    longitude = models.FloatField(default=-41.0919)
    
    urgencia = models.CharField(max_length=10, choices=URGENCIA_CHOICES, default='MEDIA')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE')
    
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    ultima_cobranca_mensal = models.DateTimeField(default=timezone.now)
    publicado_redes = models.BooleanField(default=False)

    class Meta:
        ordering = ['-criado_em']

    def fotos_lista(self):
        lista = []
        if self.foto:
            lista.append(self.foto.url)
        if self.foto2:
            lista.append(self.foto2.url)
        if self.foto3:
            lista.append(self.foto3.url)
        return lista

    def __str__(self):
        return f"{self.titulo} ({self.get_status_display()})"


class Comentario(models.Model):
    ocorrencia = models.ForeignKey(Ocorrencia, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    texto = models.TextField(verbose_name="Comentário")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['criado_em']

    def __str__(self):
        return f"Comentário de {self.autor.username} em {self.ocorrencia.titulo}"


class NotificacaoAlerta(models.Model):
    ocorrencia = models.ForeignKey(Ocorrencia, on_delete=models.CASCADE, related_name='alertas')
    remetente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertas_enviados')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertas_recebidos')
    mensagem = models.CharField(max_length=255)
    lida = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f"Alerta de {self.remetente} para {self.destinatario} sobre {self.ocorrencia}"