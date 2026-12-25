"""ScriptSense web app: python app.py"""
import html
import logging
import os

import gradio as gr

import config
from generator import Generator
from retriever import Retriever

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

retriever = Retriever()
generator = Generator()


def scene_cards(scenes):
    return "".join(f"""
<article class="scene">
  <h3>[{n}] {html.escape(s['title'])}</h3>
  <p>{html.escape(s['text'])}</p>
  <a href="{html.escape(s['source'])}" target="_blank">Open source page</a>
</article>""" for n, s in enumerate(scenes, 1))


def ask(query, movie, section):
    if not query.strip():
        yield "Type a question first.", ""
        return
    scenes = retriever.search(query, movie, section)
    if not scenes:
        yield "No scenes found. Try another part of the movie.", ""
        return
    cards = scene_cards(scenes)
    yield "Writing the answer…", cards
    try:
        for answer in generator.stream(query, scenes):
            yield answer, cards
    except Exception:
        logging.exception("Generation failed")
        yield "The model could not answer. The scenes are still shown below.", cards


with gr.Blocks(css=CSS, title="ScriptSense",
               theme=gr.themes.Soft(primary_hue="purple")) as demo:
    gr.Markdown("# ScriptSense\nAsk about a movie and see the scenes behind the answer.",
                elem_id="head")
    query = gr.Textbox(label="Your question",
                       placeholder="Pick a movie, then ask what happens")
    with gr.Row():
        movie = gr.Dropdown([config.ALL_MOVIES] + retriever.titles,
                            value=config.ALL_MOVIES, label="Movie")
        section = gr.Radio(config.SECTIONS, value="Anywhere", label="Part of the movie")
    button = gr.Button("Ask", elem_id="ask")
    gr.Examples(["What does the main character want?", "Where does the story take place?"],
                inputs=query)
    answer = gr.Markdown()
    scenes = gr.HTML()
    button.click(ask, [query, movie, section], [answer, scenes])
    query.submit(ask, [query, movie, section], [answer, scenes])

if __name__ == "__main__":
    demo.queue().launch(share=os.getenv("SHARE") == "1")
