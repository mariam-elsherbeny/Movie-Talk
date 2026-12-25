# ScriptSense

Ask questions about movies and see the script scenes behind each answer (retrieval-augmented generation).

```mermaid
flowchart LR
  A[Scripts] --> B[Chunks] --> C[MiniLM embeddings]
  Q[Question + filters] --> C --> D[Top 20] --> R[Cross-encoder rerank] --> E[Top 4] --> F[Qwen2.5] --> G[Cited answer]
```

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
