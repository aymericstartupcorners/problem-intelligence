"""
process_with_llm.py - Process raw Reddit posts using Claude to extract structured startup problems.

Reads unprocessed posts from the raw_posts table, sends them in batches to the
Anthropic Claude API, parses the structured JSON response, and inserts validated
problems into the problems table via store_problems.insert_problem().

Usage:
    python tools/process_with_llm.py                     # process up to 20 posts
    python tools/process_with_llm.py --limit 50          # process up to 50 posts
    python tools/process_with_llm.py --batch-size 10     # 10 posts per API call
    python tools/process_with_llm.py --dry-run            # show prompt, skip API call
"""

import argparse
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Load environment
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

SQLITE_PATH = os.getenv("SQLITE_PATH", "data/problems.sqlite")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Ensure the tools package is importable
sys.path.insert(0, str(PROJECT_ROOT))
from tools.store_problems import insert_problem


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db_path() -> Path:
    """Return the absolute path to the SQLite database file."""
    path = Path(SQLITE_PATH)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path


def get_connection() -> sqlite3.Connection:
    """Return a sqlite3 connection with row_factory set to sqlite3.Row."""
    db_path = get_db_path()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def fetch_unprocessed_posts(limit: int) -> list[dict]:
    """Fetch up to *limit* raw_posts where processed = 0."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM raw_posts WHERE processed = 0 ORDER BY created_utc DESC LIMIT ?",
        (limit,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def mark_posts_processed(post_ids: list[str]) -> None:
    """Set processed = 1 for each post id in the list."""
    if not post_ids:
        return
    conn = get_connection()
    cursor = conn.cursor()
    placeholders = ", ".join(["?"] * len(post_ids))
    cursor.execute(
        f"UPDATE raw_posts SET processed = 1 WHERE id IN ({placeholders})",
        post_ids,
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are a startup problem analyst. You receive batches of Reddit posts and extract \
structured startup/business problem data from them.

Your task:
1. Read every post carefully (title, body text, and top comments).
2. Identify distinct real-world problems or pain points people describe.
3. If multiple posts describe the SAME underlying problem, merge them into a single \
problem entry and increase the mention_count accordingly.
4. For each distinct problem, produce a JSON object with ALL of the following fields.

Required fields (must not be null):
- title (string): A concise, descriptive title for the problem.
- problem (string): A 1-2 sentence description of the core problem.
- description (string): A longer paragraph explaining the problem, who it affects, and why it matters.

Optional fields (provide best estimates; use null if truly unknown):
- country (string): Primary country where the problem is reported.
- region (string): Broader region (e.g. "North America", "Europe", "South Asia", "Global").
- industry (string): Industry category (e.g. "FinTech", "Healthcare", "E-commerce", "SaaS").
- ai_summary (string): A concise analytical summary including market opportunity and willingness to pay.
- tags (list of strings): 3-7 relevant tags for categorisation.
- tam_value (number): Total addressable market estimate in USD. Be realistic.
- confidence_score (integer 0-100): How confident you are in this problem based on evidence strength. \
Use 90+ only when multiple posts with strong evidence exist. Use 40-60 for single-post weak signals.
- mention_count (integer): Number of posts in this batch that reference this problem.
- estimated_cost (number): Rough cost in USD to build an MVP solving this problem.
- no_code_feasible (boolean): true if an MVP could be built with no-code/low-code tools.
- evidence_snippets (list of strings): Direct quotes from the posts that support this problem.
- willingness_to_pay (list of strings): Any mentions of what people would pay.
- tam_analysis (string): Brief explanation of how you estimated the TAM.
- technical_complexity (integer 1-10): 1 = trivial, 10 = cutting-edge research.
- development_time (string): Estimated time to build an MVP (e.g. "2-3 months").
- team_size (string): Recommended team size (e.g. "1-2 developers").
- mvp_feasibility (string): Brief assessment of MVP feasibility.
- tech_stack (list of strings): Suggested technologies.
- ai_tools (list of strings): AI/ML tools that could help solve this.
- data_source (string): Always "reddit" for these posts.
- market_size (string): Human-readable market size (e.g. "$1.2B").
- problem_frequency (string): How often the problem occurs (e.g. "Daily", "Weekly").
- price_point (string): Suggested pricing for a solution.

Return ONLY a JSON array of problem objects. No markdown fences, no commentary, no \
preamble -- just the raw JSON array. Example: [{...}, {...}]
"""


