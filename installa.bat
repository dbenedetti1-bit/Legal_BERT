@echo off
chcp 65001 >nul
echo.
echo  ╔══════════════════════════════════════════╗
echo  ║       Studio Legale AI — Installazione   ║
echo  ╚══════════════════════════════════════════╝
echo.

:: Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato.
    echo Scaricalo da https://www.python.org  ^(versione 3.10 o superiore^)
    echo Durante l'installazione spunta "Add Python to PATH"
    pause
    exit /b 1
)

echo [1/4] Creazione ambiente virtuale...
python -m venv venv
if errorlevel 1 ( echo ERRORE nella creazione venv & pause & exit /b 1 )
call venv\Scripts\activate.bat

echo [2/4] Installazione dipendenze Python...
pip install --upgrade pip -q
pip install -r requirements.txt -q
if errorlevel 1 ( echo ERRORE nell'installazione dipendenze & pause & exit /b 1 )

echo [3/4] Verifica Ollama...
where ollama >nul 2>&1
if errorlevel 1 (
    echo.
    echo Ollama non e' installato.
    echo Scaricalo da https://ollama.com/download e installalo.
    echo Poi premi un tasto per continuare...
    pause >nul
) else (
    echo Ollama trovato.
)

echo [4/4] Download modello Mistral ^(~4GB — attendere^)...
ollama pull mistral
if errorlevel 1 ( echo ATTENZIONE: errore nel download di Mistral. Riprova con: ollama pull mistral )

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║   Installazione completata!              ║
echo  ║   Esegui "avvia.bat" per avviare l'app.  ║
echo  ╚══════════════════════════════════════════╝
pause
