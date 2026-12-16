import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.conf import settings
from django.db.models import Q
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Ocorrencia, NotificacaoAlerta, Comentario, PerfilUsuario, Seguindo
from .forms import OcorrenciaForm, OcorrenciaEditForm, PerfilForm, UsuarioUpdateForm


def publicar_nas_redes_sociais(ocorrencia, request):
    token = settings.META_ACCESS_TOKEN
    fb_page_id = settings.FACEBOOK_PAGE_ID
    ig_user_id = settings.INSTAGRAM_BUSINESS_ID

    if not token:
        return False

    imagem_url = request.build_absolute_uri(ocorrencia.foto.url)
    legenda = (
        f"🚨 ALERTA DE {ocorrencia.get_categoria_display().upper()} 🚨\n\n"
        f"📌 {ocorrencia.titulo}\n"
        f"⚠️ Urgência: {ocorrencia.get_urgencia_display()}\n"
        f"📍 Local: {ocorrencia.endereco_referencia}\n"
        f"📝 {ocorrencia.descricao}\n\n"
        f"Publicado por: @{ocorrencia.autor.username}\n"
        f"#ZeladoriaUrbana #ResgateAnimal #MapaColaborativo"
    )

    try:
        if fb_page_id:
            fb_url = f"https://graph.facebook.com/v19.0/{fb_page_id}/photos"
            requests.post(fb_url, data={
                'url': imagem_url,
                'caption': legenda,
                'access_token': token
            }, timeout=10)

        if ig_user_id and imagem_url.startswith('https://'):
            ig_media_url = f"https://graph.facebook.com/v19.0/{ig_user_id}/media"
            res_container = requests.post(ig_media_url, data={
                'image_url': imagem_url,
                'caption': legenda,
                'access_token': token
            }, timeout=10).json()

            creation_id = res_container.get('id')
            if creation_id:
                ig_publish_url = f"https://graph.facebook.com/v19.0/{ig_user_id}/media_publish"
                requests.post(ig_publish_url, data={
                    'creation_id': creation_id,
                    'access_token': token
                }, timeout=10)

        ocorrencia.publicado_redes = True
        ocorrencia.save()
        return True
    except Exception as e:
        print(f"Erro ao integrar com Meta API: {e}")
        return False


def home(request):
    ocorrencias_qs = Ocorrencia.objects.select_related('autor').prefetch_related('co_responsaveis', 'comentarios')
    usuarios = User.objects.exclude(id=request.user.id) if request.user.is_authenticated else User.objects.all()

    status_filtro = request.GET.get('status')
    if status_filtro in ['PENDENTE', 'RESOLVIDO']:
        ocorrencias_qs = ocorrencias_qs.filter(status=status_filtro)

    # Paginação do feed (9 ocorrências por página)
    paginator = Paginator(ocorrencias_qs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    alertas_nao_lidos = []
    if request.user.is_authenticated:
        alertas_nao_lidos = NotificacaoAlerta.objects.filter(destinatario=request.user, lida=False)

    context = {
        'ocorrencias': page_obj,             # Feed paginado (9 por página)
        'ocorrencias_mapa': ocorrencias_qs,  # Todos os pontos filtrados para o mapa
        'usuarios': usuarios,
        'alertas_nao_lidos': alertas_nao_lidos,
    }
    return render(request, 'ocorrencias/home.html', context)


def pesquisar(request):
    termo = request.GET.get('q', '').strip()
    ocorrencias_encontradas = Ocorrencia.objects.none()
    usuarios_encontrados = User.objects.none()

    if termo:
        ocorrencias_encontradas = Ocorrencia.objects.filter(
            Q(titulo__icontains=termo) |
            Q(descricao__icontains=termo) |
            Q(endereco_referencia__icontains=termo)
        ).distinct()

        usuarios_encontrados = User.objects.filter(
            Q(username__icontains=termo) |
            Q(first_name__icontains=termo) |
            Q(last_name__icontains=termo)
        ).distinct()
    else:
        usuarios_encontrados = User.objects.all().order_by('-date_joined')[:12]

    ids_seguindo = []
    if request.user.is_authenticated:
        ids_seguindo = list(Seguindo.objects.filter(seguidor=request.user).values_list('seguido_id', flat=True))

    return render(request, 'ocorrencias/pesquisar.html', {
        'termo': termo,
        'ocorrencias_encontradas': ocorrencias_encontradas,
        'usuarios_encontrados': usuarios_encontrados,
        'ids_seguindo': ids_seguindo,
    })


def detalhe_ocorrencia(request, pk):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
    usuarios = User.objects.exclude(id=request.user.id) if request.user.is_authenticated else User.objects.all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Faça login para comentar nesta ocorrência.')
            return redirect('account_login')

        texto = request.POST.get('texto', '').strip()
        if texto:
            Comentario.objects.create(
                ocorrencia=ocorrencia,
                autor=request.user,
                texto=texto
            )
            messages.success(request, 'Comentário adicionado!')
            return redirect('detalhe_ocorrencia', pk=ocorrencia.pk)

    return render(request, 'ocorrencias/detalhe.html', {
        'ocorrencia': ocorrencia,
        'usuarios': usuarios,
    })


@login_required
def criar_ocorrencia(request):
    if request.method == 'POST':
        form = OcorrenciaForm(request.POST, request.FILES)
        if form.is_valid():
            ocorrencia = form.save(commit=False)
            ocorrencia.autor = request.user
            ocorrencia.save()

            enviado = publicar_nas_redes_sociais(ocorrencia, request)
            if enviado:
                messages.success(request, 'Ocorrência registrada e publicada automaticamente no Instagram e Facebook!')
            else:
                messages.success(request, 'Ocorrência registrada no mapa!')

            return redirect('home')
    else:
        form = OcorrenciaForm()
    return render(request, 'ocorrencias/criar.html', {'form': form})


@login_required
def editar_ocorrencia(request, pk):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)

    if request.user != ocorrencia.autor and request.user not in ocorrencia.co_responsaveis.all():
        messages.error(request, 'Você não tem permissão para editar esta publicação.')
        return redirect('home')

    if request.method == 'POST':
        form = OcorrenciaEditForm(request.POST, request.FILES, instance=ocorrencia)
        if form.is_valid():
            obj = form.save(commit=False)

            if request.POST.get('remover_foto2') == 'on':
                obj.foto2.delete(save=False)
                obj.foto2 = None
            if request.POST.get('remover_foto3') == 'on':
                obj.foto3.delete(save=False)
                obj.foto3 = None

            obj.save()
            messages.success(request, 'Situação da publicação atualizada com sucesso!')
            return redirect('detalhe_ocorrencia', pk=ocorrencia.pk)
    else:
        form = OcorrenciaEditForm(instance=ocorrencia)

    return render(request, 'ocorrencias/editar.html', {'form': form, 'ocorrencia': ocorrencia})


