from django.db import models
from django.contrib.auth.models import User
from django.db.models import Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class PerfilUsuario(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    foto_perfil = models.ImageField(upload_to='perfis/', blank=True, null=True, verbose_name="Foto de Perfil")
    bio = models.CharField(max_length=200, blank=True, verbose_name="Sobre mim (opcional)")

    def total_denuncias(self):
        return Ocorrencia.objects.filter(autor=self.usuario).count()

    def total_resolvidas(self):
        return Ocorrencia.objects.filter(
            Q(autor=self.usuario) | Q(co_responsaveis=self.usuario),
            status='RESOLVIDO'
        ).distinct().count()

    def pontuacao(self):
        # 10 pontos por denúncia criada + 25 pontos por ocorrência resolvida
        return (self.total_denuncias() * 10) + (self.total_resolvidas() * 25)

    def estrelas(self):
        pts = self.pontuacao()
        if pts >= 150:
            return 5
        elif pts >= 90:
            return 4
        elif pts >= 45:
            return 3
        elif pts >= 20:
            return 2
        elif pts >= 10:
            return 1
        return 0

    def __str__(self):
        return f"Perfil de @{self.usuario.username}"


@receiver(post_save, sender=User)
def criar_ou_atualizar_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        PerfilUsuario.objects.get_or_create(usuario=instance)
    else:
        PerfilUsuario.objects.get_or_create(usuario=instance)


class Seguindo(models.Model):
    seguidor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seguindo_set')
    seguido = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seguidores_set')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('seguidor', 'seguido')
        ordering = ['-criado_em']

    def __str__(self):
        return f"@{self.seguidor.username} segue @{self.seguido.username}"


class Ocorrencia(models.Model):
    CATEGORIA_CHOICES = [
        ('LIXO', 'Lixo / Entulho / Zeladoria'),
        ('ANIMAL', 'Animal Abandonado / Resgate'),
        ('PISTA', 'Perigos na Pista / Buracos / Obstruções'),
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
    
    solicitacoes_corresponsabilidade = models.ManyToManyField(
        User,
        related_name='solicitacoes_ocorrencias',
        blank=True
    )

    titulo = models.CharField(max_length=150)
    categoria = models.CharField(max_length=10, choices=CATEGORIA_CHOICES, default='LIXO')
    descricao = models.TextField()

    foto = models.ImageField(upload_to='ocorrencias/', verbose_name="Foto 1 (Principal)")
    foto2 = models.ImageField(upload_to='ocorrencias/', blank=True, null=True, verbose_name="Foto 2 (Opcional)")
    foto3 = models.ImageField(upload_to='ocorrencias/', blank=True, null=True, verbose_name="Foto 3 (Opcional)")

    endereco_referencia = models.CharField(max_length=255, verbose_name="Localização / Ponto de Referência")
    latitude = models.FloatField(default=-3.5622)
    longitude = models.FloatField(default=-41.0919)

    urgencia = models.CharField(max_length=10, choices=URGENCIA_CHOICES, default='MEDIA')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDENTE')

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    ultima_cobranca_mensal = models.DateTimeField(default=timezone.now)
    publicado_redes = models.BooleanField(default=False)

    def fotos_otimizadas_lista(self):
        otimizadas = []
        for url in self.fotos_lista():
            if '/upload/' in url:
                url = url.replace('/upload/', '/upload/f_auto,q_auto,w_900/')
            otimizadas.append(url)
        return otimizadas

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
    # Ocorrência agora é opcional (null=True) para permitir notificações de novo seguidor
    ocorrencia = models.ForeignKey(Ocorrencia, on_delete=models.CASCADE, related_name='alertas', null=True, blank=True)
    remetente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertas_enviados')
    destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alertas_recebidos')
    mensagem = models.CharField(max_length=255)
    lida = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f"Notificação de {self.remetente} para {self.destinatario}"