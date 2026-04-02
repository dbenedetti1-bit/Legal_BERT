"""
Estrazione testo da PDF e chunking per l'indicizzazione.
Usa PyMuPDF (fitz), robusto su PDF giudiziari anche scansionati.
"""

import fitz  # PyMuPDF
import re
from pathlib import Path
from typing import List, Dict, Any
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import CHUNK_SIZE, CHUNK_OVERLAP

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str) -> List[Dict[str, Any]]:
    """Estrae testo pagina per pagina. Ritorna lista di {text, page}."""
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append({"text": text, "page": i + 1})
    doc.close()
    return pages


def clean_text(text: str) -> str:
    """Normalizza il testo estratto da PDF giudiziari."""
    text = re.sub(r'\n{3,}', '\n\n', text)   # collassa righe vuote eccessive
    text = re.sub(r' {2,}', ' ', text)        # spazi multipli
    text = re.sub(r'-\n', '', text)            # spezza parole a capo
    return text.strip()


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Divide il testo in chunk sovrapposti per parole."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunk = " ".join(words[start : start + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def process_pdf(pdf_path: str, source_type: str = "pubblico") -> List[Dict[str, Any]]:
    """
    Pipeline completa: PDF → testo pulito → chunks con metadati.

    Args:
        pdf_path:    percorso al file PDF
        source_type: "pubblico" (giurisprudenza) o "studio" (archivio privato)

    Returns:
        Lista di dizionari {text, metadata}
    """
    path = Path(pdf_path)
    pages = extract_text_from_pdf(pdf_path)

    documents = []
    for page_info in pages:
        clean = clean_text(page_info["text"])
        chunks = chunk_text(clean)

        for chunk_idx, chunk in enumerate(chunks):
            documents.append({
                "text": chunk,
                "metadata": {
                    "source":      path.name,
                    "source_path": str(path.resolve()),
                    "page":        page_info["page"],
                    "chunk_index": chunk_idx,
                    "source_type": source_type,
                }
            })

    logger.info(f"Processato '{path.name}': {len(documents)} chunks da {len(pages)} pagine")
    return documents
