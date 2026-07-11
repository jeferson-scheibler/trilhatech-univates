from django.contrib import admin
from .models import TrilhaTicket, Rj45Score


@admin.register(TrilhaTicket)
class TrilhaTicketAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'school', 'created_at', 'redeemed_at')
    search_fields = ('code', 'name', 'school')
    list_filter = ('redeemed_at',)
    ordering = ('-created_at',)


@admin.register(Rj45Score)
class Rj45ScoreAdmin(admin.ModelAdmin):
    list_display = ('name', 'school', 'score', 'updated_at')
    search_fields = ('name', 'school')
    ordering = ('-score', 'updated_at')
