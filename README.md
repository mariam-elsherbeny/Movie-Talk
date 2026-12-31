# Movie Talk

A movie conversation assistant for discussing films, exploring story details, and finding something new to watch. It combines a Gemini-powered chat experience with retrieval-augmented generation (RAG): when a question is about a movie in the local script collection, relevant script passages are retrieved and added as context.

<img width="743" height="503" alt="Movie Talk interface" src="https://github.com/user-attachments/assets/81554476-4bb1-4367-9632-978be7120408" />

## Features

- Natural conversations about movies and TV shows.
- Movie recommendations based on genre, mood, or franchise.
- Script-grounded answers for movies available in the local collection.
- Movie and story-section detection (beginning, middle, or ending).
- Two-stage retrieval using sentence embeddings and cross-encoder reranking.
- Streaming responses through a FastAPI endpoint.
- Optional display of retrieved script passages in the chat interface.

## How it works

```mermaid
flowchart TD
    U[User message + chat history] --> S[Movie and section detection]
    S -->|Indexed movie question| E[Sentence Transformer embeddings]
    E --> R[Top 20 candidate chunks]
    R --> X[Cross-encoder reranking]
    X --> K[Top 5 relevant chunks]
    K --> W[Expand with neighboring chunks]
    W --> G[Gemini]
    S -->|General discussion or recommendation| G
    G --> A[Streamed response]
    A --> UI[FastAPI + chat interface]
```

1. **Script collection** — `scrape.py` collects available movie scripts from IMSDb, checks `robots.txt`, and saves the results to `scripts.json`.
2. **Chunking and indexing** — `build_index.py` splits each script into 100-word chunks with a 20-word overlap. It stores chunk metadata in `chunks.parquet` and normalized embeddings in `embeddings.npy`.
3. **Retrieval** — `retriever.py` uses `all-MiniLM-L6-v2` to retrieve up to 20 candidate chunks, then reranks them with `cross-encoder/ms-marco-MiniLM-L-6-v2`.
4. **Context expansion** — `server.py` adds neighboring chunks to the selected passages to provide more surrounding story context.
5. **Response generation** — `generator.py` sends the conversation and, when relevant, retrieved script notes to Google's Gemini API. Recommendations and general movie chat can be answered without retrieved passages.
6. **Interface** — `server.py` exposes a FastAPI endpoint, while `static/index.html` provides a lightweight browser chat UI with streamed responses.

## Tech stack

- **Backend:** Python, FastAPI, Uvicorn
- **LLM:** Google Gemini API (OpenAI-compatible chat completions endpoint)
- **Retrieval:** Sentence Transformers, MiniLM embeddings, cross-encoder reranking
- **Data processing:** NumPy, pandas, PyArrow
- **Frontend:** HTML, CSS, vanilla JavaScript

## Setup

### Requirements

- Python 3.10+
- A Google Gemini API key
- Internet access for the Gemini API and initial model downloads
- Optional GPU acceleration for embedding and reranking; CPU execution is also supported

### 1. Clone the repository

```bash
git clone https://github.com/mariam-elsherbeny/Movie-Talk.git
cd Movie-Talk
```

### 2. Create an environment and install dependencies

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install the packages:

```bash
python -m pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Set the key as an environment variable. Do not commit your API key to the repository.

**Windows PowerShell**
```powershell
$env:GEMINI_API_KEY="your_api_key"
```

**macOS / Linux**
```bash
export GEMINI_API_KEY="your_api_key"
```

The model can be changed with the optional `GEMINI_MODEL` environment variable. The default is `gemini-3.1-flash-lite`.

### 4. Collect scripts and build the search index

The script data and generated index files are not tracked in Git. Create them locally:

```bash
python scrape.py --limit 200
python build_index.py --input scripts.json
```

The scraper checks the site's `robots.txt` and waits between requests. Review IMSDb's terms and applicable content restrictions before collecting or using scripts. You can use an existing `scripts.json` file instead of scraping again.

### 5. Start the application

```bash
uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 in your browser.

For access from another device on the same network or from a container, use `--host 0.0.0.0` and configure the appropriate network access controls.

## Evaluation

A small retrieval benchmark is provided in `questions.json`. Each case contains a question, its movie, and a phrase expected to appear in a relevant passage.

Run:

```bash
python evaluate.py questions.json
```

The script compares embedding-only retrieval with retrieval plus reranking, reporting Hit@4 and mean reciprocal rank (MRR). These metrics evaluate passage retrieval, not the factual correctness or faithfulness of the generated response.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | Required | API key used for response generation |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Gemini model name |
| `SHOW_SOURCES` | `1` | Set to `0` to hide retrieved passages in the UI |
| `SCRIPTS_PATH` | `scripts.json` | Input script collection path used by the index builder |

## Project structure

```text
Movie-Talk/
├── static/
│   └── index.html       # Browser chat interface
├── chat_logic.py        # Movie and story-section detection
├── config.py            # Shared model and retrieval settings
├── scrape.py            # Script collection
├── build_index.py       # Chunking and embedding generation
├── retriever.py         # Vector retrieval and reranking
├── generator.py         # Gemini response generation
├── server.py            # FastAPI application and chat flow
├── evaluate.py          # Retrieval evaluation
├── questions.json       # Evaluation questions
└── requirements.txt
```

## Data and limitations

- Movie scripts and generated index files (`scripts.json`, `chunks.parquet`, and `embeddings.npy`) are excluded from the repository. The index must be built locally before the server starts.
- Script availability and quality depend on the collected source material. Retrieved scripts may be incomplete or differ from the final released film.
- General movie discussion and recommendations rely on the language model's knowledge, which may be incomplete or out of date.
- The current evaluation measures retrieval performance only; it does not establish end-to-end answer quality.
- Script content belongs to its respective rights holders. This project does not claim ownership of the collected material.
