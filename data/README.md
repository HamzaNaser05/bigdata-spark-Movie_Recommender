# Data

Nothing in this folder is committed except this file.

- `raw/`: download MovieLens 32M from https://grouplens.org/datasets/movielens/32m/ and unzip `ratings.csv`, `movies.csv`, `tags.csv`, `links.csv` here.
- `tmdb/`: output of `python scripts/fetch_tmdb.py data/raw/links.csv data/tmdb/movies_tmdb.jsonl`.
