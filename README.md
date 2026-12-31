<!-- HERO -->
<div align="center">

# 🎬 Movie Talk

### Your movie-loving conversation partner.

Talk films, explore story details, and discover what to watch next — powered by Gemini and retrieval-augmented generation.

<br />

<a href="https://movie-talk-production.up.railway.app/">
  <img src="https://img.shields.io/badge/▶%20LIVE%20DEMO-Open%20Movie%20Talk-9B6BCB?style=for-the-badge" alt="Live demo" />
</a>

<br /><br />

<img src="https://github.com/user-attachments/assets/81554476-4bb1-4367-9632-978be7120408" alt="Movie Talk interface" width="85%" />

<br />

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=flat-square&logo=google&logoColor=white)
![Sentence Transformers](https://img.shields.io/badge/Sentence%20Transformers-5A4FCF?style=flat-square)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Railway](https://img.shields.io/badge/Deployed%20on-Railway-8B5CF6?style=flat-square&logo=railway&logoColor=white)

</div>

---

## ✨ What is Movie Talk?

Movie Talk is an AI-powered assistant for people who love talking about films. Ask questions about a story, discuss characters, get recommendations based on your mood or favorite genres, or explore specific moments in movies.

For titles available in its script collection, Movie Talk uses **RAG** to retrieve relevant script passages and ground story-related answers in source material. For general conversation and recommendations, it can respond without script retrieval.

## 💬 What it can do

- **Talk movies naturally** — discuss films and TV shows in a conversational chat.
- **Explore story details** — ask about plot points, characters, and specific parts of a movie.
- **Find your next watch** — get suggestions based on genre, mood, or franchise.
- **Retrieve relevant scenes** — search script chunks and rerank them for more relevant context.
- **See the context** — optionally inspect the retrieved passages behind a response.

## 🧠 Under the hood

<div align="center">

`Question` → `Movie & section detection` → `Embedding retrieval` → `Cross-encoder reranking` → `Context expansion` → `Gemini response`

</div>

1. **Script collection** — `scrape.py` collects available movie scripts from IMSDb, checks `robots.txt`, and saves them to `scripts.json`.
2. **Chunking and indexing** — `build_index.py` splits scripts into 100-word chunks with a 20-word overlap. It stores metadata in `chunks.parquet` and normalized embeddings in `embeddings.npy`.
3. **Retrieval** — `retriever.py` uses `all-MiniLM-L6-v2` to retrieve up to 20 candidate chunks, then reranks them with `cross-encoder/ms-marco-MiniLM-L-6-v2`.
4. **Context expansion** — neighboring chunks are added to provide more surrounding story context.
5. **Generation** — `generator.py` sends the conversation and relevant retrieved notes to the Gemini API.
6. **Chat experience** — FastAPI streams the response to a lightweight HTML, CSS, and JavaScript interface.

<details>
<summary><strong>View the architecture</strong></summary>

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

</details>

## 🧪 Retrieval evaluation

A small benchmark is provided in `questions.json`. Each case contains a question, its movie, and a phrase expected to appear in a relevant passage.

Run the evaluation with:

```bash
python evaluate.py questions.json
```

The benchmark compares embedding-only retrieval with retrieval plus reranking using **Hit@4** and **Mean Reciprocal Rank (MRR)**. These metrics evaluate passage retrieval; they do not measure the factual correctness or faithfulness of generated answers.

## 🛠️ Run locally

### Requirements

- Python 3.10+
- A Google Gemini API key
- Internet access for the Gemini API and initial model downloads
- Optional GPU acceleration; CPU execution is also supported

### Setup

```bash
git clone https://github.com/mariam-elsherbeny/Movie-Talk.git
cd Movie-Talk
python -m venv .venv
python -m pip install -r requirements.txt
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Set your Gemini API key (never commit it):

**Windows PowerShell**
```powershell
$env:GEMINI_API_KEY="your_api_key"
```

**macOS / Linux**
```bash
export GEMINI_API_KEY="your_api_key"
```

The model can be changed with `GEMINI_MODEL`. The default is `gemini-3.1-flash-lite`.

### Build the script index

The script data and generated index files are not tracked in Git. Create them locally:

```bash
python scrape.py --limit 200   # plus the titles in popular.txt
python build_index.py --input scripts.json
```

The scraper checks the site's `robots.txt` and waits between requests. Review IMSDb's terms and applicable content restrictions before collecting or using scripts. An existing `scripts.json` can be used instead of scraping again.

### Start the server

```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

Then open [http://localhost:8000](http://localhost:8000).

## ⚙️ Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | Required | API key for response generation |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Gemini model name |
| `SHOW_SOURCES` | `1` | Set to `0` to hide retrieved passages |
| `SCRIPTS_PATH` | `scripts.json` | Script collection path used by the index builder |

## 📁 Project structure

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

## ⚠️ Data & limitations

- Movie scripts and generated index files (`scripts.json`, `chunks.parquet`, and `embeddings.npy`) are excluded from the repository. The index must be available before the server starts.
- Script availability and quality depend on the collected source material. Retrieved scripts may be incomplete or differ from the final released film.
- General movie discussion and recommendations rely on the language model's knowledge, which may be incomplete or out of date.
- The current evaluation measures retrieval performance only; it does not establish end-to-end answer quality.
- Script content belongs to its respective rights holders. This project does not claim ownership of the collected material.

---

<div align="center">

Made with ☕ and a love for movies.

**[Try Movie Talk](https://movie-talk-production.up.railway.app/) · [View the source code](https://github.com/mariam-elsherbeny/Movie-Talk)**

</div>