def build_user_prompt(posts: list[dict]) -> str:
    """Build the user message containing the batch of posts to analyse."""
    lines = ["Here are the Reddit posts to analyse:\n"]
    for i, post in enumerate(posts, 1):
        lines.append(f"--- POST {i} ---")
        lines.append(f"Subreddit: r/{post.get('subreddit', 'unknown')}")
        lines.append(f"Title: {post.get('title', '(no title)')}")
        lines.append(f"Score: {post.get('score', 0)} | Comments: {post.get('num_comments', 0)}")
        lines.append(f"URL: {post.get('url', '')}")
        body = (post.get("selftext") or "").strip()
        if body:
            # Truncate very long bodies to keep within context limits
            if len(body) > 2000:
                body = body[:2000] + "... [truncated]"
            lines.append(f"Body:\n{body}")
        comments = post.get("top_comments", "")
        if comments:
            if len(comments) > 1500:
                comments = comments[:1500] + "... [truncated]"
            lines.append(f"Top Comments:\n{comments}")
        lines.append("")  # blank separator
    lines.append(
        "Analyse these posts and return a JSON array of structured problem objects. "
        "Group posts that describe the same underlying problem."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Claude API call
# ---------------------------------------------------------------------------

def call_claude(system: str, user_message: str) -> str:
    """Send a request to Claude Sonnet and return the text response."""
    import anthropic

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )
    # Extract the text from the first content block
    return response.content[0].text


# ---------------------------------------------------------------------------
# JSON parsing (robust)
# ---------------------------------------------------------------------------

def parse_json_response(raw: str) -> list[dict]:
    """
    Parse the JSON array from Claude's response.

    Handles:
    - Clean JSON arrays
    - Markdown code fences (```json ... ```)
    - Partial / trailing-comma JSON
    - Single object (wraps into a list)
    """
    text = raw.strip()

    # Strip markdown code fences if present
    fence_pattern = re.compile(r"```(?:json)?\s*\n?(.*?)\n?\s*```", re.DOTALL)
    match = fence_pattern.search(text)
    if match:
        text = match.group(1).strip()

    # Try direct parse first
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict):
            return [parsed]
    except json.JSONDecodeError:
        pass

    # Try to find JSON array in the text
    array_match = re.search(r"\[.*\]", text, re.DOTALL)
    if array_match:
        candidate = array_match.group(0)
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            # Try fixing trailing commas
            cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, list):
                    return parsed
            except json.JSONDecodeError:
                pass

    # Try to find a single JSON object
    obj_match = re.search(r"\{.*\}", text, re.DOTALL)
    if obj_match:
        candidate = obj_match.group(0)
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return [parsed]
        except json.JSONDecodeError:
            cleaned = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict):
                    return [parsed]
            except json.JSONDecodeError:
                pass

    raise ValueError(f"Could not parse JSON from Claude response. First 500 chars: {raw[:500]}")


# ---------------------------------------------------------------------------
# Validation and defaults
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = {"title", "problem", "description"}

DEFAULT_VALUES = {
    "country": None,
    "region": None,
    "industry": None,
    "ai_summary": None,
    "tags": [],
    "tam_value": None,
    "confidence_score": 50,
    "mention_count": 1,
    "estimated_cost": None,
    "no_code_feasible": False,
    "evidence_snippets": [],
    "willingness_to_pay": [],
    "tam_analysis": None,
    "technical_complexity": 5,
    "development_time": None,
    "team_size": None,
    "mvp_feasibility": None,
    "tech_stack": [],
    "ai_tools": [],
    "data_source": "reddit",
    "market_size": None,
    "problem_frequency": None,
    "price_point": None,
}


def validate_and_fill_defaults(problem: dict) -> dict | None:
    """
    Validate a problem dict has required fields and fill defaults for missing
    optional fields. Returns None if required fields are missing.
    """
    # Check required fields
    for field in REQUIRED_FIELDS:
        value = problem.get(field)
        if not value or (isinstance(value, str) and not value.strip()):
            print(f"  [SKIP] Problem missing required field '{field}': {problem.get('title', '???')}")
            return None

    # Fill defaults for missing optional fields
    for field, default in DEFAULT_VALUES.items():
        if field not in problem or problem[field] is None:
            problem[field] = default

    # Coerce no_code_feasible to int (SQLite stores as INTEGER)
    if isinstance(problem.get("no_code_feasible"), bool):
        problem["no_code_feasible"] = int(problem["no_code_feasible"])

    # Clamp confidence_score
    if problem.get("confidence_score") is not None:
        problem["confidence_score"] = max(0, min(100, int(problem["confidence_score"])))

    # Clamp technical_complexity
    if problem.get("technical_complexity") is not None:
        problem["technical_complexity"] = max(1, min(10, int(problem["technical_complexity"])))

    return problem


# ---------------------------------------------------------------------------
# Cost estimation
# ---------------------------------------------------------------------------

def estimate_cost(num_posts: int, batch_size: int) -> float:
    """
    Rough cost estimate for processing posts with Claude Sonnet.

    Assumptions (conservative):
    - ~1500 input tokens per post (title + body + comments)
    - ~800 output tokens per problem extracted
    - Claude Sonnet pricing: ~$3/M input, ~$15/M output tokens
    """
    num_batches = (num_posts + batch_size - 1) // batch_size
    input_tokens_per_batch = batch_size * 1500 + 500  # posts + system prompt
    output_tokens_per_batch = batch_size * 800

    total_input = num_batches * input_tokens_per_batch
    total_output = num_batches * output_tokens_per_batch

    cost_input = (total_input / 1_000_000) * 3.0
    cost_output = (total_output / 1_000_000) * 15.0

    return cost_input + cost_output


