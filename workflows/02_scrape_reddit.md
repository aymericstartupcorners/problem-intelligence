# 02 - Scrape Reddit

## Objective

Scrape Reddit posts from targeted subreddits to find people describing real-world problems that could become business opportunities. Store raw posts in the SQLite database for later LLM analysis.

## Required Inputs

- Reddit API credentials configured in `.env` (`REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT`)
- Initialized database (`python tools/init_db.py`)

## Tool

```
tools/scrape_reddit.py
```

## Usage

```bash
# Default: scrape 10 posts per subreddit
python tools/scrape_reddit.py

# Custom limit
python tools/scrape_reddit.py --limit 25

# Small test run
python tools/scrape_reddit.py --limit 3
```

Or via the pipeline orchestrator:

```bash
python tools/run_pipeline.py --scrape-only --limit 10
```

## Target Subreddits

The scraper searches the following subreddits for problem-related discussions:

| Subreddit | Focus Area |
|-----------|------------|
| r/smallbusiness | Small business pain points |
| r/startups | Startup ideas and unmet needs |
| r/SaaS | SaaS product gaps |
| r/Entrepreneur | Business problems and opportunities |
| r/freelance | Freelancer tooling gaps |
| r/digitalnomad | Remote work challenges |
| r/cscareerquestions | Developer and career pain points |
| r/sysadmin | IT infrastructure problems |
| r/webdev | Web development tooling needs |
| r/UserExperience | UX/UI pain points |

## Search Queries

The scraper typically uses queries like:
- "need a tool"
- "wish there was"
- "frustrated with"
- "looking for a solution"
- "anyone else have this problem"
- "I would pay for"

These surface posts where users describe unmet needs with potential willingness to pay.

## How to Customize

### Adding Subreddits

Edit the subreddit list in `tools/scrape_reddit.py`. When adding new subreddits:
- Prefer subreddits with 10k+ subscribers for meaningful signal
- Focus on communities where people discuss professional problems
- Avoid meme-heavy or entertainment subreddits

### Adjusting the Limit

The `--limit` flag controls posts per subreddit. Guidelines:
- `--limit 3-5` -- quick test run (~1 min)
- `--limit 10` -- standard run (~3-5 min)
- `--limit 25` -- thorough run (~10-15 min)
- `--limit 50+` -- comprehensive run (~20-30 min), watch for rate limits

## Rate Limiting

Reddit's API allows 60 requests per minute for OAuth-authenticated script apps.

| Consideration | Details |
|---------------|---------|
| Rate limit | 60 requests/min (PRAW handles this automatically) |
| Backoff | PRAW sleeps automatically when approaching limits |
| Recommended pace | ~10 posts/subreddit is safe and fast |
| Large runs | For 50+ posts/subreddit, expect occasional pauses |
| Banned/private subreddits | The scraper should skip and log a warning |

If you see `429 Too Many Requests` errors, reduce the limit or add a delay between subreddits.

## Expected Output

Each scraped post is stored in the `raw_posts` table with:

| Field | Description |
|-------|-------------|
| `id` | Reddit post ID (unique) |
| `subreddit` | Source subreddit name |
| `title` | Post title |
| `selftext` | Post body text |
| `author` | Reddit username |
| `score` | Net upvotes |
| `num_comments` | Comment count |
| `created_utc` | Post creation timestamp |
| `url` | Reddit permalink |
| `top_comments` | JSON array of top comments (for context) |
| `scraped_at` | When we scraped it |
| `processed` | 0 = not yet processed by LLM, 1 = processed |

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `prawcore.exceptions.ResponseException: 401` | Invalid Reddit credentials | Check `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` in `.env` |
| `prawcore.exceptions.ResponseException: 403` | App not approved or wrong type | Ensure the Reddit app type is "script" |
| Empty results | Subreddit is private or banned | Check subreddit accessibility in a browser |
| Very few results | Search queries too specific | Broaden search terms in the scraper config |
| `sqlite3.OperationalError: no such table` | Database not initialized | Run `python tools/init_db.py` first |
| Timeout errors | Reddit API slowdown | Retry after a few minutes; reduce `--limit` |

## Edge Cases

- **Duplicate posts**: The scraper uses Reddit post IDs as primary keys; duplicates are skipped via `INSERT OR IGNORE`.
- **Deleted posts**: May appear with `[deleted]` or `[removed]` body text. The LLM processor handles these gracefully.
- **Very long posts**: Stored as-is. The LLM processor truncates if needed before sending to the API.
- **Non-English posts**: Some subreddits have mixed-language content. The LLM handles multi-language posts but results are best for English.
