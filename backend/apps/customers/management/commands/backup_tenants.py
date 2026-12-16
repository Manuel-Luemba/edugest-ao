import os
import sys
import subprocess
import datetime
from pathlib import Path
from django.core.management.base import BaseCommand
from django.conf import settings
from apps.customers.models import Client

class Command(BaseCommand):
    help = 'Executa backup integral ou por schema da base de dados PostgreSQL'

    def add_arguments(self, parser):
        parser.add_argument('--schema', type=str, help='Nome do schema específico da escola (opcional)')

    def handle(self, *args, **options):
        schema = options.get('schema')
        backup_dir = settings.BASE_DIR / 'backups'
        os.makedirs(backup_dir, exist_ok=True)

        now_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        db_conf = settings.DATABASES['default']
        
        db_name = db_conf.get('NAME')
        db_user = db_conf.get('USER')
        db_host = db_conf.get('HOST')
        db_port = str(db_conf.get('PORT'))
        os.environ['PGPASSWORD'] = str(db_conf.get('PASSWORD', ''))

        if schema:
            filename = f"backup_{schema}_{now_str}.sql"
            filepath = backup_dir / filename
            self.stdout.write(self.style.WARNING(f"Iniciando backup do schema da escola '{schema}'..."))
            cmd = [
                'docker', 'exec', '-e', f'PGPASSWORD={os.environ["PGPASSWORD"]}',
                'escolar-postgres', 'pg_dump',
                '-U', db_user,
                '-d', db_name,
                '-n', schema,
            ]
        else:
            filename = f"backup_full_cluster_{now_str}.sql"
            filepath = backup_dir / filename
            self.stdout.write(self.style.WARNING(f"Iniciando backup integral de todas as escolas (Cluster SaaS)..."))
            cmd = [
                'docker', 'exec', '-e', f'PGPASSWORD={os.environ["PGPASSWORD"]}',
                'escolar-postgres', 'pg_dump',
                '-U', db_user,
                '-d', db_name,
            ]

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                res = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
            
            if res.returncode == 0 and os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                size_kb = os.path.getsize(filepath) / 1024
                self.stdout.write(self.style.SUCCESS(
                    f"[SUCESSO] Backup gravado com sucesso!\n"
                    f"Ficheiro: {filepath}\n"
                    f"Tamanho: {size_kb:.2f} KB"
                ))
            else:
                self.stdout.write(self.style.ERROR(f"Falha ao gerar backup: {res.stderr}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Erro na execução do backup: {str(e)}"))
