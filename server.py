"""Chat server: uvicorn server:app"""
import json
import logging
import os
import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from chat_logic import find_movie, find_section, natural
from config import CHUNK_OVERLAP
from generator import Generator
from retriever import Retriever

SHOW_SOURCES = os.getenv("SHOW_SOURCES", "1") == "1"
app = FastAPI()
retriever, generator = Retriever(), Generator()


class Message(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(max_length=4000)


class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    history: list[Message] = Field(default=[], max_length=12)
    movie: str | None = None


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


def widen(scene):
    """Join a matching chunk with the chunks just before and after it."""
    df = retriever.df
    near = df[(df["title"] == scene["title"]) & df["part"].between(
        scene["part"] - 1, scene["part"] + 1)].sort_values("part")
    words = []
    for i, text in enumerate(near["text"]):
        words += text.split()[CHUNK_OVERLAP if i else 0:]
    return {**scene, "text": " ".join(words)}


def reply(chat):
    named, _ = find_movie(chat.message, retriever.titles)
    movie = named or (chat.movie if chat.movie in retriever.titles else None)
    history = [m.model_dump() for m in chat.history]
    scenes = []
    # recommendations don't need script scenes
    if movie and not re.search(r"\b(recommend|suggest)", chat.message, re.IGNORECASE):
        previous = next((m.content for m in reversed(chat.history) if m.role == "user"), "")
        follow_up = chat.movie == movie
        search = f"{previous} {chat.message}" if follow_up else chat.message
        hits = retriever.search(search, movie, find_section(chat.message), k=5)
        scenes = [widen(hit) for hit in hits]

    meta = {}
    if movie:
        meta = {"movie": movie, "name": natural(movie)}
    if scenes and SHOW_SOURCES:
        meta["sources"] = [s["text"] for s in scenes]
    if meta:
        yield meta
    for answer in generator.stream(chat.message, scenes, history):
        yield {"text": answer}


@app.post("/chat")
def chat_endpoint(chat: Chat):
    def lines():
        try:
            for item in reply(chat):
                yield json.dumps(item) + "\n"
        except Exception:
            logging.exception("Chat failed")
            yield json.dumps({"text": "Something went wrong. Please try again."}) + "\n"
    return StreamingResponse(lines(), media_type="application/x-ndjson")