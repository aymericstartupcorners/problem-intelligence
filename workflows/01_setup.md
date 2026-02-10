# 01 - Environment Setup

## Objective

Set up the Problem Intelligence project from scratch so that all tools, the frontend dashboard, and the data pipeline are ready to run.

## Prerequisites

| Requirement    | Minimum Version | Check Command          |
|----------------|-----------------|------------------------|
| Python         | 3.10+           | `python --version`     |
| pip            | 22+             | `pip --version`        |
| Node.js        | 18+             | `node --version`       |
| npm            | 9+              | `npm --version`        |

## Steps

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs: `praw`, `anthropic`, `python-dotenv`, `flask`, `flask-cors`.

### 2. Register a Reddit API Application

1. Go to [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps).
2. Click **"Create another app..."** at the bottom.
3. Fill in the form:
   - **Name**: ProblemIntelligence (or any name)
   - **Type**: Select **script**
   - **Redirect URI**: `http://localhost:8080` (required but unused for script apps)
4. Click **Create app**.
5. Note down:
   - **Client ID** -- the string under the app name (e.g., `a1b2c3d4e5`)
   - **Client Secret** -- the value labeled "secret"

### 3. Get an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com/).
2. Navigate to **API Keys**.
3. Create a new key and copy it.
4. Keep in mind: LLM processing costs approximately $0.01-0.03 per post, or roughly $3 for a full pipeline run.

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in the values:

```env
# Reddit API
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=ProblemIntelligence/1.0

# LLM API
ANTHROPIC_API_KEY=sk-ant-...

# Database
SQLITE_PATH=data/problems.sqlite
```

Never commit `.env` to version control.

### 5. Initialize the Database

```bash
python tools/init_db.py
```

This creates the SQLite database at `data/problems.sqlite` with three tables:
- `problems` -- analysed business problems
- `raw_posts` -- scraped Reddit posts
- `scrape_runs` -- metadata for each scrape run

### 6. Seed Sample Data (Optional)

```bash
python tools/store_problems.py --seed
```

Inserts 15 realistic sample problems so you can develop and test the dashboard without running the full pipeline.

### 7. Install and Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at [http://localhost:3000](http://localhost:3000).

## Verification Checklist

- [ ] `python --version` shows 3.10+
- [ ] `node --version` shows 18+
- [ ] `.env` file exists with all values filled in
- [ ] `python tools/init_db.py` completes without errors
- [ ] `data/problems.sqlite` file exists
- [ ] `python tools/store_problems.py --seed` inserts sample data
- [ ] `cd frontend && npm run dev` starts the dashboard at localhost:3000

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'praw'` | Run `pip install -r requirements.txt` |
| `ModuleNotFoundError: No module named 'dotenv'` | Run `pip install python-dotenv` |
| Reddit 401 Unauthorized | Double-check `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` in `.env` |
| Anthropic 401 | Verify `ANTHROPIC_API_KEY` is correct and has available credits |
| `npm install` fails | Ensure Node.js 18+ is installed; delete `node_modules` and try again |
| SQLite "no such table" | Run `python tools/init_db.py` to create tables |
| Port 3000 in use | Kill the existing process or set a different port: `npm run dev -- -p 3001` |

## Expected Outputs

After completing setup:
- A working `.env` file with Reddit and Anthropic credentials
- A SQLite database with empty (or seeded) tables
- A running Next.js dashboard at localhost:3000
