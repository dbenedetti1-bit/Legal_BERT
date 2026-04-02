"""
Client per Ollama (LLM locale).
Usa streaming per rispondere in tempo reale nella UI.
"""

import requests
import json
import logging
from typing import Iterator, List

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import LLM_MODEL, OLLAMA_URL

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Sei un assistente specializzato in diritto penale italiano.
Rispondi sempre in italiano, in modo preciso, conciso e professionale.
Basa le risposte esclusivamente sul contesto fornito.
Se l'informazione richiesta non è nel contesto, dillo esplicitamente senza inventare.
Non inventare riferimenti normativi, numeri di sentenza o massime giurisprudenziali."""


class LegalLLM:
    def __init__(self, model: str = LLM_MODEL, base_url: str = OLLAMA_URL):
        self.model    = model
        self.base_url = base_url

    def is_available(self) -> bool:
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=3)
            return r.status_code == 200
        except Exception:
            return False

    # ------------------------------------------------------------------
    def _stream(self, messages: List[dict]) -> Iterator[str]:
        """Invia messaggi a Ollama e restituisce il testo a stream."""
        payload = {
            "model":    self.model,
            "messages": messages,
            "stream":   True,
        }
        try:
            resp = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                stream=True,
                timeout=180,
            )
            for line in resp.iter_lines():
                if line:
                    chunk = json.loads(line)
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        yield content
        except Exception as e:
            yield f"\n\n⚠️ Errore LLM: {e}"

    # ------------------------------------------------------------------
    def ask(self, question: str, context_chunks: List[str]) -> Iterator[str]:
        """
        Risponde a una domanda basandosi sui chunks di contesto forniti.
        Uso: risposte su una sentenza specifica.
        """
        context = "\n\n---\n\n".join(context_chunks)
        prompt  = (
            f"Contesto estratto dalla giurisprudenza:\n\n{context}\n\n"
            f"---\n\nDomanda: {question}\n\nRisposta:"
        )
        messages = [
            {"role": "system",  "content": SYSTEM_PROMPT},
            {"role": "user",    "content": prompt},
        ]
        yield from self._stream(messages)

    # ------------------------------------------------------------------
    def summarize(self, text: str) -> Iterator[str]:
        """
        Riassume un documento giuridico in forma strutturata.
        Uso: pulsante 'Riassumi' su una sentenza.
        """
        prompt = (
            "Riassumi il seguente testo giuridico in modo strutturato con queste sezioni:\n"
            "• **Fatto**\n"
            "• **Questione giuridica**\n"
            "• **Decisione**\n"
            "• **Principio di diritto** (se presente)\n\n"
            f"Testo:\n{text[:4000]}"
        )
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": prompt},
        ]
        yield from self._stream(messages)
