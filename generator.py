"""Streams a cited answer from the LLM."""
from threading import Thread

from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

import config

SYSTEM = ("Answer only from the numbered script excerpts and cite them like [1]. "
          "If they do not answer the question, say so. Summarize in your own words.")


class Generator:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained(config.MODEL_ID)
        self.llm = AutoModelForCausalLM.from_pretrained(
            config.MODEL_ID, torch_dtype="auto", device_map="auto")

    def stream(self, query, scenes):
        context = "\n\n".join(f"[{n}] {s['title']}: {s['text']}"
                              for n, s in enumerate(scenes, 1))
        messages = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"{context}\n\nQuestion: {query}"}]
        inputs = self.tokenizer.apply_chat_template(
            messages, add_generation_prompt=True,
            return_tensors="pt", return_dict=True).to(self.llm.device)
        streamer = TextIteratorStreamer(self.tokenizer, skip_prompt=True,
                                        skip_special_tokens=True, timeout=120)
        Thread(target=self.llm.generate, daemon=True, kwargs=dict(
            **inputs, streamer=streamer, max_new_tokens=350,
            do_sample=True, temperature=0.3)).start()
        answer = ""
        for token in streamer:
            answer += token
            yield answer
