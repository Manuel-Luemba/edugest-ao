@echo off
chcp 65001 >nul
title EduGest SaaS - Parar Serviços
cls

echo =====================================================================
echo           EDGEST SAAS - ENCERRAR TODOS OS SERVIÇOS
echo =====================================================================
echo.

echo [*] A encerrar processos do backend e frontend...
taskkill /F /FI "WINDOWTITLE eq EduGest Backend*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq EduGest Frontend*" >nul 2>&1

:: Parar processos residuais de node/python nas portas do projeto se necessário
echo [OK] Serviços encerrados com sucesso.
echo =====================================================================
pause
