# Trilha Tech

Duas experiências públicas (sem login) feitas para a Feira de Cursos do Laboratório de Redes:

- **Mapa de Desafios** (`/desafios/`) — mapa interativo do campus; cada ponto pede o código de uma placa física e libera um mini-desafio de lógica/tecnologia. Ao concluir todos, gera um código para o **Desafio Final**, presencial.
- **Desafio RJ45** (`/rj45-challenge/`) — jogo de memória: memorize a ordem das cores do cabo de rede e reproduza contra o tempo. Quem chegou pela Trilha entra digitando o código recebido; o nome já vem preenchido.
- **Ranking** (`/ranking/`) — telão público com o Top 10 do Desafio RJ45, pensado para ficar num monitor no estande.

É um projeto Django pequeno e autocontido: **SQLite por padrão, sem Postgres, sem Redis, sem Celery, sem e-mail**. O objetivo é subir numa VM nova em poucos minutos.

---

## 1. Requisitos

- Python 3.10+ (funciona bem em 3.11/3.12 também)
- Git

Nada além disso é necessário para rodar.

## 2. Clonar e preparar o ambiente

```bash
git clone https://github.com/jeferson-scheibler/trilhatech-univates.git
cd trilhatech-univates

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## 3. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Abra o `.env` e ajuste pelo menos:

| Variável | O que é | Exemplo |
|---|---|---|
| `SECRET_KEY` | chave secreta do Django — gere uma nova, nunca reaproveite a do exemplo | veja o comando abaixo |
| `DEBUG` | `False` em produção | `False` |
| `ALLOWED_HOSTS` | IP/domínio pelo qual a VM será acessada | `192.168.1.50,trilha.univates.br` |
| `TRILHA_MASTER_CODE` | código de "modo livre" do RJ45 (não conta no ranking) — troque antes do evento | qualquer string sua |

Gerar uma `SECRET_KEY` nova:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

## 4. Banco de dados e arquivos estáticos

```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

Isso cria o `db.sqlite3` (ranking e códigos da trilha ficam nele) e junta os arquivos estáticos (CSS/JS/imagens) em `staticfiles/`, já servidos automaticamente pelo Whitenoise — **não precisa de Nginx configurado à parte para servir estático**, embora usar um proxy na frente (passo 6) ainda seja recomendado para HTTPS.

O mapa do campus e as imagens dos desafios (fibra, Wi-Fi, rádio, satélite, logo do Python) já vêm no repositório em `static/img/` — nada a enviar manualmente.

## 5. Testar localmente

```bash
python manage.py runserver 0.0.0.0:8000
```

Abra `http://localhost:8000/` — deve aparecer a página inicial com os dois cartões (Mapa de Desafios / Desafio RJ45).

Isso já é suficiente para testar tudo antes de ir para produção. Pare o servidor com `Ctrl+C`.

## 6. Rodar em produção (gunicorn + systemd + Nginx)

Este é o mesmo padrão usado no LabMaker; adapte os caminhos se instalar em outro lugar.

**6.1. Gunicorn via systemd** — crie `/etc/systemd/system/trilhatech-gunicorn.service`:

```ini
[Unit]
Description=Trilha Tech Gunicorn
After=network.target

[Service]
User=SEU_USUARIO
Group=SEU_USUARIO
WorkingDirectory=/opt/trilhatech-univates
EnvironmentFile=/opt/trilhatech-univates/.env
ExecStart=/opt/trilhatech-univates/.venv/bin/gunicorn --workers 3 --bind unix:/opt/trilhatech-univates/trilhatech.sock trilhatech.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now trilhatech-gunicorn
```

**6.2. Nginx** como proxy reverso — `/etc/nginx/sites-available/trilhatech`:

```nginx
server {
    listen 80;
    server_name SEU_DOMINIO_OU_IP;

    location /static/ {
        alias /opt/trilhatech-univates/staticfiles/;
    }

    location / {
        proxy_pass http://unix:/opt/trilhatech-univates/trilhatech.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/trilhatech /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

Para HTTPS, o mais simples é `sudo certbot --nginx -d SEU_DOMINIO` (Let's Encrypt) se a VM tiver um domínio público; sem domínio, um certificado autoassinado funciona para uso interno no estande (defina `SECURE_SSL_REDIRECT=True` no `.env` depois de ativar o TLS).

## 7. Acessando

| Página | URL |
|---|---|
| Início | `/` |
| Mapa de Desafios (Trilha) | `/desafios/` |
| Desafio RJ45 | `/rj45-challenge/` |
| Ranking (telão) | `/ranking/` |
| Admin do Django | `/admin/` |

Para acessar o `/admin/` (ver/editar os tickets da trilha e o ranking), crie um superusuário:

```bash
python manage.py createsuperuser
```

---

## Como funciona por baixo

- **Sem contas de usuário.** Todas as páginas são públicas; o progresso de cada visitante na Trilha fica no `localStorage` do navegador dele.
- **Códigos da Trilha** (`TrilhaTicket`) — cada placa física no mapa tem um código embutido no `desafios.html` (edite o array `POINTS` no template para trocar os textos/desafios/códigos). Ao concluir todos os desafios, o visitante informa nome + escola e o servidor gera um **código aleatório de 8 caracteres**, salvo no banco e vinculado a esse nome.
- **Ligação Trilha → RJ45** — no Desafio RJ45, o visitante digita esse código; o app consulta `GET /api/trilha/lookup/<code>/` e já preenche o nome/escola dele, sem perguntar de novo. Cada código vale **2 tentativas** de jogo.
- **Modo livre/demonstração** — digitar o `TRILHA_MASTER_CODE` (definido no `.env`) no RJ45 libera jogo ilimitado sem contar no ranking; útil para a equipe testar ou demonstrar o jogo.
- **Ranking geral** (`Rj45Score`) — compartilhado entre todos os tablets/kiosks via `GET/POST /api/rj45/*`; guarda a melhor pontuação por nome. A página `/ranking/` só lê esse endpoint e atualiza sozinha a cada 10s.

## Editando os desafios

Os 9 mini-desafios da Trilha (mais o desafio final) estão definidos no array `POINTS`, no `<script>` de `templates/trilha/desafios.html`. Cada item define: posição no mapa (`x`/`y` em porcentagem), código da placa, pergunta e tipo de interação (múltipla escolha, arrastar, jogo lógico, etc.). Para reposicionar um ponto sobre a imagem do mapa, abra `/desafios/?calibrate=1` e clique no local exato — as coordenadas são copiadas automaticamente.

## Zerando os dados entre eventos

```bash
python manage.py shell -c "
from apps.trilha.models import TrilhaTicket, Rj45Score
TrilhaTicket.objects.all().delete()
Rj45Score.objects.all().delete()
"
```

Isso limpa o ranking e os códigos gerados no servidor. O progresso salvo no navegador de cada visitante (localStorage) não é afetado por isso — quem quiser refazer a trilha no mesmo aparelho pode usar o botão "zerar progresso" na própria página.

## Banco de dados (opcional: Postgres)

O SQLite já é suficiente para o volume de uma feira. Se preferir Postgres mesmo assim, instale `psycopg2-binary` (`pip install psycopg2-binary`) e troque o bloco `DATABASES` em `trilhatech/settings.py` pelo padrão `django.db.backends.postgresql`, apontando para as credenciais do seu banco.
