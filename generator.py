"""Streams an answer from Google's Gemini API. Needs the GEMINI_API_KEY environment variable."""
import json
import os

import requests

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
SYSTEM = ("You are a friendly movie chat buddy. Answer briefly, using only the numbered "
          "script excerpts and the chat so far. If they don't answer the question, say so. "
          "If asked about a different film from the excerpts, say you don't have it. "
          "Use your own words and don't quote the script at length.")


class Generator:
    def __init__(self):
        self.key = os.getenv("GEMINI_API_KEY")
        if not self.key:
            raise SystemExit("Set GEMINI_API_KEY first.")

    def stream(self, query, scenes, history=()):
        context = "\n\n".join(f"[{n}] {s['title']}: {s['text']}"
                              for n, s in enumerate(scenes, 1))
        messages = [{"role": "system", "content": SYSTEM}, *history,
                    {"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion: {query}"}]
        with requests.post(URL, stream=True, timeout=60,
                           headers={"Authorization": f"Bearer {self.key}"},
                           json={"model": MODEL, "messages": messages, "stream": True,
                                 "temperature": 0.3, "max_tokens": 1000}) as res:
            if res.status_code == 429:
                yield "I've hit the free usage limit. Try again later."
                return
            if not res.ok:
                raise RuntimeError(f"API error {res.status_code}: {res.text[:500]}")
            answer = ""
            for line in res.iter_lines():
                if not line.startswith(b"data: ") or line == b"data: [DONE]":
                    continue
                choices = json.loads(line[6:]).get("choices")
                token = choices[0]["delta"].get("content") if choices else None
                if token:
                    answer += token
                    yield answer