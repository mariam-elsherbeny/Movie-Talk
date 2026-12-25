"""Chat server: uvicorn server:app"""
import json
import logging
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from chat_logic import find_movie, find_section, natural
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
    history: list[Message] = Field(default=[], max_length=6)
    movie: str | None = None


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


def reply(chat):
    named, matched = find_movie(chat.message, retriever.titles)
    movie = named or (chat.movie if chat.movie in retriever.titles else None)
    if not movie:
        yield {"text": "Which movie do you mean? Type its name. "
                       "If you already did, I don't have it yet."}
        return

    previous = next((m.content for m in reversed(chat.history) if m.role == "user"), "")
    query = chat.message
    if named and chat.message.strip(" ?!.").lower() == matched.lower():
        query = previous if not chat.movie and previous else "What is this movie about?"
    section = find_section(query)
    # add the last question so follow-ups like "why did he do that?" can be searched
    same_movie = not named or named == chat.movie
    search = f"{previous} {query}" if same_movie and chat.movie else query
    scenes = retriever.search(search, movie, section)

    meta = {"movie": movie, "name": natural(movie)}
    if SHOW_SOURCES:
        meta["sources"] = [s["text"] for s in scenes]
    yield meta
    history = [m.model_dump() for m in chat.history] if same_movie else []
    for answer in generator.stream(query, scenes, history):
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
