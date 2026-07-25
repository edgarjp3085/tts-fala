@echo off
chcp 65001 >nul
title TTS Fala
cd /d "%~dp0"

echo ============================================
echo             TTS Fala - iniciando
echo ============================================
echo.

REM Abre o navegador na pagina do app apos alguns segundos
start "" /b cmd /c "timeout /t 3 >nul & start "" http://127.0.0.1:5000"

echo Abrindo http://127.0.0.1:5000 no navegador...
echo Para PARAR o app, feche esta janela ou pressione Ctrl+C.
echo.

python app.py

echo.
echo App encerrado.
pause
