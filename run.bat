@echo off
REM Lanzador para Windows: crea el entorno la primera vez y abre PrecioVigia
cd /d "%~dp0"
if not exist .venv (
    echo Preparando PrecioVigia por primera vez...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    python -m pip install --upgrade pip
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)
streamlit run src\preciovigia\app.py
pause
