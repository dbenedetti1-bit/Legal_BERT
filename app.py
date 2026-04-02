"""
Studio Legale AI — Interfaccia Streamlit
Motore di ricerca semantica su giurisprudenza penale italiana.
"""

import streamlit as st
import os
import logging
from pathlib import Path

from config import (
    CORPUS_PUBBLICO, CORPUS_STUDIO, DEFAULT_N_RESULTS,
)
from core.embedder import LegalEmbedder
from core.ingestion import process_pdf
from core.llm import LegalLLM
from core.vectorstore import LegalVectorStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Studio Legale AI",
    page_icon="\u2696\ufe0f",
    layout="wide",
)


# ── Singleton: carica modelli una volta sola ──────────────────────────
@st.cache_resource
def load_embedder():
    return LegalEmbedder()

@st.cache_resource
def load_vectorstore():
    return LegalVectorStore()

@st.cache_resource
def load_llm():
    return LegalLLM()


embedder = load_embedder()
store    = load_vectorstore()
llm      = load_llm()


# ── Sidebar ───────────────────────────────────────────────────────────
st.sidebar.title("\u2696\ufe0f Studio Legale AI")
page = st.sidebar.radio("Navigazione", ["Ricerca", "Gestione Archivio"])

st.sidebar.markdown("---")
st.sidebar.metric("Chunks indicizzati", store.count())
ollama_ok = llm.is_available()
st.sidebar.markdown(
    f"Ollama: {'✅ Online' if ollama_ok else '❌ Offline — avvia `ollama serve`'}"
)


# ══════════════════════════════════════════════════════════════════════
#  PAGINA: RICERCA
# ══════════════════════════════════════════════════════════════════════
if page == "Ricerca":
    st.header("Ricerca semantica")

    query = st.text_area(
        "Descrivi la questione giuridica",
        placeholder="Es. legittima difesa in caso di intrusione notturna in abitazione",
    )

    col1, col2 = st.columns(2)
    with col1:
        source_filter = st.selectbox(
            "Fonte", ["Tutte", "Pubblica (giurisprudenza)", "Studio (archivio privato)"]
        )
    with col2:
        n_results = st.slider("Risultati", 1, 20, DEFAULT_N_RESULTS)

    source_map = {
        "Tutte": None,
        "Pubblica (giurisprudenza)": "pubblico",
        "Studio (archivio privato)": "studio",
    }

    if st.button("Cerca", type="primary") and query.strip():
        with st.spinner("Ricerca in corso..."):
            q_emb   = embedder.embed_query(query)
            results = store.query(q_emb, n_results=n_results, source_type=source_map[source_filter])

        if not results:
            st.warning("Nessun risultato. Prova a indicizzare dei documenti prima.")
        else:
            for i, r in enumerate(results):
                meta = r["metadata"]
                score_pct = f"{r['score'] * 100:.0f}%"
                with st.expander(
                    f"**{meta['source']}** — pag. {meta['page']} "
                    f"(rilevanza {score_pct})",
                    expanded=(i == 0),
                ):
                    st.markdown(r["text"])
                    st.caption(f"Tipo: {meta['source_type']} | Chunk #{meta['chunk_index']}")

                    # ── Domanda sul risultato ──
                    q_key = f"q_{i}"
                    follow_up = st.text_input("Fai una domanda su questo estratto", key=q_key)
                    if follow_up:
                        with st.spinner("Elaborazione..."):
                            response = st.write_stream(llm.ask(follow_up, [r["text"]]))

                    # ── Riassunto ──
                    if st.button("Riassumi", key=f"sum_{i}"):
                        with st.spinner("Generazione riassunto..."):
                            st.write_stream(llm.summarize(r["text"]))


# ══════════════════════════════════════════════════════════════════════
#  PAGINA: GESTIONE ARCHIVIO
# ══════════════════════════════════════════════════════════════════════
elif page == "Gestione Archivio":
    st.header("Gestione Archivio")

    tab_add, tab_list = st.tabs(["Aggiungi documenti", "Documenti indicizzati"])

    # ── Tab: Aggiungi ─────────────────────────────────────────────────
    with tab_add:
        source_type = st.radio(
            "Destinazione",
            ["pubblico", "studio"],
            format_func=lambda x: "Giurisprudenza pubblica" if x == "pubblico" else "Archivio studio",
        )

        uploaded = st.file_uploader(
            "Carica PDF", type=["pdf"], accept_multiple_files=True
        )

        if uploaded and st.button("Indicizza documenti", type="primary"):
            dest_dir = CORPUS_PUBBLICO if source_type == "pubblico" else CORPUS_STUDIO
            Path(dest_dir).mkdir(parents=True, exist_ok=True)

            progress = st.progress(0)
            total_chunks = 0

            for idx, pdf_file in enumerate(uploaded):
                st.text(f"Elaborazione: {pdf_file.name}")

                # Salva il file nella cartella corpus
                save_path = os.path.join(dest_dir, pdf_file.name)
                with open(save_path, "wb") as f:
                    f.write(pdf_file.getbuffer())

                # Estrai chunks
                docs = process_pdf(save_path, source_type=source_type)
                if docs:
                    texts = [d["text"] for d in docs]
                    embs  = embedder.embed(texts)
                    added = store.add_documents(docs, embs.tolist())
                    total_chunks += added

                progress.progress((idx + 1) / len(uploaded))

            st.success(f"Indicizzazione completata: {total_chunks} nuovi chunks aggiunti.")

    # ── Tab: Lista documenti ──────────────────────────────────────────
    with tab_list:
        sources = store.get_sources()
        if not sources:
            st.info("Nessun documento indicizzato.")
        else:
            for s in sources:
                col_name, col_type, col_del = st.columns([4, 2, 1])
                col_name.write(s["source"])
                col_type.write(s["source_type"])
                if col_del.button("\U0001f5d1", key=f"del_{s['source']}"):
                    store.delete_source(s["source"])
                    st.rerun()
