"""
run_pipeline.py - Pipeline orchestrator for Problem Intelligence.

Ties together the scraping and LLM processing steps into a single
command with multiple execution modes.

Usage:
    python tools/run_pipeline.py              # full run (scrape + process)
    python tools/run_pipeline.py --dry-run    # scrape only, no LLM cost
    python tools/run_pipeline.py --scrape-only   # just scrape
    python tools/run_pipeline.py --process-only  # LLM on existing raw posts
    python tools/run_pipeline.py --limit 5       # 5 posts per subreddit
    python tools/run_pipeline.py --yes           # skip cost confirmation
"""

import argparse
import os
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

SQLITE_PATH = os.getenv("SQLITE_PATH", "data/problems.sqlite")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_db_path() -> Path:
    """Return the absolute path to the SQLite database file."""
    path = Path(SQLITE_PATH)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path


def _count_unprocessed_posts() -> int:
    """Return the number of raw posts that have not been processed yet."""
    db_path = _get_db_path()
    if not db_path.exists():
        return 0
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM raw_posts WHERE processed = 0")
        count = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        count = 0
    finally:
        conn.close()
    return count


def _count_total_posts() -> int:
    """Return the total number of raw posts in the database."""
    db_path = _get_db_path()
    if not db_path.exists():
        return 0
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM raw_posts")
        count = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        count = 0
    finally:
        conn.close()
    return count


def _count_problems() -> int:
    """Return the total number of problems in the database."""
    db_path = _get_db_path()
    if not db_path.exists():
        return 0
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM problems")
        count = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        count = 0
    finally:
        conn.close()
    return count


def _estimate_cost(num_posts: int) -> float:
    """
    Estimate the Anthropic API cost for processing *num_posts* posts.

    Rough estimate: ~$0.01-0.03 per post using Claude Sonnet.
    We use $0.02 as the midpoint.
    """
    return num_posts * 0.02


def _format_duration(seconds: float) -> str:
    """Return a human-readable duration string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes < 60:
        return f"{minutes}m {secs:.0f}s"
    hours = int(minutes // 60)
    mins = minutes % 60
    return f"{hours}h {mins}m {secs:.0f}s"


# ---------------------------------------------------------------------------
# Pipeline steps
# ---------------------------------------------------------------------------

def run_scrape(limit: int) -> int:
    """
    Run the Reddit scraper.

    Returns the number of posts scraped.
    """
    try:
        from tools.scrape_reddit import scrape_reddit
    except ImportError:
        print("[ERROR] tools/scrape_reddit.py not found or missing scrape_reddit().")
        print("        Make sure the scraper tool exists before running the pipeline.")
        return 0

    print(f"\n{'='*60}")
    print(f"  STEP 1: Scraping Reddit (limit={limit} posts/subreddit)")
    print(f"{'='*60}\n")

    posts_before = _count_total_posts()
    scrape_reddit(limit=limit)
    posts_after = _count_total_posts()

    scraped = posts_after - posts_before
    print(f"\n  Scraped {scraped} new posts (total in DB: {posts_after})")
    return scraped


def run_process(yes: bool = False) -> int:
    """
    Run LLM processing on unprocessed raw posts.

    Returns the number of problems generated.
    """
    try:
        from tools.process_with_llm import process_with_llm
    except ImportError:
        print("[ERROR] tools/process_with_llm.py not found or missing process_with_llm().")
        print("        Make sure the LLM processor tool exists before running the pipeline.")
        return 0

    unprocessed = _count_unprocessed_posts()
    if unprocessed == 0:
        print("\n  No unprocessed posts found. Nothing to do.")
        return 0

    estimated_cost = _estimate_cost(unprocessed)

    print(f"\n{'='*60}")
    print(f"  STEP 2: Processing with LLM")
    print(f"{'='*60}")
    print(f"  Posts to process : {unprocessed}")
    print(f"  Estimated cost   : ${estimated_cost:.2f}")
    print()

    if not yes:
        try:
            confirm = input("  Proceed with LLM processing? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n  Aborted by user.")
            return 0
        if confirm not in ("y", "yes"):
            print("  Skipped LLM processing.")
            return 0

    problems_before = _count_problems()
    process_with_llm()
    problems_after = _count_problems()

    generated = problems_after - problems_before
    print(f"\n  Generated {generated} new problems (total in DB: {problems_after})")
    return generated


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        description="Problem Intelligence Pipeline - scrape Reddit and process with LLM.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python tools/run_pipeline.py                  # full pipeline (scrape + LLM)
  python tools/run_pipeline.py --dry-run        # scrape only, skip LLM
  python tools/run_pipeline.py --scrape-only    # just scrape
  python tools/run_pipeline.py --process-only   # process existing raw posts
  python tools/run_pipeline.py --limit 5 --yes  # small test, auto-confirm
        """,
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--dry-run",
        action="store_true",
        help="Scrape only, no LLM processing (no cost incurred).",
    )
    mode_group.add_argument(
        "--scrape-only",
        action="store_true",
        help="Run the scraper only (alias for --dry-run).",
    )
    mode_group.add_argument(
        "--process-only",
        action="store_true",
        help="Run LLM processing on existing raw posts (skip scraping).",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Number of posts to scrape per subreddit (default: 10).",
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Skip the cost confirmation prompt before LLM processing.",
    )

    return parser


def main() -> None:
    """Entry point for the pipeline."""
    parser = build_parser()
    args = parser.parse_args()

    start_time = time.time()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    print()
    print("=" * 60)
    print("  Problem Intelligence Pipeline")
    print(f"  Started at: {now}")
    print("=" * 60)

    posts_scraped = 0
    problems_generated = 0
    estimated_cost = 0.0

    # --- Determine which steps to run ---
    do_scrape = not args.process_only
    do_process = not (args.dry_run or args.scrape_only)

    # --- Step 1: Scrape ---
    if do_scrape:
        posts_scraped = run_scrape(limit=args.limit)

    # --- Step 2: Process ---
    if do_process:
        unprocessed = _count_unprocessed_posts()
        estimated_cost = _estimate_cost(unprocessed)
        problems_generated = run_process(yes=args.yes)
    else:
        print("\n  LLM processing skipped (dry-run / scrape-only mode).")

    # --- Summary ---
    elapsed = time.time() - start_time

    print()
    print("=" * 60)
    print("  Pipeline Summary")
    print("=" * 60)
    print(f"  Posts scraped       : {posts_scraped}")
    print(f"  Problems generated  : {problems_generated}")
    print(f"  Estimated LLM cost  : ${estimated_cost:.2f}")
    print(f"  Total time          : {_format_duration(elapsed)}")
    print(f"  Database            : {_get_db_path()}")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