@login_required
def assumir_corresponsabilidade(request, pk):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)

    if request.user == ocorrencia.autor:
        messages.info(request, 'Você já é o autor principal desta publicação.')
    elif request.user in ocorrencia.co_responsaveis.all():
        ocorrencia.co_responsaveis.remove(request.user)
        messages.info(request, 'Você deixou de ser co-responsável por este alerta.')
    elif request.user in ocorrencia.solicitacoes_corresponsabilidade.all():
        ocorrencia.solicitacoes_corresponsabilidade.remove(request.user)
        messages.info(request, 'Solicitação de co-responsabilidade cancelada.')
    else:
        ocorrencia.solicitacoes_corresponsabilidade.add(request.user)
        NotificacaoAlerta.objects.create(
            ocorrencia=ocorrencia,
            remetente=request.user,
            destinatario=ocorrencia.autor,
            mensagem=f"@{request.user.username} pediu para ajudar e ser co-responsável nesta ocorrência."
        )
        messages.success(request, 'Solicitação enviada! Aguarde o autor da publicação aprovar seu pedido.')

    next_url = request.META.get('HTTP_REFERER')
    return redirect(next_url or 'home')


@login_required
def aprovar_corresponsabilidade(request, pk, user_id):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
    if request.user != ocorrencia.autor:
        messages.error(request, 'Apenas o autor da publicação pode aprovar solicitações.')
        return redirect('detalhe_ocorrencia', pk=pk)

    candidato = get_object_or_404(User, id=user_id)
    if candidato in ocorrencia.solicitacoes_corresponsabilidade.all():
        ocorrencia.solicitacoes_corresponsabilidade.remove(candidato)
        ocorrencia.co_responsaveis.add(candidato)
        NotificacaoAlerta.objects.create(
            ocorrencia=ocorrencia,
            remetente=request.user,
            destinatario=candidato,
            mensagem=f"@{request.user.username} aceitou seu pedido! Agora você é co-responsável e pode editar esta ocorrência."
        )
        messages.success(request, f'@{candidato.username} agora é co-responsável pela ocorrência!')

    return redirect('detalhe_ocorrencia', pk=pk)


@login_required
def recusar_corresponsabilidade(request, pk, user_id):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
    if request.user != ocorrencia.autor:
        messages.error(request, 'Apenas o autor da publicação pode recusar solicitações.')
        return redirect('detalhe_ocorrencia', pk=pk)

    candidato = get_object_or_404(User, id=user_id)
    if candidato in ocorrencia.solicitacoes_corresponsabilidade.all():
        ocorrencia.solicitacoes_corresponsabilidade.remove(candidato)
        NotificacaoAlerta.objects.create(
            ocorrencia=ocorrencia,
            remetente=request.user,
            destinatario=candidato,
            mensagem=f"@{request.user.username} não aceitou a solicitação de co-responsabilidade nesta ocorrência."
        )
        messages.info(request, f'Solicitação de @{candidato.username} recusada.')

    return redirect('detalhe_ocorrencia', pk=pk)