# ---------------------------------------------------------------------------
# Main processing pipeline
# ---------------------------------------------------------------------------

def process_posts(limit: int = 20, batch_size: int = 5, dry_run: bool = False) -> None:
    """
    Main pipeline: fetch unprocessed posts, batch them, send to Claude,
    parse results, validate, insert into DB, and mark posts as processed.
    """
    # Fetch unprocessed posts
    posts = fetch_unprocessed_posts(limit)
    if not posts:
        print("No unprocessed posts found. Nothing to do.")
        return

    print(f"Found {len(posts)} unprocessed post(s) to process.")

    # Cost estimate
    estimated = estimate_cost(len(posts), batch_size)
    print(f"Estimated API cost: ${estimated:.4f} (rough: ~$0.01-0.03 per post)")
    print()

    # Split into batches
    batches = []
    for i in range(0, len(posts), batch_size):
        batches.append(posts[i : i + batch_size])

    print(f"Processing in {len(batches)} batch(es) of up to {batch_size} posts each.")
    print("-" * 60)

    total_problems_inserted = 0
    total_posts_processed = 0

    for batch_idx, batch in enumerate(batches, 1):
        print(f"\n[Batch {batch_idx}/{len(batches)}] Processing {len(batch)} post(s)...")

        user_prompt = build_user_prompt(batch)

        if dry_run:
            print("\n--- DRY RUN: System Prompt ---")
            print(SYSTEM_PROMPT[:500] + "..." if len(SYSTEM_PROMPT) > 500 else SYSTEM_PROMPT)
            print("\n--- DRY RUN: User Prompt ---")
            print(user_prompt[:2000] + "..." if len(user_prompt) > 2000 else user_prompt)
            print("\n[DRY RUN] Skipping API call.")
            continue

        # Validate API key
        if not ANTHROPIC_API_KEY:
            print("[ERROR] ANTHROPIC_API_KEY is not set. Add it to your .env file.")
            sys.exit(1)

        # Call Claude
        try:
            print("  Calling Claude Sonnet...")
            raw_response = call_claude(SYSTEM_PROMPT, user_prompt)
            print(f"  Response received ({len(raw_response)} chars).")
        except Exception as e:
            print(f"  [ERROR] API call failed: {e}")
            print("  Skipping this batch.")
            continue

        # Parse JSON response
        try:
            problems = parse_json_response(raw_response)
            print(f"  Parsed {len(problems)} problem(s) from response.")
        except ValueError as e:
            print(f"  [ERROR] JSON parsing failed: {e}")
            print("  Skipping this batch.")
            continue

        # Validate and insert each problem
        batch_post_ids = [p["id"] for p in batch]
        batch_source_urls = [p.get("url", "") for p in batch if p.get("url")]
        batch_subreddits = list({p.get("subreddit", "") for p in batch if p.get("subreddit")})

        for problem in problems:
            # Attach source metadata
            if not problem.get("source_urls"):
                problem["source_urls"] = batch_source_urls
            if not problem.get("subreddit") and batch_subreddits:
                problem["subreddit"] = ", ".join(batch_subreddits)
            if not problem.get("data_source"):
                problem["data_source"] = "reddit"

            validated = validate_and_fill_defaults(problem)
            if validated is None:
                continue

            try:
                problem_id = insert_problem(validated)
                total_problems_inserted += 1
                print(f"  Inserted: {validated['title']} ({problem_id[:8]}...)")
            except Exception as e:
                print(f"  [ERROR] Failed to insert problem '{validated.get('title', '???')}': {e}")
                continue

        # Mark posts as processed
        mark_posts_processed(batch_post_ids)
        total_posts_processed += len(batch)
        print(f"  Marked {len(batch)} post(s) as processed.")

        # Rate limiting: wait between batches (skip after last batch)
        if batch_idx < len(batches):
            print("  Waiting 1 second (rate limiting)...")
            time.sleep(1)

    # Summary
    print("\n" + "=" * 60)
    print(f"Processing complete.")
    print(f"  Posts processed:    {total_posts_processed}")
    print(f"  Problems inserted:  {total_problems_inserted}")
    if dry_run:
        print("  (Dry run -- no API calls were made.)")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Main entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Process raw Reddit posts with Claude to extract structured startup problems."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of unprocessed posts to fetch (default: 20).",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=5,
        help="Number of posts to include in each API call (default: 5).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the prompt that would be sent but do not call the API.",
    )
    args = parser.parse_args()

    # Clamp batch size to sensible range
    batch_size = max(1, min(10, args.batch_size))

    process_posts(limit=args.limit, batch_size=batch_size, dry_run=args.dry_run)
