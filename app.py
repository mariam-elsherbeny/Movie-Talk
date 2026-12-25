import html
import os
from threading import Thread

import gradio as gr
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

MODEL_ID = os.getenv("MODEL_ID", "Qwen/Qwen2.5-7B-Instruct")
ALL = "All movies"

df = pd.read_parquet("chunks.parquet")
emb = np.load("embeddings.npy")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
llm = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype="auto", device_map="auto")


def search(query, movie, k=4):
    ids = np.arange(len(df)) if movie == ALL else np.flatnonzero(df["title"] == movie)
    scores = emb[ids] @ embedder.encode(query, normalize_embeddings=True)
    return [df.iloc[i] for i in ids[np.argsort(-scores)[:k]]]


def scene_cards(scenes):
    return "".join(f"""
<article class="scene">
  <h3>[{n}] {html.escape(s['title'])}</h3>
  <p>{html.escape(s['text'])}</p>
  <a href="{html.escape(s['source'])}" target="_blank">Open source page</a>
</article>""" for n, s in enumerate(scenes, 1))


def ask(query, movie):
    if not query.strip():
        yield "Type a question first.", ""
        return
    scenes = search(query, movie)
    cards = scene_cards(scenes)
    yield "Finding the scene…", cards
    context = "\n\n".join(f"[{n}] {s['title']}: {s['text']}" for n, s in enumerate(scenes, 1))
    messages = [
        {"role": "system", "content": "Answer only from the numbered script excerpts and cite them "
                                      "like [1]. If they do not answer the question, say so. "
                                      "Summarize in your own words."},
        {"role": "user", "content": f"{context}\n\nQuestion: {query}"},
    ]
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
    ).to(llm.device)
    streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
    Thread(target=llm.generate, kwargs=dict(
        **inputs, streamer=streamer, max_new_tokens=350,
        do_sample=True, temperature=0.3)).start()
    answer = ""
    for token in streamer:
        answer += token
        yield answer, cards


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&display=swap');
.gradio-container {max-width: 1050px !important; margin: auto !important}
#head {background: #2b1740; padding: 22px 28px; border-radius: 8px}
#head * {color: #fff !important}
#head h1 {font-family: 'Courier Prime', monospace; font-size: 2.6rem}
#ask {background: #ff5c8a; color: #2b1740; border: 0; font-weight: 700}
.scene {background: #fff; color: #222; border: 1px solid #ccc; border-left: 34px solid #2b1740;
        padding: 14px 20px; margin-bottom: 12px; font-family: 'Courier Prime', monospace}
.scene h3 {color: #222 !important; margin: 0; font-size: 1rem; text-align: center}
.scene p {color: #222; font-size: .9rem}
.scene a {color: #6b2fa0 !important; font-size: .8rem}
"""

with gr.Blocks(css=CSS, title="ScriptSense",
               theme=gr.themes.Soft(primary_hue="purple")) as demo:
    gr.Markdown("# ScriptSense\nAsk about a movie and see the scenes behind the answer.", elem_id="head")
    with gr.Row():
        query = gr.Textbox(label="Your question", scale=3,
                           placeholder="Pick a movie, then ask what happens at the start")
        movie = gr.Dropdown([ALL] + sorted(df["title"].unique()), value=ALL, label="Movie", scale=2)
    button = gr.Button("Ask", elem_id="ask")
    gr.Examples(["What does the main character want?", "Where does the story take place?"], inputs=query)
    answer = gr.Markdown()
    scenes = gr.HTML()
    button.click(ask, [query, movie], [answer, scenes])
    query.submit(ask, [query, movie], [answer, scenes])

if __name__ == "__main__":
    demo.queue().launch(share=os.getenv("SHARE") == "1")
