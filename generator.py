"""Streams an answer from Google's Gemini API. Needs the GEMINI_API_KEY environment variable."""
import json
import os

import requests

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
SYSTEM = (
    "You are Movie Talk, a warm, chatty film-loving friend. You discuss movies and shows, "
    "share opinions, recommend titles by genre, mood or franchise (such as the MCU), and "
    "answer questions about sequels or seasons using your general knowledge. "
    "You may get private script notes. Use them for plot details when relevant and ignore "
    "them otherwise. Never mention notes, excerpts, scripts you were given or citation "
    "numbers. Scripts can be early drafts, so trust the finished film if they differ. "
    "Your knowledge may be out of date, so for new releases or renewals say it could have "
    "changed. If you don't know something, say so instead of inventing it. "
    "Keep replies short and natural, and avoid spoilers for films the user didn't ask about.")

class Generator:
    def __init__(self):
        self.key = os.getenv("GEMINI_API_KEY")
        if not self.key:
            raise SystemExit("Set GEMINI_API_KEY first.")

    def stream(self, query, scenes, history=()):
        content = query
        if scenes:
            notes = "\n\n".join(f"{s['title']}: {s['text']}" for s in scenes)
            content = f"<notes>\n{notes}\n</notes>\n\n{query}"
        messages = [{"role": "system", "content": SYSTEM}, *history,
                    {"role": "user", "content": content}]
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