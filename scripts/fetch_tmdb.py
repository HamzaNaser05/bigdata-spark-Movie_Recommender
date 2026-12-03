"""Download TMDB metadata for every movie in MovieLens links.csv.

Usage:
    export TMDB_API_KEY=your_key_here          (Windows PowerShell: $env:TMDB_API_KEY="your_key_here")
    pip install requests
    python fetch_tmdb.py links.csv movies_tmdb.jsonl

Output: one JSON object per line (JSONL), easy for NiFi and Spark to read.
Safe to stop and re-run: movies already in the output file are skipped.
"""
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

API_KEY = os.environ.get("TMDB_API_KEY")
if not API_KEY:
    sys.exit("Set the TMDB_API_KEY environment variable first.")

LINKS_CSV = sys.argv[1] if len(sys.argv) > 1 else "links.csv"
OUT_FILE = sys.argv[2] if len(sys.argv) > 2 else "movies_tmdb.jsonl"
WORKERS = 8          # parallel requests
MAX_PER_SEC = 30     # stay well under TMDB's limit (about 40-50/s)

session = requests.Session()


def fetch(movie_id, tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}"
    params = {"api_key": API_KEY, "append_to_response": "credits"}
    for attempt in range(5):
        try:
            r = session.get(url, params=params, timeout=15)
        except requests.RequestException:
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            d = r.json()
            return {
                "movieId": movie_id,
                "tmdbId": tmdb_id,
                "title": d.get("title"),
                "overview": d.get("overview"),
                "release_date": d.get("release_date"),
                "genres": [g["name"] for g in d.get("genres", [])],
                "vote_average": d.get("vote_average"),
                "poster_path": d.get("poster_path"),
                "backdrop_path": d.get("backdrop_path"),
                "cast": [c["name"] for c in d.get("credits", {}).get("cast", [])[:10]],
            }
        if r.status_code == 404:
            return {"movieId": movie_id, "tmdbId": tmdb_id, "not_found": True}
        if r.status_code == 429:  # rate limited, wait and retry
            time.sleep(int(r.headers.get("Retry-After", 2)))
            continue
        time.sleep(2 ** attempt)
    return None  # gave up, will be retried on the next run


def main():
    done = set()
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as f:
            for line in f:
                done.add(json.loads(line)["movieId"])

    todo = []
    with open(LINKS_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            mid = int(row["movieId"])
            if mid in done or not row["tmdbId"]:
                continue
            todo.append((mid, int(row["tmdbId"])))

    print(f"{len(done)} already done, {len(todo)} to fetch")
    delay = WORKERS / MAX_PER_SEC
    ok = failed = 0

    def job(pair):
        time.sleep(delay)
        return fetch(*pair)

    with open(OUT_FILE, "a", encoding="utf-8") as out, ThreadPoolExecutor(WORKERS) as pool:
        for result in pool.map(job, todo):
            if result is None:
                failed += 1
                continue
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
            ok += 1
            if ok % 500 == 0:
                out.flush()
                print(f"{ok} fetched...")

    print(f"Finished: {ok} saved, {failed} failed (re-run to retry them)")


if __name__ == "__main__":
    main()
