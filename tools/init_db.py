"""
init_db.py - Initialize the SQLite database for the Problem Intelligence dashboard.

Creates the problems, raw_posts, and scrape_runs tables with all fields
expected by the frontend. Adds indexes for common query patterns.

Usage:
    python tools/init_db.py
"""

import os
import sys
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load environment
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

SQLITE_PATH = os.getenv("SQLITE_PATH", "data/problems.sqlite")

def get_db_path() -> Path:
    """Return the absolute path to the SQLite database file."""
    path = Path(SQLITE_PATH)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path


def init_database() -> None:
    """Create the database file, tables, and indexes."""
    db_path = get_db_path()

    # Ensure the parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    # ------------------------------------------------------------------
    # problems table
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id                   TEXT PRIMARY KEY,
            title                TEXT NOT NULL,
            problem              TEXT NOT NULL,
            description          TEXT,
            country              TEXT,
            region               TEXT,
            industry             TEXT,
            ai_summary           TEXT,
            tags                 TEXT,
            tam_value            REAL,
            confidence_score     INTEGER CHECK (confidence_score BETWEEN 0 AND 100),
            mention_count        INTEGER DEFAULT 0,
            estimated_cost       REAL,
            no_code_feasible     INTEGER DEFAULT 0,
            evidence_snippets    TEXT,
            willingness_to_pay   TEXT,
            tam_analysis         TEXT,
            technical_complexity INTEGER CHECK (technical_complexity BETWEEN 1 AND 10),
            development_time     TEXT,
            team_size            TEXT,
            mvp_feasibility      TEXT,
            tech_stack           TEXT,
            ai_tools             TEXT,
            data_source          TEXT,
            market_size          TEXT,
            problem_frequency    TEXT,
            price_point          TEXT,
            source_urls          TEXT,
            subreddit            TEXT,
            created_at           TEXT NOT NULL,
            updated_at           TEXT NOT NULL,
            processing_status    TEXT DEFAULT 'complete'
        )
    """)

    # ------------------------------------------------------------------
    # raw_posts table
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raw_posts (
            id            TEXT PRIMARY KEY,
            subreddit     TEXT,
            title         TEXT,
            selftext      TEXT,
            author        TEXT,
            score         INTEGER,
            num_comments  INTEGER,
            created_utc   REAL,
            url           TEXT,
            top_comments  TEXT,
            scraped_at    TEXT NOT NULL,
            processed     INTEGER DEFAULT 0
        )
    """)

    # ------------------------------------------------------------------
    # scrape_runs table
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scrape_runs (
            run_id              TEXT PRIMARY KEY,
            started_at          TEXT NOT NULL,
            finished_at         TEXT,
            subreddits          TEXT,
            posts_scraped       INTEGER DEFAULT 0,
            problems_generated  INTEGER DEFAULT 0,
            status              TEXT DEFAULT 'running'
        )
    """)

    # ------------------------------------------------------------------
    # Indexes for common query patterns
    # ------------------------------------------------------------------
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_problems_region ON problems (region)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_problems_industry ON problems (industry)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_problems_confidence ON problems (confidence_score)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_problems_tam ON problems (tam_value)")

    conn.commit()
    conn.close()

    print(f"Database initialized successfully at: {db_path}")
    print("Tables created: problems, raw_posts, scrape_runs")
    print("Indexes created: region, industry, confidence_score, tam_value")


# ---------------------------------------------------------------------------
# Main entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_database()