@login_required
def enviar_alerta_usuario(request, pk):
    if request.method == 'POST':
        ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
        destinatario_id = request.POST.get('destinatario_id')
        mensagem = request.POST.get('mensagem', 'Precisamos da sua ajuda neste ponto!')

        destinatario = get_object_or_404(User, id=destinatario_id)
        NotificacaoAlerta.objects.create(
            ocorrencia=ocorrencia,
            remetente=request.user,
            destinatario=destinatario,
            mensagem=mensagem
        )
        messages.success(request, f'Alerta enviado com sucesso para @{destinatario.username}!')
    next_url = request.META.get('HTTP_REFERER')
    return redirect(next_url or 'home')


@login_required
def toggle_seguir_usuario(request, username):
    usuario_alvo = get_object_or_404(User, username=username)

    if usuario_alvo == request.user:
        messages.warning(request, 'Você não pode seguir a si mesmo.')
        return redirect('perfil_usuario', username=username)

    relacao, criada = Seguindo.objects.get_or_create(
        seguidor=request.user,
        seguido=usuario_alvo
    )

    if criada:
        NotificacaoAlerta.objects.create(
            ocorrencia=None,
            remetente=request.user,
            destinatario=usuario_alvo,
            mensagem=f"@{request.user.username} começou a seguir você!"
        )
        messages.success(request, f'Você agora está seguindo @{usuario_alvo.username}!')
    else:
        relacao.delete()
        messages.info(request, f'Você deixou de seguir @{usuario_alvo.username}.')

    next_url = request.META.get('HTTP_REFERER')
    return redirect(next_url or 'perfil_usuario', username=username)


def perfil_usuario(request, username):
    usuario_perfil = get_object_or_404(User, username=username)
    perfil, _ = PerfilUsuario.objects.get_or_create(usuario=usuario_perfil)

    if request.method == 'POST' and request.user == usuario_perfil:
        form_usuario = UsuarioUpdateForm(request.POST, instance=usuario_perfil)
        form_perfil = PerfilForm(request.POST, request.FILES, instance=perfil)
        if form_usuario.is_valid() and form_perfil.is_valid():
            user_salvo = form_usuario.save()
            if request.POST.get('remover_foto_perfil') == 'on' and perfil.foto_perfil:
                perfil.foto_perfil.delete(save=False)
                perfil.foto_perfil = None
            form_perfil.save()
            messages.success(request, 'Dados e foto do perfil atualizados!')
            return redirect('perfil_usuario', username=user_salvo.username)
        else:
            messages.error(request, 'Não foi possível salvar. Verifique se esse nome de usuário já está em uso.')
    else:
        form_usuario = UsuarioUpdateForm(instance=usuario_perfil)
        form_perfil = PerfilForm(instance=perfil)

    publicacoes = Ocorrencia.objects.filter(
        Q(autor=usuario_perfil) | Q(co_responsaveis=usuario_perfil)
    ).distinct()

    amigos_seguindo = [s.seguido for s in Seguindo.objects.filter(seguidor=usuario_perfil).select_related('seguido')]
    seguidores = [s.seguidor for s in Seguindo.objects.filter(seguido=usuario_perfil).select_related('seguidor')]

    ja_segue = False
    ids_que_eu_sigo = []
    notificacoes_recebidas = []

    if request.user.is_authenticated:
        ja_segue = Seguindo.objects.filter(seguidor=request.user, seguido=usuario_perfil).exists()
        ids_que_eu_sigo = list(Seguindo.objects.filter(seguidor=request.user).values_list('seguido_id', flat=True))
        if request.user == usuario_perfil:
            notificacoes_recebidas = NotificacaoAlerta.objects.filter(destinatario=request.user)[:15]
            NotificacaoAlerta.objects.filter(destinatario=request.user, lida=False).update(lida=True)

    return render(request, 'ocorrencias/perfil.html', {
        'usuario_perfil': usuario_perfil,
        'perfil': perfil,
        'form_usuario': form_usuario,
        'form_perfil': form_perfil,
        'publicacoes': publicacoes,
        'amigos_seguindo': amigos_seguindo,
        'seguidores': seguidores,
        'ja_segue': ja_segue,
        'ids_que_eu_sigo': ids_que_eu_sigo,
        'notificacoes_recebidas': notificacoes_recebidas,
        'faixa_estrelas': range(1, 6),
    })


def buscar_enderecos(request):
    termo = request.GET.get('q', '').strip()
    if len(termo) < 3:
        return JsonResponse([], safe=False)

    consulta = termo if 'viçosa' in termo.lower() else f"{termo}, Viçosa do Ceará, CE"

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'format': 'json',
        'q': consulta,
        'countrycodes': 'br',
        'limit': 5,
        'addressdetails': 1,
    }
    headers = {
        'User-Agent': 'MapaZeladoria/1.0 (contato@mapazeladoria.org)'
    }

    try:
        resposta = requests.get(url, params=params, headers=headers, timeout=5)
        resposta.raise_for_status()
        dados = resposta.json()
        resultados = [
            {
                'display_name': item.get('display_name'),
                'lat': item.get('lat'),
                'lon': item.get('lon'),
            }
            for item in dados
        ]
        return JsonResponse(resultados, safe=False)
    except requests.RequestException:
        return JsonResponse([], safe=False)


def sobre(request):
    return render(request, 'ocorrencias/sobre.html')


def privacidade(request):
    return render(request, 'ocorrencias/privacidade.html')