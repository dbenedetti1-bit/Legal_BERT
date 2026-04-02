#!/bin/bash
set -e

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║       Studio Legale AI — Installazione   ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# Verifica Python 3
if ! command -v python3 &>/dev/null; then
    echo "[ERRORE] Python3 non trovato. Installalo con il tuo package manager."
    exit 1
fi

echo "[1/4] Creazione ambiente virtuale..."
python3 -m venv venv
source venv/bin/activate

echo "[2/4] Installazione dipendenze Python..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo "[3/4] Installazione Ollama..."
if ! command -v ollama &>/dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh
else
    echo "Ollama già installato."
fi

echo "[4/4] Download modello Mistral (~4GB)..."
ollama pull mistral

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║   Installazione completata!              ║"
echo "║   Esegui ./avvia.sh per avviare l'app.   ║"
echo "╚══════════════════════════════════════════╝"
