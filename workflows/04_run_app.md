# 04 - Running the Dashboard

## Objective

Start the Problem Intelligence dashboard and understand how data flows from the database to the user interface.

## Required Inputs

- Node.js 18+ installed
- Frontend dependencies installed (`cd frontend && npm install`)
- SQLite database with data (seeded or from a pipeline run)

## Start the Dashboard

```bash
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

To use a different port:

```bash
npm run dev -- -p 3001
```

## What the Dashboard Shows

The dashboard is a Next.js (App Router) application that displays analysed business problems from the SQLite database.

### Main Views

| Section | Description |
|---------|-------------|
| **Problem Cards** | Each card shows a business problem with title, description, industry, region, confidence score, and TAM |
| **Filters** | Filter problems by industry, region, confidence level, and other criteria |
| **Statistics** | Summary metrics -- total problems found, average confidence, top industries |
| **Charts** | Visual breakdowns of problems by region, industry, TAM distribution (using Recharts) |

### Key Metrics Displayed

- **Confidence Score** -- How viable the problem is as a business opportunity (0-100)
- **TAM (Total Addressable Market)** -- Estimated market size in USD
- **Technical Complexity** -- How hard it is to build a solution (1-10)
- **No-Code Feasible** -- Whether a no-code/low-code MVP is possible
- **Development Time** -- Estimated time to build an MVP
- **Evidence Snippets** -- Direct quotes from Reddit users describing the problem

## Data Flow Architecture

```
SQLite Database (data/problems.sqlite)
        |
        v
Next.js API Route (/api/business-ideas)
        |
        v
React Components (frontend/src/)
        |
        v
Browser (localhost:3000)
```

### Step by Step

1. **Python tools** (scraper + LLM processor) write data to `data/problems.sqlite`.
2. **Next.js API route** at `/api/business-ideas` reads from the same SQLite file using `better-sqlite3`.
3. **React components** fetch data from the API route and render the dashboard.
4. The **original design** (`index.html`, `style.css`, `app.js` in the project root) serves as the visual reference. The Next.js app replicates this design using the same CSS class names.

### Key Files

| File | Purpose |
|------|---------|
| `frontend/src/app/api/business-ideas/route.ts` | API endpoint that queries SQLite |
| `frontend/src/app/page.tsx` | Main dashboard page component |
| `frontend/src/app/globals.css` | Styles (based on the original `style.css`) |
| `data/problems.sqlite` | Shared SQLite database |

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Page shows no data | Database is empty | Run `python tools/store_problems.py --seed` to seed sample data |
| "Cannot find module 'better-sqlite3'" | Dependencies not installed | Run `cd frontend && npm install` |
| Port 3000 already in use | Another process on that port | Kill it or use `npm run dev -- -p 3001` |
| API returns 500 error | Database file missing or path wrong | Check `SQLITE_PATH` in `.env`; run `python tools/init_db.py` |
| Styles look different from reference | CSS changes | Compare `frontend/src/app/globals.css` with the original `style.css` |
| Native module error (better-sqlite3) | Node.js version mismatch | Delete `node_modules`, ensure Node 18+, run `npm install` again |

## Production Build

For a production-optimized build:

```bash
cd frontend
npm run build
npm start
```

This creates an optimized production build and serves it on port 3000.

## Development Notes

- The dashboard reads from SQLite in **read-only** mode. It never writes to the database.
- Hot reload is active in dev mode -- changes to React components are reflected instantly.
- The API route uses `better-sqlite3` for synchronous, fast SQLite access (ideal for Next.js server components).
- The original `index.html`, `style.css`, and `app.js` files in the project root are the **design reference** and must not be deleted.
