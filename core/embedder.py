"""
Wrapper per dlicari/lsg16k-Italian-Legal-BERT
Gira su CPU per lasciare la GPU al modello LLM.
"""

import torch
import numpy as np
import logging
from typing import List
from transformers import AutoTokenizer, AutoModel

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import EMBEDDING_MODEL

logger = logging.getLogger(__name__)


class LegalEmbedder:
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        logger.info(f"Caricamento modello embedding: {model_name}")
        logger.info("(Al primo avvio scarica ~400MB — attendere)")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name, trust_remote_code=True)
        self.model.eval()

        # Sempre su CPU — la GPU resta libera per Ollama/Mistral
        self.device = torch.device("cpu")
        self.model.to(self.device)

        logger.info("Modello embedding pronto.")

    def _mean_pool(self, model_output, attention_mask) -> torch.Tensor:
        token_emb = model_output.last_hidden_state
        mask_exp  = attention_mask.unsqueeze(-1).expand(token_emb.size()).float()
        summed    = torch.sum(token_emb * mask_exp, dim=1)
        counts    = torch.clamp(mask_exp.sum(dim=1), min=1e-9)
        return summed / counts

    def embed(self, texts: List[str], batch_size: int = 4) -> np.ndarray:
        """Genera embedding per una lista di testi. Ritorna array (N, hidden_size)."""
        if isinstance(texts, str):
            texts = [texts]

        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            encoded = self.tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=2048,
                return_tensors="pt",
            ).to(self.device)

            with torch.no_grad():
                output = self.model(**encoded)

            emb = self._mean_pool(output, encoded["attention_mask"])
            all_embeddings.append(emb.numpy())

        return np.vstack(all_embeddings)

    def embed_query(self, query: str) -> List[float]:
        """Embedding per una singola query di ricerca."""
        return self.embed([query])[0].tolist()
