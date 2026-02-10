# Problem Intelligence - Project Instructions

## Architecture
- Frontend: Next.js (App Router) + TypeScript in `frontend/`
- Backend: Python tools in `tools/` (WAT Framework)
- Database: SQLite at `data/problems.sqlite` (shared by both)
- API: Next.js route at `/api/business-ideas`
- Design reference: Original `index.html`, `style.css`, `app.js` files

## Running
- `cd frontend && npm run dev` — Start dashboard at localhost:3000
- `python tools/run_pipeline.py` — Run scrape + analysis pipeline
- `python tools/store_problems.py --seed` — Seed sample data

## File Structure
- `frontend/` — Next.js app (React components, API routes, hooks)
- `tools/` — Python scripts (scraper, LLM processor, DB tools)
- `workflows/` — Markdown SOPs for each operation
- `data/` — SQLite database (gitignored)
- `.tmp/` — Temporary intermediates (gitignored)

## Critical Rules
- The original HTML/CSS/JS files are the DESIGN REFERENCE — do not delete
- Python tools write to SQLite, Next.js reads from SQLite
- Confirm with user before running LLM processing (~$3/run)
- All secrets in .env files, never committed
- The existing CSS (globals.css) is a direct copy of the original style.css — maintain same class names
- Use existing tools before creating new ones (WAT framework principle)

## Key Commands
- `python tools/init_db.py` — Initialize database tables
- `python tools/store_problems.py --seed` — Seed sample data
- `python tools/scrape_reddit.py --limit 5` — Scrape Reddit (small test)
- `python tools/process_with_llm.py --limit 5` — Process raw posts with AI
- `python tools/run_pipeline.py` — Full pipeline
- `python tools/run_pipeline.py --dry-run` — Scrape only (no LLM cost)

## Dependencies
- Python: praw, anthropic, python-dotenv (see requirements.txt)
- Node.js: Next.js, better-sqlite3, recharts (see frontend/package.json)

## Environment Variables
- REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT — Reddit API
- ANTHROPIC_API_KEY — Claude API
- SQLITE_PATH — Database path (default: data/problems.sqlite)
