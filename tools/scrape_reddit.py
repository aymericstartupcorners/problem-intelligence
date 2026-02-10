"""
scrape_reddit.py - Scrape Reddit for problem-signal posts using PRAW.

Searches targeted subreddits for posts that indicate real user frustrations,
unmet needs, and willingness to pay. Results are stored in the SQLite database
(raw_posts table) and optionally dumped as JSON for downstream processing.

Setup
-----
1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..." at the bottom.
3. Choose "script" as the app type.
4. Fill in:
   - name: ProblemIntelligence (or any name)
   - redirect uri: http://localhost:8080
5. After creating, note:
   - client_id:     the string under "personal use script"
   - client_secret: the string labelled "secret"
6. Add these to your .env file at the project root:
       REDDIT_CLIENT_ID=<your_client_id>
       REDDIT_CLIENT_SECRET=<your_client_secret>
       REDDIT_USER_AGENT=ProblemIntelligence/1.0

Usage
-----
    python tools/scrape_reddit.py                      # default: 10 posts per combo
    python tools/scrape_reddit.py --limit 25            # 25 posts per combo
    python tools/scrape_reddit.py --subreddits SaaS,startups
    python tools/scrape_reddit.py --dry-run             # preview without scraping
"""

import argparse
import json
import os
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load environment
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# ---------------------------------------------------------------------------
# Import database path helper from init_db
# ---------------------------------------------------------------------------
sys.path.insert(0, str(PROJECT_ROOT))
from tools.init_db import get_db_path, init_database

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
DEFAULT_SUBREDDITS = [
    "Entrepreneur",
    "startups",
    "SaaS",
    "smallbusiness",
    "sideproject",
    "indiehackers",
]

PROBLEM_QUERIES = [
    "frustrated with",
    "I wish there was",
    "would pay for",
    "biggest pain point",
    "no good solution",
    "looking for a tool",
    "need a better way",
    "annoying that",
    "struggling with",
    "hate that there's no",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


def _get_reddit_instance():
    """
    Build and return an authenticated PRAW Reddit instance.

    Raises RuntimeError with a clear message when credentials are missing
    or authentication fails.
    """
    try:
        import praw  # noqa: delay import so --dry-run works without praw
    except ImportError:
        raise RuntimeError(
            "PRAW is not installed. Run:  pip install praw"
        )

    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "ProblemIntelligence/1.0")

    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing Reddit API credentials.\n"
            "Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in your .env file.\n"
            "See docstring at the top of this file for setup instructions."
        )

    try:
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        # Force authentication check (read-only is fine for searching)
        reddit.read_only = True
        _ = reddit.user.me()  # Will be None for read-only / script apps
    except Exception as e:
        raise RuntimeError(
            f"Reddit authentication failed: {e}\n"
            "Double-check REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env."
        )

    return reddit


def _get_connection() -> sqlite3.Connection:
    """Return a sqlite3 connection to the problems database."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _existing_post_ids(conn: sqlite3.Connection) -> set:
    """Return a set of all post IDs already in raw_posts."""
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM raw_posts")
    return {row["id"] for row in cursor.fetchall()}


def _extract_top_comments(submission, n: int = 5) -> list[str]:
    """
    Return the top *n* comments (by score) from a submission as plain strings.

    Gracefully handles deleted comments and API errors.
    """
    try:
        submission.comment_sort = "top"
        submission.comments.replace_more(limit=0)  # skip "load more" stubs
        comments = sorted(
            submission.comments.list(),
            key=lambda c: c.score,
            reverse=True,
        )
        result = []
        for comment in comments[:n]:
            body = getattr(comment, "body", None)
            if body and body not in ("[deleted]", "[removed]"):
                result.append(body)
        return result
    except Exception:
        return []


def _save_json_backup(posts: list[dict]) -> Path:
    """
    Save a list of post dicts to .tmp/reddit_raw_{timestamp}.json.

    Returns the path to the written file.
    """
    tmp_dir = PROJECT_ROOT / ".tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filepath = tmp_dir / f"reddit_raw_{timestamp}.json"

    with open(filepath, "w", encoding="utf-8") as fh:
        json.dump(posts, fh, indent=2, ensure_ascii=False, default=str)

    return filepath


# ---------------------------------------------------------------------------
# Scrape run tracking
# ---------------------------------------------------------------------------

def _start_run(conn: sqlite3.Connection, subreddits: list[str]) -> str:
    """Insert a new row into scrape_runs and return the run_id."""
    run_id = str(uuid.uuid4())
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO scrape_runs (run_id, started_at, subreddits, posts_scraped, status)
        VALUES (?, ?, ?, 0, 'running')
        """,
        (run_id, _now_iso(), json.dumps(subreddits)),
    )
    conn.commit()
    return run_id


