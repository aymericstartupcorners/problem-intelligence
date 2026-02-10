# 05 - Run the Full Pipeline

## Objective

Execute the complete Problem Intelligence pipeline end-to-end: scrape Reddit for problem signals, process them with Claude, and verify results in the dashboard.

## Required Inputs

- All environment setup completed (see `workflows/01_setup.md`)
- Reddit API credentials in `.env`
- Anthropic API key in `.env`
- Database initialized

## Full Pipeline Command

```bash
python tools/run_pipeline.py
```

This runs both steps sequentially and shows a summary at the end.

## Step-by-Step Breakdown

### Step 1: Scrape Reddit (est. 5-10 minutes)

The scraper fetches posts from targeted subreddits using problem-related search queries.

```bash
# Standalone
python tools/scrape_reddit.py --limit 10

# Via pipeline
python tools/run_pipeline.py --scrape-only --limit 10
```

**What happens:**
- Connects to Reddit API via PRAW
- Searches each subreddit for problem-related posts
- Stores raw posts in the `raw_posts` table
- Skips duplicates (based on Reddit post ID)

**Expected output:** 50-150 new raw posts depending on limit and subreddit activity.

### Step 2: Process with LLM (est. 2-5 minutes, costs ~$1-3)

Each raw post is analysed by Claude Sonnet to extract structured problem data.

```bash
# Standalone
python tools/process_with_llm.py

# Via pipeline (will prompt for cost confirmation)
python tools/run_pipeline.py --process-only

# Auto-confirm
python tools/run_pipeline.py --process-only --yes
```

**What happens:**
- Reads unprocessed posts from `raw_posts` (where `processed = 0`)
- Sends each post to Claude with a structured analysis prompt
- Parses the JSON response and inserts into the `problems` table
- Marks posts as `processed = 1`

**Cost:** Approximately $0.01-0.03 per post. The pipeline displays estimated cost and asks for confirmation before proceeding.

### Step 3: Verify in Dashboard

```bash
cd frontend && npm run dev
```

Open [http://localhost:3000](http://localhost:3000) and verify:
- New problems appear in the dashboard
- Confidence scores and TAM values look reasonable
- Industry and region classifications make sense
- Evidence snippets link back to real Reddit discussions

## Command Reference

| Command | Description | Cost |
|---------|-------------|------|
| `python tools/run_pipeline.py` | Full pipeline (scrape + process) | ~$1-3 |
| `python tools/run_pipeline.py --dry-run` | Scrape only, no LLM | Free |
| `python tools/run_pipeline.py --scrape-only` | Scrape only (alias) | Free |
| `python tools/run_pipeline.py --process-only` | Process existing raw posts | ~$1-3 |
| `python tools/run_pipeline.py --limit 5` | Limit posts per subreddit | Proportional |
| `python tools/run_pipeline.py --yes` | Skip cost confirmation | -- |
| `python tools/run_pipeline.py --limit 3 --yes` | Quick test, auto-confirm | ~$0.10 |
| `python tools/run_pipeline.py --dry-run --limit 3` | Quick scrape test | Free |

## Recommended First Run

For your very first run, use a small test to verify everything works:

```bash
# Step 1: Quick scrape test (free)
python tools/run_pipeline.py --dry-run --limit 3

# Step 2: Check raw posts were saved
python -c "
import sqlite3
conn = sqlite3.connect('data/problems.sqlite')
c = conn.cursor()
c.execute('SELECT COUNT(*) FROM raw_posts')
print(f'Raw posts: {c.fetchone()[0]}')
conn.close()
"

# Step 3: Process the small batch (~$0.10)
python tools/run_pipeline.py --process-only --yes

# Step 4: Verify in dashboard
cd frontend && npm run dev
```

## Scheduling (Automation)

To run the pipeline on a recurring schedule:

### Linux/macOS (cron)

```bash
# Run every Monday at 6am UTC
0 6 * * 1 cd /path/to/reddit_scrapper && python tools/run_pipeline.py --yes --limit 10 >> .tmp/pipeline.log 2>&1
```

### Windows (Task Scheduler)

1. Open Task Scheduler.
2. Create a new task with a trigger (e.g., weekly).
3. Set the action to run:
   - Program: `python`
   - Arguments: `tools/run_pipeline.py --yes --limit 10`
   - Start in: `C:\path\to\reddit_scrapper`

### Considerations for Scheduled Runs

| Consideration | Recommendation |
|---------------|----------------|
| Always use `--yes` | Unattended runs cannot prompt for confirmation |
| Set `--limit` explicitly | Avoid unexpectedly large runs |
| Log output | Redirect to `.tmp/pipeline.log` for debugging |
| Monitor costs | Check Anthropic dashboard for usage spikes |
| Database size | SQLite handles 100k+ rows fine; archive old data periodically |
| Stale data | Consider pruning problems older than 90 days |

## Typical Pipeline Output

```
============================================================
  Problem Intelligence Pipeline
  Started at: 2026-02-10 12:00:00 UTC
============================================================

============================================================
  STEP 1: Scraping Reddit (limit=10 posts/subreddit)
============================================================

  Scraped 87 new posts (total in DB: 87)

============================================================
  STEP 2: Processing with LLM
============================================================
  Posts to process : 87
  Estimated cost   : $1.74

  Proceed with LLM processing? [y/N] y

  Generated 62 new problems (total in DB: 62)

============================================================
  Pipeline Summary
============================================================
  Posts scraped       : 87
  Problems generated  : 62
  Estimated LLM cost  : $1.74
  Total time          : 7m 23s
  Database            : /path/to/data/problems.sqlite
============================================================
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Scraping returns 0 posts | Check Reddit credentials in `.env`; verify subreddits are accessible |
| LLM processing returns 0 problems | Check Anthropic API key; look for error messages in output |
| Pipeline hangs at confirmation | Use `--yes` flag to auto-confirm |
| Cost higher than expected | Reduce `--limit`; check how many unprocessed posts exist |
| Database locked errors | Ensure the frontend dev server is not writing to the DB simultaneously |
| Partial run (interrupted) | Safe to re-run; scraper skips duplicates, processor picks up unprocessed posts |
