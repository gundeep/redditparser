# reddit-fetcher

Simple Python CLI to fetch posts from a subreddit using Reddit's public JSON API.

Features
- Uses the unauthenticated Reddit JSON endpoints (no OAuth required).
- Paginates using the `after` token and supports fetching up to a specified maximum.

Limitations & notes
- "All posts" is ambiguous and potentially unbounded — this tool fetches up to `--max` posts (default 500).
- Unauthenticated requests are rate-limited; if you need large-scale or authenticated access, use PRAW with proper credentials.

Installation

1. Create a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install requirements:

```bash
pip install -r requirements.txt
```

Usage

- Fetch and print 100 recent posts from r/python:

```bash
python reddit_fetcher.py python --max 100
```

- Save 250 posts to a file:

```bash
python reddit_fetcher.py news --max 250 --out news_posts.json
```

Options
- `--max`: maximum number of posts to fetch (default 500).
- `--out`: output file to save JSON array of post objects.
- `--sleep`: seconds to sleep between requests (default 1.0).
- `--user-agent`: custom User-Agent header to send to Reddit.

If you want OAuth-authenticated access (higher rate limits, more endpoints), consider using PRAW:

https://praw.readthedocs.io/
