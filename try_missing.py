"""See how the app answers questions about movies that were not scraped."""
import json

from generator import Generator
from retriever import Retriever

with open("missing.json", encoding="utf-8") as f:
    cases = [c for c in json.load(f) if c["reason"] == "movie not scraped"][:5]
if not cases:
    raise SystemExit("No unscraped movies to try.")

retriever, generator = Retriever(), Generator()
for case in cases:
    question = f"In the movie {case['movie']}: {case['question']}"
    scenes = retriever.search(question)  # searches all movies
    answer = ""
    for answer in generator.stream(question, scenes):
        pass
    print(f"\nQ: {question}")
    print("Retrieved:", ", ".join(s["title"] for s in scenes))
    print("A:", answer)