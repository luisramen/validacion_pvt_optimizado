@echo off
echo ========================================
echo Sistema de Validacion PVT - GUI
echo ========================================
echo.
echo Iniciando aplicacion Streamlit...
echo.

cd /d "%~dp0"
python -m streamlit run src/gui/app.py

pause
