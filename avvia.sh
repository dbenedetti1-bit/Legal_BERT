#!/bin/bash
source venv/bin/activate

# Avvia Ollama in background se non è già attivo
if ! pgrep -x "ollama" > /dev/null; then
    echo "Avvio Ollama in background..."
    ollama serve &
    sleep 3
fi

echo "Apertura Studio Legale AI..."
streamlit run app.py
