@echo off
chcp 65001 >nul
call venv\Scripts\activate.bat

:: Avvia Ollama in background se non è già in esecuzione
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I /N "ollama.exe" >nul
if errorlevel 1 (
    echo Avvio Ollama in background...
    start /B ollama serve
    timeout /t 3 >nul
)

echo Apertura Studio Legale AI nel browser...
streamlit run app.py
