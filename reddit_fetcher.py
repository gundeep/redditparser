#!/usr/bin/env python3
"""Simple Reddit fetcher using the public Reddit JSON API.

Usage:
  python reddit_fetcher.py subreddit_name [--max MAX] [--out file.json]

By default this uses the public JSON endpoints (no OAuth). It paginates
using the `after` token and fetches posts until max is reached or there
are no more posts. Reddit allows up to 100 posts per request.

Notes:
 - For large subreddits this may take many requests and be rate-limited.
 - If you have Reddit API credentials and want full API access, consider
   using PRAW. This script keeps dependencies minimal (requests).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from typing import Any, Dict, List, Optional

import requests

BASE_URL = "https://www.reddit.com"


def fetch_subreddit_posts(subreddit: str, max_posts: int = 500, sleep: float = 1.0, user_agent: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetch up to max_posts posts from a subreddit using Reddit's public JSON API.

    Args:
        subreddit: name of subreddit (without r/)
        max_posts: maximum number of posts to fetch (default 500)
        sleep: seconds to sleep between requests to be polite (default 1.0)
        user_agent: optional user agent header. If None, a default is used.

    Returns:
        List of post data dictionaries as returned by Reddit JSON API (the 'data' objects).
    """
    headers = {"User-Agent": user_agent or "reddit-fetcher-script/0.1"}
    posts: List[Dict[str, Any]] = []
    after: Optional[str] = None
    per_request = 100  # Reddit supports up to 100 per request

    while len(posts) < max_posts:
        remaining = max_posts - len(posts)
        limit = per_request if remaining > per_request else remaining
        params = {"limit": str(limit)}
        if after:
            params["after"] = after

        url = f"{BASE_URL}/r/{subreddit}/new.json"
        resp = requests.get(url, headers=headers, params=params, timeout=30)

        if resp.status_code == 404:
            raise ValueError(f"Subreddit not found: r/{subreddit}")
        if resp.status_code == 429:
            # Too many requests; back off
            print("Rate limited by Reddit (429). Sleeping for 10s...", file=sys.stderr)
            time.sleep(10)
            continue
        resp.raise_for_status()

        data = resp.json()
        children = data.get("data", {}).get("children", [])
        if not children:
            # no more posts
            break

        for child in children:
            posts.append(child.get("data", {}))
            if len(posts) >= max_posts:
                break

        after = data.get("data", {}).get("after")
        if not after:
            break

        # be polite
        time.sleep(sleep)

    return posts


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch posts from a subreddit (public Reddit JSON API)")
    parser.add_argument("subreddit", help="Name of the subreddit (without r/) to fetch")
    parser.add_argument("--max", type=int, default=500, help="Maximum number of posts to fetch (default 500)")
    parser.add_argument("--out", help="Output JSON file to save posts. If omitted prints summary to stdout")
    parser.add_argument("--sleep", type=float, default=1.0, help="Seconds to sleep between requests (default 1.0)")
    parser.add_argument("--user-agent", help="Custom User-Agent header to send to Reddit")
    args = parser.parse_args(argv)

    try:
        posts = fetch_subreddit_posts(args.subreddit, max_posts=args.max, sleep=args.sleep, user_agent=args.user_agent)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(posts, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(posts)} posts to {args.out}")
    else:
        # Print a compact summary: id, title, author, score, permalink for each post
        for p in posts:
            print(f"{p.get('id')} | {p.get('score')} | u/{p.get('author')} | {p.get('title')}")
        print(f"\nFetched {len(posts)} posts from r/{args.subreddit}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