def _finish_run(
    conn: sqlite3.Connection,
    run_id: str,
    posts_scraped: int,
    status: str = "completed",
) -> None:
    """Update the scrape_runs row with final stats."""
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE scrape_runs
        SET finished_at = ?, posts_scraped = ?, status = ?
        WHERE run_id = ?
        """,
        (_now_iso(), posts_scraped, status, run_id),
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Core scraping logic
# ---------------------------------------------------------------------------

def scrape(
    subreddits: list[str],
    limit: int = 10,
    dry_run: bool = False,
) -> list[dict]:
    """
    Scrape Reddit for problem-signal posts.

    Parameters
    ----------
    subreddits : list[str]
        Subreddit names to search (without the "r/" prefix).
    limit : int
        Maximum posts to fetch per subreddit + query combination.
    dry_run : bool
        If True, just print what would be scraped without making API calls.

    Returns
    -------
    list[dict]
        The newly scraped post records (empty list on dry run).
    """
    total_combos = len(subreddits) * len(PROBLEM_QUERIES)

    if dry_run:
        print("=" * 60)
        print("DRY RUN - no API calls will be made")
        print("=" * 60)
        print(f"Subreddits ({len(subreddits)}): {', '.join(subreddits)}")
        print(f"Queries    ({len(PROBLEM_QUERIES)}): {len(PROBLEM_QUERIES)} problem-signal phrases")
        print(f"Limit      : {limit} posts per combination")
        print(f"Total combos: {total_combos}")
        print(f"Max posts   : {total_combos * limit}")
        print()
        for sub in subreddits:
            for query in PROBLEM_QUERIES:
                print(f"  r/{sub}  ->  \"{query}\"  (up to {limit} posts)")
        print()
        print("Run without --dry-run to execute.")
        return []

    # ---- Authenticate ----
    reddit = _get_reddit_instance()
    print(f"Authenticated with Reddit API (read-only).")

    # ---- Ensure database is ready ----
    init_database()
    conn = _get_connection()
    existing_ids = _existing_post_ids(conn)
    print(f"Database ready. {len(existing_ids)} posts already stored.\n")

    # ---- Start scrape run ----
    run_id = _start_run(conn, subreddits)

    all_new_posts: list[dict] = []
    combo_num = 0

    try:
        for sub_name in subreddits:
            subreddit = reddit.subreddit(sub_name)

            for query in PROBLEM_QUERIES:
                combo_num += 1
                print(
                    f"[{combo_num}/{total_combos}] r/{sub_name} | "
                    f"\"{query}\" ...",
                    end=" ",
                    flush=True,
                )

                try:
                    results = subreddit.search(
                        query,
                        sort="relevance",
                        time_filter="year",
                        limit=limit,
                    )

                    batch_new = 0
                    for submission in results:
                        post_id = submission.id

                        if post_id in existing_ids:
                            continue

                        # Collect top comments
                        top_comments = _extract_top_comments(submission, n=5)

                        post_record = {
                            "id": post_id,
                            "subreddit": sub_name,
                            "title": submission.title,
                            "selftext": submission.selftext,
                            "author": str(submission.author) if submission.author else "[deleted]",
                            "score": submission.score,
                            "num_comments": submission.num_comments,
                            "created_utc": submission.created_utc,
                            "url": submission.url,
                            "top_comments": json.dumps(top_comments, ensure_ascii=False),
                            "scraped_at": _now_iso(),
                            "processed": 0,
                        }

                        # Insert into database
                        cursor = conn.cursor()
                        cursor.execute(
                            """
                            INSERT OR IGNORE INTO raw_posts
                                (id, subreddit, title, selftext, author, score,
                                 num_comments, created_utc, url, top_comments,
                                 scraped_at, processed)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                post_record["id"],
                                post_record["subreddit"],
                                post_record["title"],
                                post_record["selftext"],
                                post_record["author"],
                                post_record["score"],
                                post_record["num_comments"],
                                post_record["created_utc"],
                                post_record["url"],
                                post_record["top_comments"],
                                post_record["scraped_at"],
                                post_record["processed"],
                            ),
                        )
                        conn.commit()

                        existing_ids.add(post_id)
                        all_new_posts.append(post_record)
                        batch_new += 1

                    print(f"{batch_new} new posts")

                except Exception as e:
                    error_msg = str(e).lower()
                    if "rate" in error_msg or "429" in error_msg:
                        print(f"RATE LIMITED - skipping ({e})")
                    elif "403" in error_msg or "forbidden" in error_msg:
                        print(f"FORBIDDEN - check credentials ({e})")
                    elif "404" in error_msg or "not found" in error_msg:
                        print(f"SUBREDDIT NOT FOUND ({e})")
                    else:
                        print(f"ERROR: {e}")

        # ---- Finish successfully ----
        _finish_run(conn, run_id, len(all_new_posts), status="completed")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        _finish_run(conn, run_id, len(all_new_posts), status="interrupted")

    except Exception as e:
        print(f"\nFatal error: {e}")
        _finish_run(conn, run_id, len(all_new_posts), status="failed")
        raise

    finally:
        conn.close()

    # ---- Save JSON backup ----
    if all_new_posts:
        json_path = _save_json_backup(all_new_posts)
        print(f"\nJSON backup saved to: {json_path}")

    # ---- Summary ----
    print()
    print("=" * 60)
    print(f"Scrape complete.  Run ID: {run_id[:8]}...")
    print(f"New posts scraped: {len(all_new_posts)}")
    print(f"Total posts in DB: {len(existing_ids)}")
    print("=" * 60)

    return all_new_posts


# ---------------------------------------------------------------------------
# Main entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Scrape Reddit for problem-signal posts using PRAW.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Max posts per subreddit+query combination (default: 10)",
    )
    parser.add_argument(
        "--subreddits",
        type=str,
        default=None,
        help="Comma-separated list of subreddits to scrape (overrides defaults)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be scraped without making API calls",
    )

    args = parser.parse_args()

    if args.subreddits:
        subreddit_list = [s.strip() for s in args.subreddits.split(",") if s.strip()]
    else:
        subreddit_list = DEFAULT_SUBREDDITS

    scrape(
        subreddits=subreddit_list,
        limit=args.limit,
        dry_run=args.dry_run,
    )
