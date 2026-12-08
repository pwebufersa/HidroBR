@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
    python gerar_conceitos.py
) else (
    py -3 gerar_conceitos.py
)
if errorlevel 1 (
    echo.
    echo Falha ao gerar o PDF. O Python 3 precisa estar instalado.
    exit /b 1
)
echo.
echo Arquivo: %~dp0..\conceitos.pdf
