#!/bin/bash
# StormConsultas - Script de Inicialização Rápida
# Linux/macOS

echo ""
echo "========================================"
echo "  StormConsultas 2.0"
echo "  Sistema Profissional de Consultas"
echo "========================================"
echo ""

# Verifica se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "[ERRO] Python não encontrado!"
    echo "Por favor, instale Python 3.10 ou superior."
    exit 1
fi

echo "[INFO] Python encontrado!"
echo ""

# Verifica se venv existe
if [ ! -d "venv" ]; then
    echo "[INFO] Criando ambiente virtual..."
    python3 -m venv venv
    echo "[OK] Ambiente virtual criado!"
    echo ""
fi

# Ativa venv
echo "[INFO] Ativando ambiente virtual..."
source venv/bin/activate

# Instala dependências
echo "[INFO] Verificando dependências..."
pip install -q -r requirements.txt
echo "[OK] Dependências instaladas!"
echo ""

# Executa aplicação
echo "[INFO] Iniciando StormConsultas..."
echo ""
python app.py

# Desativa venv ao fechar
deactivate
