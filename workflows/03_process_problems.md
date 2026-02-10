# 03 - Process Problems with LLM

## Objective

Analyse raw Reddit posts using Claude Sonnet to extract structured business problems, market sizing, feasibility assessments, and actionable insights. Store the results in the `problems` table.

## Required Inputs

- Anthropic API key configured in `.env` (`ANTHROPIC_API_KEY`)
- Raw posts in the database (from the scraping step)
- Initialized database (`python tools/init_db.py`)

## Tool

```
tools/process_with_llm.py
```

## Usage

```bash
# Process all unprocessed raw posts
python tools/process_with_llm.py

# Process a limited batch
python tools/process_with_llm.py --limit 5
```

Or via the pipeline orchestrator:

```bash
python tools/run_pipeline.py --process-only
python tools/run_pipeline.py --process-only --yes   # skip cost confirmation
```

## How It Works

1. **Query** the `raw_posts` table for rows where `processed = 0`.
2. **Build a prompt** for each post that includes the title, body text, top comments, and subreddit context.
3. **Send to Claude Sonnet** (claude-sonnet-4-20250514 or similar) with a structured prompt requesting:
   - Problem title and description
   - Industry classification
   - Geographic region
   - Market sizing (TAM analysis)
   - Confidence score (0-100)
   - Technical feasibility assessment
   - Willingness-to-pay signals
   - Evidence snippets from the original post
4. **Parse the structured response** (JSON) and insert into the `problems` table.
5. **Mark the raw post** as `processed = 1`.

## Cost Estimates

| Scenario | Posts | Estimated Cost | Time |
|----------|-------|---------------|------|
| Small test | 5 posts | $0.05-0.15 | ~30s |
| Standard run | 50 posts | $0.50-1.50 | ~2-3 min |
| Full pipeline | 100-150 posts | $1.00-4.50 | ~5-10 min |
| Large run | 300+ posts | $3.00-9.00 | ~15-20 min |

Cost breakdown per post (approximate, using Claude Sonnet):
- Input tokens: ~1,000-3,000 tokens per post (~$0.003-0.009)
- Output tokens: ~500-1,500 tokens per response (~$0.005-0.015)
- **Total per post: ~$0.01-0.03**

The pipeline orchestrator (`run_pipeline.py`) shows estimated cost and asks for confirmation before proceeding (unless `--yes` is passed).

## Doing a Dry Run

To scrape posts without incurring LLM costs:

```bash
# Scrape only, no LLM processing
python tools/run_pipeline.py --dry-run

# Same thing
python tools/run_pipeline.py --scrape-only
```

You can then review the raw posts in the database before deciding to process them.

## Reprocessing Failed Posts

If some posts fail during processing (API errors, malformed responses, etc.):

1. **Check for unprocessed posts:**
   ```bash
   python -c "
   import sqlite3
   conn = sqlite3.connect('data/problems.sqlite')
   c = conn.cursor()
   c.execute('SELECT COUNT(*) FROM raw_posts WHERE processed = 0')
   print(f'Unprocessed posts: {c.fetchone()[0]}')
   conn.close()
   "
   ```

2. **Re-run the processor** -- it automatically picks up any posts where `processed = 0`:
   ```bash
   python tools/process_with_llm.py
   ```

3. **Force reprocess specific posts** -- reset the processed flag:
   ```bash
   python -c "
   import sqlite3
   conn = sqlite3.connect('data/problems.sqlite')
   conn.execute('UPDATE raw_posts SET processed = 0 WHERE id = \"TARGET_POST_ID\"')
   conn.commit()
   conn.close()
   "
   ```

## Quality Control

### Confidence Score Interpretation

| Range | Meaning |
|-------|---------|
| 80-100 | High confidence -- clear problem with evidence of willingness to pay |
| 60-79 | Moderate -- real problem but weaker commercial signals |
| 40-59 | Low -- vague complaints, may not be a viable business |
| 0-39 | Very low -- likely noise, rants, or already-solved problems |

### Validation Checks

The LLM processor validates each response for:
- Required fields are present (title, problem, industry, region)
- Confidence score is within 0-100
- TAM value is a positive number
- Technical complexity is within 1-10
- JSON structure is well-formed

Posts that fail validation are logged and left as `processed = 0` for retry.

### Common Quality Issues

| Issue | Cause | Mitigation |
|-------|-------|------------|
| Generic/vague problems | Post had little content | Top comments provide additional context |
| Duplicate problems | Similar posts from same subreddit | Deduplication by problem similarity (future improvement) |
| Unrealistic TAM | LLM hallucinated market size | Cross-reference with confidence score; filter low-confidence |
| Wrong industry | Ambiguous post content | Subreddit context helps; manual review for edge cases |

## Expected Outputs

Each processed problem is stored in the `problems` table with 30+ fields. Key fields:

| Field | Description |
|-------|-------------|
| `title` | Short, descriptive problem title |
| `problem` | One-sentence problem statement |
| `description` | Detailed problem description |
| `industry` | Industry category |
| `region` | Geographic region |
| `confidence_score` | 0-100 quality/viability score |
| `tam_value` | Total addressable market in USD |
| `evidence_snippets` | Direct quotes from the Reddit post |
| `willingness_to_pay` | Pricing signals from users |
| `technical_complexity` | 1-10 build difficulty score |
| `development_time` | Estimated time to MVP |
| `no_code_feasible` | Whether a no-code MVP is possible (0/1) |

## Edge Cases

- **API rate limits**: Anthropic has rate limits based on your plan tier. The processor should include retry logic with exponential backoff.
- **Malformed JSON responses**: If Claude returns invalid JSON, the post is skipped and left for retry.
- **Very short posts**: Posts with fewer than 50 characters of content may not yield useful analysis. The processor can skip these.
- **Cost spikes**: If you accidentally run on a huge batch, use `Ctrl+C` to interrupt. Already-processed posts are saved; you can resume later.
