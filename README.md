# ScriptSense

Ask questions about movies and see the script scenes behind each answer (retrieval-augmented generation).

```mermaid
flowchart LR
  A[Scripts] --> B[Chunks] --> C[MiniLM embeddings]
  Q[Question + filters] --> C --> D[Top 20] --> R[Cross-encoder rerank] --> E[Top 4] --> F[Qwen2.5] --> G[Cited answer]
```

<img width="743" height="503" alt="image" src="https://github.com/user-attachments/assets/81554476-4bb1-4367-9632-978be7120408" />

## How it works

ScriptSense is a retrieval-augmented generation (RAG) app: it finds the relevant scenes first, then has a language model answer using only those.

1. **Scraping** (`scrape.py`): `requests` downloads pages from IMSDb, `BeautifulSoup` extracts the script text, and `RobotFileParser` checks `robots.txt`. The result is `scripts.json`.
2. **Chunking** (`build_index.py`): each script is cut into 100-word pieces that overlap by 20, so text at a boundary isn't lost. Each piece keeps its title and position in the movie.
3. **Embeddings** (`build_index.py`): `all-MiniLM-L6-v2` turns each piece into a vector that captures its meaning. `NumPy` stores the vectors and `pandas`/`pyarrow` store the text.
4. **Retrieval** (`retriever.py`): your question becomes a vector too, and the 20 closest pieces are picked by cosine similarity, after the movie and section filters.
5. **Reranking** (`retriever.py`): a cross-encoder, `ms-marco-MiniLM-L-6-v2`, reads the question with each of the 20 and keeps the best 4. It's slower than comparing vectors but usually more accurate.
6. **Generation** (`generator.py`): `Qwen2.5-Instruct`, loaded with `transformers` and `torch`, writes a cited answer and streams it word by word.
7. **Interface** (`app.py`): `Gradio` provides the web page.
8. **Evaluation and tests**: `evaluate.py` measures hit@4 and MRR with and without reranking, and `tests/test_chunk.py` checks the chunking with `pytest`.

## Run
1. `pip install -r requirements.txt`
2. `python scrape.py` (check the site's terms first)
3. `python build_index.py --input scripts.json`
4. `python app.py`

The default model needs a GPU. For a lighter one, set `MODEL_ID=Qwen/Qwen2.5-1.5B-Instruct`.

## Evaluate
`python evaluate.py questions.json` compares retrieval with and without reranking.

## Test
`pip install pytest` then `python -m pytest`

## Data
Scripts belong to their owners and are not included in this repository.

## Limits
Retrieval works on short excerpts, so it cannot summarize a whole film.
