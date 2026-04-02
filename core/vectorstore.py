"""
Wrapper ChromaDB — archivio vettoriale locale persistente.
Nessun server necessario: tutto salvato su file.
"""

import chromadb
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import DB_PATH

logger = logging.getLogger(__name__)


class LegalVectorStore:
    def __init__(self, db_path: str = DB_PATH):
        Path(db_path).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection(
            name="sentenze",
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(f"VectorStore pronto. Chunks indicizzati: {self.collection.count()}")

    # ------------------------------------------------------------------
    def _make_id(self, doc: Dict) -> str:
        m = doc["metadata"]
        return f"{m['source']}__p{m['page']}__c{m['chunk_index']}"

    # ------------------------------------------------------------------
    def add_documents(
        self,
        documents: List[Dict],
        embeddings: List[List[float]],
    ) -> int:
        """
        Aggiunge documenti con embedding pre-calcolati.
        Salta i duplicati in base al loro ID.
        Ritorna il numero di nuovi chunks aggiunti.
        """
        existing_ids: set = set()
        if self.collection.count() > 0:
            existing_ids = set(self.collection.get(include=[])["ids"])

        new_docs, new_embs, new_ids = [], [], []
        for doc, emb in zip(documents, embeddings):
            doc_id = self._make_id(doc)
            if doc_id not in existing_ids:
                new_ids.append(doc_id)
                new_docs.append(doc)
                new_embs.append(emb)

        if not new_ids:
            logger.info("Nessun chunk nuovo da aggiungere (già indicizzati).")
            return 0

        batch = 100
        for i in range(0, len(new_ids), batch):
            self.collection.add(
                ids=new_ids[i : i + batch],
                embeddings=new_embs[i : i + batch],
                documents=[d["text"] for d in new_docs[i : i + batch]],
                metadatas=[d["metadata"] for d in new_docs[i : i + batch]],
            )

        logger.info(f"Aggiunti {len(new_ids)} nuovi chunks.")
        return len(new_ids)

    # ------------------------------------------------------------------
    def query(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        source_type: Optional[str] = None,   # "pubblico" | "studio" | None
    ) -> List[Dict[str, Any]]:
        """Cerca i chunks più simili semanticamente."""
        if self.collection.count() == 0:
            return []

        where = {"source_type": source_type} if source_type else None

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count()),
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        output = []
        for i in range(len(results["ids"][0])):
            output.append({
                "id":       results["ids"][0][i],
                "text":     results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "score":    round(1 - results["distances"][0][i], 3),
            })

        return output

    # ------------------------------------------------------------------
    def count(self) -> int:
        return self.collection.count()

    def get_sources(self) -> List[Dict[str, str]]:
        """Ritorna lista univoca di {source, source_type}."""
        if self.collection.count() == 0:
            return []
        all_meta = self.collection.get(include=["metadatas"])["metadatas"]
        seen, sources = set(), []
        for m in all_meta:
            key = m["source"]
            if key not in seen:
                seen.add(key)
                sources.append({"source": key, "source_type": m["source_type"]})
        return sorted(sources, key=lambda x: x["source"])

    def delete_source(self, source_name: str):
        """Rimuove tutti i chunks di un documento dall'indice."""
        self.collection.delete(where={"source": source_name})
        logger.info(f"Rimosso dall'indice: {source_name}")
