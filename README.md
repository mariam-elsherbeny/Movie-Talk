# Movie Talk

### An AI-powered movie conversation assistant

Discuss films, explore story details, and discover what to watch next using Gemini and retrieval-augmented generation (RAG).

[![Live Demo](https://img.shields.io/badge/LIVE_DEMO-Open_Movie_Talk-9B6BCB?style=for-the-badge)](https://movie-talk-production.up.railway.app/)

![Movie Talk Interface](https://github.com/user-attachments/assets/81554476-4bb1-4367-9632-978be7120408)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=flat-square&logo=google&logoColor=white)
![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-5A4FCF?style=flat-square)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Railway](https://img.shields.io/badge/Deployed_on-Railway-8B5CF6?style=flat-square&logo=railway&logoColor=white)

---

## Overview

Movie Talk is an AI-powered assistant for discussing movies and TV shows. It supports natural-language conversations, questions about plot details and characters, and recommendations based on genres, mood, and franchises.

For indexed titles, the system uses retrieval-augmented generation to ground story-related responses in relevant script passages. General discussions and recommendations can be handled without script retrieval.

## Features

- **Movie conversations:** Discuss films and TV shows through a conversational interface.
- **Story exploration:** Ask about plot points, characters, and specific scenes.
- **Recommendations:** Discover movies based on genre, mood, or franchise.
- **Semantic retrieval:** Retrieve relevant script passages using embedding similarity.
- **Cross-encoder reranking:** Improve retrieval relevance by reranking candidate passages.
- **Source transparency:** Inspect retrieved context behind responses.

## Architecture

The system follows a retrieval-augmented generation pipeline:

`User query → Movie detection → Embedding retrieval → Cross-encoder reranking → Context expansion → Gemini response`

1. **Script collection:** `scrape.py` collects available movie scripts from IMSDb, checks `robots.txt`, and saves the collected data to `scripts.json`. It also collects the titles listed in `popular.txt`, on top of the `--limit` count.
2. **Chunking and indexing:** `build_index.py` divides scripts into 100-word chunks with a 20-word overlap. Metadata is stored in `chunks.parquet`, while normalized embeddings are saved in `embeddings.npy`.
3. **Embedding retrieval:** `retriever.py` uses `all-MiniLM-L6-v2` to retrieve up to 20 candidate chunks.
4. **Reranking:** `cross-encoder/ms-marco-MiniLM-L-6-v2` reranks candidates to select the most relevant passages.
5. **Context expansion:** Neighboring chunks are included to preserve surrounding story context.
6. **Response generation:** `generator.py` sends the conversation and retrieved context to the Gemini API.
7. **Streaming interface:** FastAPI streams generated responses to the HTML, CSS, and JavaScript frontend.

<details>
<summary><strong>View system architecture</strong></summary>

```mermaid
flowchart TD
    U[User message and chat history] --> S[Movie and section detection]
    S -->|Indexed movie question| E[Sentence Transformer embeddings]
    E --> R[Top 20 candidate chunks]
    R --> X[Cross-encoder reranking]
    X --> K[Top 5 relevant chunks]
    K --> W[Neighboring context expansion]
    W --> G[Gemini]
    S -->|General discussion or recommendation| G
    G --> A[Streamed response]
    A --> UI[FastAPI chat interface]
```

</details>

## Retrieval Evaluation

A benchmark is provided in `questions.json`. Each test case includes a question, its associated movie, and an expected phrase to identify relevant retrieved passages.

The evaluation compares:

- Embedding-only retrieval.
- Embedding retrieval followed by cross-encoder reranking.

Performance is measured using:

- **Hit@4:** Whether a relevant passage appears within the top four results.
- **Mean Reciprocal Rank (MRR):** How highly the first relevant passage is ranked.

These metrics assess retrieval quality, not the factual accuracy or faithfulness of generated responses.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | Required | API key for response generation |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Gemini model identifier |
| `SHOW_SOURCES` | `1` | Set to `0` to hide retrieved passages |
| `SCRIPTS_PATH` | `scripts.json` | Script collection path used by the index builder |

## Project Structure

```text
Movie-Talk/
├── static/
│   └── index.html
├── chat_logic.py
├── config.py
├── scrape.py
├── build_index.py
├── retriever.py
├── generator.py
├── server.py
├── evaluate.py
├── questions.json
└── requirements.txt
```

## Data and Limitations

- Script data and generated index files (`scripts.json`, `chunks.parquet`, and `embeddings.npy`) are not tracked in the repository.
- The index files must be available for the application to start.
- Script availability and quality depend on the source material. Collected scripts may be incomplete or differ from the final released film.
- General movie discussions and recommendations rely on the language model's knowledge, which may be incomplete or outdated.
- The current benchmark evaluates retrieval performance only; it does not establish end-to-end answer quality.
- Script content remains the property of its respective rights holders. The project does not claim ownership of collected material.

---

**[Live Demo](https://movie-talk-production.up.railway.app/) · [Source Code](https://github.com/mariam-elsherbeny/Movie-Talk)**

Developed by [Mariam Elsherbeny](https://github.com/mariam-elsherbeny)
