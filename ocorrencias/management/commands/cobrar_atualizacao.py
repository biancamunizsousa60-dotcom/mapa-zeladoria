from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from ocorrencias.models import Ocorrencia, NotificacaoAlerta

class Command(BaseCommand):
    help = 'Envia notificação mensal aos autores de ocorrências ainda não resolvidas.'

    def handle(self, *args, **kwargs):
        limite_30_dias = timezone.now() - timedelta(days=30)
        pendentes = Ocorrencia.objects.filter(
            status='PENDENTE',
            ultima_cobranca_mensal__lte=limite_30_dias
        )

        contador = 0
        for item in pendentes:
            mensagem = (
                f"Atualização Mensal: A situação '{item.titulo}' ainda consta como NÃO RESOLVIDA. "
                f"Por favor, acesse seu perfil e informe se o problema já foi solucionado."
            )
            
            # Cria notificação no painel do usuário
            NotificacaoAlerta.objects.create(
                ocorrencia=item,
                remetente=item.autor,
                destinatario=item.autor,
                mensagem=mensagem
            )

            # Envia e-mail se o usuário possuir endereço cadastrado
            if item.autor.email:
                send_mail(
                    subject=f"[Mapa Zeladoria] Atualização mensal: {item.titulo}",
                    message=mensagem,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[item.autor.email],
                    fail_silently=True,
                )

            item.ultima_cobranca_mensal = timezone.now()
            item.save()
            contador += 1

        self.stdout.write(self.style.SUCCESS(f'{contador} notificações mensais enviadas.'))