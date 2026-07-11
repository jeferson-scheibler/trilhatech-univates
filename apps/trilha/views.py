import json
import re
import secrets

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import TrilhaTicket, Rj45Score

RJ45_MAX_SCORE = 2000

_CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
_NAME_RE = re.compile(r'[^0-9A-Za-zÀ-ÿ .\'-]')


def _gen_code():
    return ''.join(secrets.choice(_CODE_ALPHABET) for _ in range(8))


def _fmt(code):
    return code[:4] + '-' + code[4:]


def _clean_code(code):
    return re.sub(r'[^0-9A-Z]', '', (code or '').upper())[:8]


def _clean_text(raw, maxlen):
    return _NAME_RE.sub('', str(raw or '')).strip()[:maxlen]


def home(request):
    """Landing pública simples com links para os dois experimentos."""
    return render(request, 'trilha/home.html')


def rj45_challenge(request):
    """
    Jogo público (Feira de Cursos) — sem login, sem dados do servidor.
    Todo o estado (rodada) vive no navegador do visitante; só a pontuação
    final e o ranking passam pelo servidor.
    """
    return render(request, 'trilha/rj45_challenge.html')


def desafios(request):
    """
    Mapa interativo público (Feira de Cursos) — sem login. O mapa oficial
    do campus é a base e os mini-desafios/códigos de placa vivem no
    template; o progresso do visitante fica no navegador dele.
    """
    return render(request, 'trilha/desafios.html')


def ranking(request):
    """Tela pública do ranking (telão) — sem login, auto-atualiza via API."""
    return render(request, 'trilha/ranking.html')


@csrf_exempt
@require_http_methods(['POST'])
def trilha_ticket(request):
    """
    Público: o visitante conclui a Trilha, informa o nome e recebe um código
    aleatório vinculado a esse nome. O código é apresentado na sala e digitado
    no desafio do RJ45 (possivelmente em outro dispositivo) para trazer o nome.
    """
    try:
        data = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'error': 'json'}, status=400)

    name = _clean_text(data.get('name'), 40)
    if len(name) < 2:
        return JsonResponse({'error': 'nome'}, status=400)
    school = _clean_text(data.get('school'), 40)

    for _ in range(12):
        code = _gen_code()
        if not TrilhaTicket.objects.filter(code=code).exists():
            TrilhaTicket.objects.create(code=code, name=name, school=school)
            return JsonResponse({'code': _fmt(code), 'name': name, 'school': school})
    return JsonResponse({'error': 'retry'}, status=503)


@require_http_methods(['GET'])
def trilha_lookup(request, code):
    """Público: dado o código, devolve nome e escola (para o RJ45 exibir)."""
    clean = _clean_code(code)
    if clean and clean == _clean_code(settings.TRILHA_MASTER_CODE):
        return JsonResponse({'found': True, 'master': True})
    ticket = TrilhaTicket.objects.filter(code=clean).first()
    if not ticket:
        return JsonResponse({'found': False}, status=404)
    if ticket.redeemed_at is None:
        ticket.redeemed_at = timezone.now()
        ticket.save(update_fields=['redeemed_at'])
    return JsonResponse({'found': True, 'name': ticket.name, 'school': ticket.school})


def _rj45_top(limit=3):
    return list(Rj45Score.objects.order_by('-score', 'updated_at').values('name', 'school', 'score')[:limit])


@require_http_methods(['GET'])
def rj45_leaderboard(request):
    """Público: ranking geral do RJ45. ?limit= define o tamanho (padrão 3)."""
    try:
        limit = int(request.GET.get('limit', 3))
    except (TypeError, ValueError):
        limit = 3
    limit = max(1, min(limit, 20))
    return JsonResponse({'top': _rj45_top(limit)})


@csrf_exempt
@require_http_methods(['POST'])
def rj45_score(request):
    """Público: registra a pontuação (guarda a melhor por nome) e devolve o top 3."""
    try:
        data = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'error': 'json'}, status=400)

    name = _clean_text(data.get('name'), 16)
    if len(name) < 2:
        return JsonResponse({'error': 'nome'}, status=400)
    school = _clean_text(data.get('school'), 40)
    try:
        score = int(data.get('score'))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'score'}, status=400)
    if score <= 0 or score > RJ45_MAX_SCORE:
        return JsonResponse({'error': 'score'}, status=400)

    obj, created = Rj45Score.objects.get_or_create(
        name_key=name.lower(), defaults={'name': name, 'school': school, 'score': score})
    if not created:
        obj.name = name
        if school:
            obj.school = school
        if score > obj.score:
            obj.score = score
        obj.save()
    return JsonResponse({'top': _rj45_top()})
