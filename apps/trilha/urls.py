from django.urls import path
from . import views

app_name = 'trilha'

urlpatterns = [
    path('', views.home, name='home'),
    path('desafios/', views.desafios, name='desafios'),
    path('rj45-challenge/', views.rj45_challenge, name='rj45_challenge'),
    path('ranking/', views.ranking, name='ranking'),

    path('api/trilha/ticket/', views.trilha_ticket, name='trilha_ticket'),
    path('api/trilha/lookup/<str:code>/', views.trilha_lookup, name='trilha_lookup'),
    path('api/rj45/leaderboard/', views.rj45_leaderboard, name='rj45_leaderboard'),
    path('api/rj45/score/', views.rj45_score, name='rj45_score'),
]
