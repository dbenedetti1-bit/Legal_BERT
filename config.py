# ============================================================
#  Studio Legale AI — Configurazione centrale
#  Modifica qui per cambiare modelli o percorsi
# ============================================================

# Modello di embedding (LSG = gestisce documenti lunghi fino a 16k token)
EMBEDDING_MODEL = "dlicari/lsg16k-Italian-Legal-BERT"

# Modello LLM locale via Ollama
LLM_MODEL = "mistral"
OLLAMA_URL = "http://localhost:11434"

# Percorsi
DB_PATH = "data/chromadb"
CORPUS_PUBBLICO = "corpus/pubblico"
CORPUS_STUDIO   = "corpus/studio"

# Chunking dei documenti
CHUNK_SIZE    = 600   # parole per chunk
CHUNK_OVERLAP = 80    # parole di sovrapposizione tra chunk adiacenti

# Ricerca
DEFAULT_N_RESULTS = 5
