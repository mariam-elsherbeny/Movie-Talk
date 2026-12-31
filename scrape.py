vscode_lsp_terminal_prompt_tracker= {}
"""Scrape movie scripts from imsdb.com into scripts.json.

python scrape.py --limit 3    # quick test
python scrape.py              # 200 movies
"""
import argparse
import json
import time
from pathlib import Path
from urllib.parse import unquote, urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://imsdb.com"
LIST_URL = BASE_URL + "/all-scripts.html"
OUTPUT = Path("scripts.json")
POPULAR = Path(__file__).parent / "popular.txt"  # always collected, on top of --limit
AGENT = "MovieTalk-student-project"

session = requests.Session()
session.headers["User-Agent"] = AGENT


def load_robots():
    res = session.get(BASE_URL + "/robots.txt", timeout=30)
    robots = RobotFileParser()
    if res.status_code == 404:
        robots.parse([])
    else:
        res.raise_for_status()
        robots.parse(res.text.splitlines())
    return robots


def get_soup(url, robots):
    if not robots.can_fetch(AGENT, url):
        raise ValueError("blocked by robots.txt")
    time.sleep(1)  # be polite to the server
    res = session.get(url, timeout=30)
    res.raise_for_status()
    return BeautifulSoup(res.content, "html.parser")


def get_movie_links(robots):
    soup = get_soup(LIST_URL, robots)
    links = [urljoin(BASE_URL, a["href"]) for a in soup.select('a[href^="/Movie Scripts/"]')]
    return list(dict.fromkeys(links))  # remove duplicates, keep order


def title_of(url):
    return unquote(url.rsplit("/", 1)[-1]).removesuffix(" Script.html")


def get_movie(url, robots):
    info = get_soup(url, robots)
    link = info.select_one('a[href^="/scripts/"]')
    if not link:
        raise ValueError("no web version of this script")
    script_url = urljoin(BASE_URL, link["href"])
    soup = get_soup(script_url, robots)
    block = soup.select_one("td.scrtext pre") or soup.select_one("td.scrtext")
    content = block.get_text(" ", strip=True) if block else ""
    if len(content.split()) < 1000:
        raise ValueError("no full script on page")
    return {"title": title_of(url), "source": script_url, "content": content, "page": url}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=200, help="number of movies to collect")
    args = parser.parse_args()

    movies = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else []
    seen = {m.get("page") for m in movies}
    robots = load_robots()
    links = get_movie_links(robots)
    print(f"Found {len(links)} movie pages")
    if not links:
        raise SystemExit("No links found: the page layout differs or the request was blocked.")

    def collect(url):
        if url in seen:
            return
        try:
            movies.append(get_movie(url, robots))
        except (requests.RequestException, ValueError) as error:
            print(f"Skipped {url}: {error}")
            return
        seen.add(url)
        print(f"[{len(movies)}] Saved: {movies[-1]['title']}")
        OUTPUT.write_text(json.dumps(movies, ensure_ascii=False), encoding="utf-8")

    for url in links:
        if len(movies) >= args.limit:
            break
        collect(url)

    by_title = {title_of(url): url for url in links}
    popular = POPULAR.read_text(encoding="utf-8").splitlines() if POPULAR.exists() else []
    for title in popular:
        if title in by_title:
            collect(by_title[title])
        else:
            print(f"Skipped {title}: not on the script list")

    print(f"{len(movies)} movies in {OUTPUT}")


if __name__ == "__main__":
    main()