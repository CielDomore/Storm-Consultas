@echo off
REM StormConsultas - Script de Inicialização Rápida
REM Windows

echo.
echo ========================================
echo   StormConsultas 2.0
echo   Sistema Profissional de Consultas
echo ========================================
echo.

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo Por favor, instale Python 3.10 ou superior.
    pause
    exit /b 1
)

echo [INFO] Python encontrado!
echo.

REM Verifica se venv existe
if not exist "venv\" (
    echo [INFO] Criando ambiente virtual...
    python -m venv venv
    echo [OK] Ambiente virtual criado!
    echo.
)

REM Ativa venv
echo [INFO] Ativando ambiente virtual...
call venv\Scripts\activate.bat

REM Instala dependências
echo [INFO] Verificando dependencias...
pip install -q -r requirements.txt
echo [OK] Dependencias instaladas!
echo.

REM Executa aplicação
echo [INFO] Iniciando StormConsultas...
echo.
python app.py

REM Desativa venv ao fechar
deactivate
