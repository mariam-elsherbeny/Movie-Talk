# ScriptSense

Ask questions about movies and see the script scenes behind each answer (retrieval-augmented generation).

```mermaid
flowchart LR
  A[Scripts] --> B[Title-tagged chunks] --> C[MiniLM embeddings]
  Q[Question + movie filter] --> C --> D[Top scenes] --> E[Qwen2.5 Instruct] --> F[Cited answer]
```

## Run
1. `pip install -r requirements.txt`
2. `python scrape.py` (check the site's terms first)
3. Run `scriptsense.ipynb` to create `embeddings.npy` and `chunks.parquet`, and keep both in this folder.
4. `python app.py`

The default model needs a GPU. For a lighter one, set `MODEL_ID=Qwen/Qwen2.5-1.5B-Instruct`.

## Data
Scripts belong to their owners and are not included in this repository.

## Limits
Retrieval works on short excerpts, so it cannot summarize a whole film.
