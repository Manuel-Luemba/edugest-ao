#!/usr/bin/env bash
# Script de build automatico para Render.com (EduGest AO - Multitenant)
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput

# 1. Migrar o schema publico (clientes, dominios, superadmin)
python manage.py migrate_schemas --shared --noinput

# 2. Aplicar migracoes em todos os schemas de escolas ja existentes
python manage.py migrate_schemas --tenant --noinput

# 3. Garantir tenant publico e escola de demonstracao (idempotente)
python manage.py seed_demo
