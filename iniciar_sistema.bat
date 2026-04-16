@echo off
cd /d %~dp0

echo =====================================
echo Sistema iniciado com sucesso!
echo =====================================

:: Inicia o executável (que roda o Streamlit com 0.0.0.0)
start "" dist\run_app.exe

:: Aguarda alguns segundos para o servidor subir
timeout /t 5 >nul

:: Descobre o IP da máquina (primeiro IPv4 encontrado)
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do set IP=%%a
set IP=%IP: =%

echo Acesse no navegador: http://%IP%:8501

:: Abre automaticamente no navegador
start "" http://%IP%:8501

pause
