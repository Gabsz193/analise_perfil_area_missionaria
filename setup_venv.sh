#!/bin/bash
set -e

echo "=== Criando ambiente virtual .venv ==="
python3 -m venv .venv

echo "=== Instalando dependências ==="
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

echo "=== Atualizando requirements.txt com versões congeladas ==="
.venv/bin/pip freeze > requirements.txt

echo "=== Executando a análise ==="
.venv/bin/python analise_perfil.py
