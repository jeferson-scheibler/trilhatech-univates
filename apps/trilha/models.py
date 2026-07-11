from django.db import models


class TrilhaTicket(models.Model):
    """
    Vínculo nome -> código gerado quando o visitante conclui a Trilha Tech.
    Público (sem login). O código é apresentado na sala e digitado no
    desafio do RJ45 para trazer o nome do jogador entre dispositivos.
    """
    code = models.CharField(max_length=12, unique=True, db_index=True, verbose_name='Código')
    name = models.CharField(max_length=40, verbose_name='Nome')
    school = models.CharField(max_length=40, blank=True, verbose_name='Escola')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    redeemed_at = models.DateTimeField(null=True, blank=True, verbose_name='Resgatado em')

    class Meta:
        verbose_name = 'Ticket da Trilha'
        verbose_name_plural = 'Tickets da Trilha'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} · {self.name}'


class Rj45Score(models.Model):
    """
    Ranking geral (compartilhado) do Desafio RJ45. Guarda a melhor
    pontuação por nome, para funcionar entre vários tablets/kiosks.
    """
    name = models.CharField(max_length=16, verbose_name='Nome')
    name_key = models.CharField(max_length=16, unique=True, db_index=True)
    school = models.CharField(max_length=40, blank=True, verbose_name='Escola')
    score = models.PositiveIntegerField(default=0, verbose_name='Pontuação')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Atualizado em')

    class Meta:
        verbose_name = 'Pontuação RJ45'
        verbose_name_plural = 'Ranking RJ45'
        ordering = ['-score', 'updated_at']

    def __str__(self):
        return f'{self.name}: {self.score}'
