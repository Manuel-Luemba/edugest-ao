@echo off
chcp 65001 >nul
title EduGest SaaS - Inicializador do Sistema Escolar
cls

echo =====================================================================
echo           EDGEST SAAS - SISTEMA ESCOLAR MULTITENANT
echo =====================================================================
echo.

set "BASE_DIR=%~dp0"
set "BACKEND_DIR=%BASE_DIR%backend"
set "FRONTEND_DIR=%BASE_DIR%frontend"
set "PYTHON_EXE=%BACKEND_DIR%\.venv\Scripts\python.exe"

:: 1. Verificar ambiente virtual Python
if not exist "%PYTHON_EXE%" (
    echo [ERRO] Ambiente virtual Python não encontrado em:
    echo        "%PYTHON_EXE%"
    echo.
    echo Crie o venv executando:
    echo   cd "%BACKEND_DIR%" ^&^& python -m venv .venv ^&^& .venv\Scripts\pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

:: 2. Verificar Docker Desktop e Base de Dados
echo [*] A verificar se o motor Docker está ativo...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] O motor Docker não respondeu de imediato.
    echo [*] A tentar inicializar o Docker Desktop automaticamente...
    if exist "C:\Program Files\Docker\Docker\Docker Desktop.exe" (
        start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    )
    echo [*] A aguardar que o Docker Desktop fique pronto (pode levar 15-25 segundos)...
    
    set /a DOCKER_RETRY=0
    :WAIT_DOCKER_LOOP
    timeout /t 3 /nobreak >nul
    docker info >nul 2>&1
    if %errorlevel% equ 0 goto DOCKER_PRONTO
    set /a DOCKER_RETRY+=1
    if %DOCKER_RETRY% geq 15 goto DOCKER_FALHA
    echo     A aguardar motor Docker... [tentativa %DOCKER_RETRY%/15]
    goto WAIT_DOCKER_LOOP
)

:DOCKER_PRONTO
echo [OK] Motor Docker ativo e operacional!
echo.
echo [*] A verificar o container da Base de Dados ('escolar-postgres')...

docker inspect escolar-postgres >nul 2>&1
if %errorlevel% neq 0 (
    echo [*] O container 'escolar-postgres' ainda não existe neste Docker.
    echo [*] A criar e iniciar o container PostgreSQL (porta 5433)...
    docker run -d --name escolar-postgres -p 5433:5432 -e POSTGRES_DB=escolar_db -e POSTGRES_USER=escolar_user -e POSTGRES_PASSWORD=escolar_pass postgres:15-alpine
    if %errorlevel% neq 0 (
        echo [ERRO] Falha ao criar container Docker 'escolar-postgres'.
        pause
        exit /b 1
    )
    echo [*] A aguardar 5 segundos para a base de dados inicializar...
    timeout /t 5 /nobreak >nul
    echo [*] A aplicar esquemas e migrações iniciais...
    "%PYTHON_EXE%" "%BACKEND_DIR%\manage.py" migrate_schemas --shared
    "%PYTHON_EXE%" "%BACKEND_DIR%\manage.py" migrate_schemas --tenant
    echo [*] A carregar dados de demonstração (escola, alunos, pautas)...
    "%PYTHON_EXE%" "%BACKEND_DIR%\manage.py" seed_demo
) else (
    echo [*] Container 'escolar-postgres' encontrado. A garantir que está em execução...
    docker start escolar-postgres >nul 2>&1
    timeout /t 2 /nobreak >nul
)

:: 3. Teste de Conexão à Porta da Base de Dados
echo [*] A validar comunicação com o PostgreSQL (127.0.0.1:5433)...
"%PYTHON_EXE%" -c "import socket; s = socket.socket(); s.settimeout(4); s.connect(('127.0.0.1', 5433)); s.close()" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [ERRO CRÍTICO] A base de dados não está acessível na porta 5433.
    echo Certifique-se de que o container 'escolar-postgres' está a correr no Docker Desktop.
    echo.
    pause
    exit /b 1
)
echo [OK] Base de Dados PostgreSQL operacional na porta 5433!
echo.

:: 4. Iniciar Backend Django
echo [*] A iniciar Servidor Backend Django (Porta 8002)...
start "EduGest Backend (Django :8002)" cmd /k "cd /d "%BACKEND_DIR%" && "%PYTHON_EXE%" manage.py runserver 127.0.0.1:8002"

:: Pausa breve para permitir arranque do Django
timeout /t 3 /nobreak >nul

:: 5. Iniciar Frontend Vite (Vue 3 + Tailwind CSS)
echo [*] A iniciar Servidor Frontend Vite (Porta 5174)...
start "EduGest Frontend (Vite :5174)" cmd /k "cd /d "%FRONTEND_DIR%" && npm.cmd run dev"

:: Pausa breve para arranque do Vite
timeout /t 3 /nobreak >nul

:: 6. Abrir no Navegador Padrão
echo.
echo [*] A abrir aplicação no navegador padrão: http://localhost:5174/
start http://localhost:5174/

echo.
echo =====================================================================
echo [SUCESSO] Todos os serviços foram disparados!
echo.
echo  - Frontend Web:   http://localhost:5174/
echo  - Backend API:    http://127.0.0.1:8002/
echo  - Validador QR:   http://localhost:5174/verificar/MED-AO-2026-X8849
echo.
echo  Credenciais Demo:
echo   * Diretor Geral:   diretor      (Senha: 123456)
echo   * Professor:       prof.silva   (Senha: 123456)
echo   * Aluno:           l.baptista   (Senha: 123456)
echo   * SuperAdmin SaaS: admin        (Senha: admin)
echo.
echo Pode fechar esta janela após a abertura do sistema.
echo =====================================================================
echo.
pause
exit /b 0

:DOCKER_FALHA
echo.
echo =====================================================================
echo [ERRO] O Docker Desktop não está em execução ou não respondeu a tempo!
echo =====================================================================
echo O sistema escolar necessita da base de dados PostgreSQL para funcionar.
echo.
echo Para resolver:
echo   1. Abra o 'Docker Desktop' através do menu Iniciar do Windows.
echo   2. Aguarde que a janela do Docker Desktop mostre o ícone verde (Engine running).
echo   3. Volte a clicar duas vezes neste ficheiro 'iniciar_sistema.bat'.
echo =====================================================================
echo.
pause
exit /b 1
