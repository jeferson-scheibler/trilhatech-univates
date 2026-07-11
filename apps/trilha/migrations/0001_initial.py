from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='TrilhaTicket',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(db_index=True, max_length=12, unique=True, verbose_name='Código')),
                ('name', models.CharField(max_length=40, verbose_name='Nome')),
                ('school', models.CharField(blank=True, max_length=40, verbose_name='Escola')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Criado em')),
                ('redeemed_at', models.DateTimeField(blank=True, null=True, verbose_name='Resgatado em')),
            ],
            options={
                'verbose_name': 'Ticket da Trilha',
                'verbose_name_plural': 'Tickets da Trilha',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Rj45Score',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=16, verbose_name='Nome')),
                ('name_key', models.CharField(db_index=True, max_length=16, unique=True)),
                ('school', models.CharField(blank=True, max_length=40, verbose_name='Escola')),
                ('score', models.PositiveIntegerField(default=0, verbose_name='Pontuação')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Atualizado em')),
            ],
            options={
                'verbose_name': 'Pontuação RJ45',
                'verbose_name_plural': 'Ranking RJ45',
                'ordering': ['-score', 'updated_at'],
            },
        ),
    ]
