@echo off
chcp 65001 >nul
title Simulacion platea 10 pilotes excavados - Grupo 2 UPC
cd /d "%~dp0"
echo.
echo ============================================
echo  SIMULACION DE PLATEA CON GRUPO DE PILOTES
 echo ============================================
echo Ruta actual: %CD%
echo.
if not exist "requirements.txt" (
  echo [ERROR] requirements.txt no existe en la carpeta.
  echo Extrae TODOS los archivos del ZIP antes de ejecutar.
  pause
  exit /b 1
)
where py >nul 2>&1
if %ERRORLEVEL%==0 (
  set "PYCMD=py -3"
) else (
  set "PYCMD=python"
)
%PYCMD% --version
if errorlevel 1 (
  echo [ERROR] Python 3 no se encuentra. Instala Python 3.11+ y activa PATH.
  pause
  exit /b 1
)
echo [1/2] Instalando librerias necesarias (requiere Internet la primera vez)...
%PYCMD% -m pip install -r requirements.txt
if errorlevel 1 (
  echo [ERROR] No se pudieron instalar librerias. Copia el mensaje y compartelo.
  pause
  exit /b 1
)
echo [2/2] Abriendo navegador en http://localhost:8501
echo NO CIERRES ESTA VENTANA mientras uses la aplicacion.
%PYCMD% -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501 --browser.gatherUsageStats=false
if errorlevel 1 echo [ERROR] No pudo arrancar la aplicacion, revisa el mensaje anterior.
pause
