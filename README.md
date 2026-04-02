# ⚖️ Studio Legale AI

Motore di ricerca semantica su giurisprudenza penale italiana.  
Gira interamente **in locale** — nessun dato esce dal tuo computer.

---

## Installazione (una volta sola)

### Windows
1. Assicurati di avere **Python 3.10+** installato ([python.org](https://www.python.org))
2. Doppio click su **`installa.bat`**
3. Segui le istruzioni a schermo (~10 min, scarica i modelli)

### Mac / Linux
```bash
chmod +x installa.sh avvia.sh
./installa.sh
```

---

## Avvio

### Windows
Doppio click su **`avvia.bat`**

### Mac / Linux
```bash
./avvia.sh
```

Il browser si apre automaticamente su `http://localhost:8501`

---

## Come si usa

### Aggiungere documenti
1. Vai su **Gestione Archivio → Aggiungi documenti**
2. Trascina i PDF (sentenze, atti, memorie)
3. Clicca **Indicizza documenti** — operazione da fare solo la prima volta per ogni file

### Cercare
1. Vai su **Ricerca**
2. Descrivi la questione giuridica con parole tue
3. Filtra per fonte se vuoi (archivio studio / pubblica)
4. Clicca **Cerca**
5. Sui risultati puoi: espandere l'estratto, fare domande in linguaggio naturale, richiedere un riassunto

---

## Struttura cartelle

```
corpus/
  pubblico/   ← sentenze pubbliche (Cassazione, Corti d'Appello…)
  studio/     ← archivio privato dello studio
data/
  chromadb/   ← indice vettoriale (non toccare)
```

---

## Requisiti hardware minimi

| Componente | Minimo |
|---|---|
| RAM | 8 GB |
| GPU VRAM | 6 GB (per Mistral 7B Q4) |
| Disco | 10 GB liberi |

> Senza GPU il sistema funziona ugualmente ma le risposte LLM saranno più lente.

---

## Modelli utilizzati

- **Embedding**: `dlicari/lsg16k-Italian-Legal-BERT` — specializzato su testi giuridici italiani
- **LLM**: `Mistral 7B Instruct` via Ollama — per sintesi e domande in linguaggio naturale
