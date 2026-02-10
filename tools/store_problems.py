"""
store_problems.py - Insert and query problems in the SQLite database.

Provides helper functions for inserting analysed problems, querying counts,
and seeding the database with realistic sample data for development.

Usage:
    python tools/store_problems.py           # prints current problem count
    python tools/store_problems.py --seed    # inserts sample data
"""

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

SQLITE_PATH = os.getenv("SQLITE_PATH", "data/problems.sqlite")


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


def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


def _json_dump(value) -> str | None:
    """Serialize a Python list/dict to a JSON string, or return None."""
    if value is None:
        return None
    return json.dumps(value)


# ---------------------------------------------------------------------------
# CRUD operations
# ---------------------------------------------------------------------------

def insert_problem(problem_dict: dict) -> str:
    """
    Insert a single problem into the database.

    * Generates a UUID if ``id`` is not present.
    * Sets ``created_at`` and ``updated_at`` to now (UTC) if not provided.
    * Serializes any list/dict fields to JSON strings automatically.

    Returns the UUID of the inserted row.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Defaults
    problem_id = problem_dict.get("id", str(uuid.uuid4()))
    now = _now_iso()

    # Fields that store JSON arrays
    json_fields = {
        "tags", "evidence_snippets", "willingness_to_pay",
        "tech_stack", "ai_tools", "source_urls",
    }

    row = {
        "id": problem_id,
        "title": problem_dict.get("title"),
        "problem": problem_dict.get("problem"),
        "description": problem_dict.get("description"),
        "country": problem_dict.get("country"),
        "region": problem_dict.get("region"),
        "industry": problem_dict.get("industry"),
        "ai_summary": problem_dict.get("ai_summary"),
        "tags": _json_dump(problem_dict.get("tags")),
        "tam_value": problem_dict.get("tam_value"),
        "confidence_score": problem_dict.get("confidence_score"),
        "mention_count": problem_dict.get("mention_count", 0),
        "estimated_cost": problem_dict.get("estimated_cost"),
        "no_code_feasible": problem_dict.get("no_code_feasible", 0),
        "evidence_snippets": _json_dump(problem_dict.get("evidence_snippets")),
        "willingness_to_pay": _json_dump(problem_dict.get("willingness_to_pay")),
        "tam_analysis": problem_dict.get("tam_analysis"),
        "technical_complexity": problem_dict.get("technical_complexity"),
        "development_time": problem_dict.get("development_time"),
        "team_size": problem_dict.get("team_size"),
        "mvp_feasibility": problem_dict.get("mvp_feasibility"),
        "tech_stack": _json_dump(problem_dict.get("tech_stack")),
        "ai_tools": _json_dump(problem_dict.get("ai_tools")),
        "data_source": problem_dict.get("data_source"),
        "market_size": problem_dict.get("market_size"),
        "problem_frequency": problem_dict.get("problem_frequency"),
        "price_point": problem_dict.get("price_point"),
        "source_urls": _json_dump(problem_dict.get("source_urls")),
        "subreddit": problem_dict.get("subreddit"),
        "created_at": problem_dict.get("created_at", now),
        "updated_at": problem_dict.get("updated_at", now),
        "processing_status": problem_dict.get("processing_status", "complete"),
    }

    columns = ", ".join(row.keys())
    placeholders = ", ".join(["?"] * len(row))

    cursor.execute(
        f"INSERT OR REPLACE INTO problems ({columns}) VALUES ({placeholders})",
        list(row.values()),
    )
    conn.commit()
    conn.close()

    return problem_id


def get_problem_count() -> int:
    """Return the total number of problems in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) AS cnt FROM problems")
    count = cursor.fetchone()["cnt"]
    conn.close()
    return count


# ---------------------------------------------------------------------------
# Sample data
# ---------------------------------------------------------------------------

SAMPLE_PROBLEMS = [
    {
        "title": "Cross-Border Freelancer Tax Compliance",
        "problem": "Freelancers working across borders struggle to understand and comply with multiple tax jurisdictions simultaneously.",
        "description": "Digital nomads and remote freelancers earning income in multiple countries face a maze of tax obligations. They need to track where they were physically located when earning, which treaties apply, and how to file in each jurisdiction without double taxation.",
        "country": "Global",
        "region": "Global",
        "industry": "FinTech",
        "ai_summary": "Freelancers working internationally face extreme complexity in tax compliance across multiple jurisdictions. Existing tools like TurboTax don't handle multi-country scenarios. Strong willingness to pay $30-80/month for an automated solution.",
        "tags": ["tax", "freelancer", "compliance", "international", "fintech"],
        "tam_value": 4200000000,
        "confidence_score": 87,
        "mention_count": 342,
        "estimated_cost": 45000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "I spent $3k on accountants last year just to figure out my US/Portugal tax situation - u/nomad_dev",
            "Every freelancer I know just guesses on their taxes when working abroad - u/remote_cfo",
            "There is literally no tool that handles freelancer taxes across 3+ countries - u/tax_confused"
        ],
        "willingness_to_pay": ["$30-50/month for basic", "$80-120/month for premium with accountant review"],
        "tam_analysis": "59M freelancers globally, ~12% work cross-border. Average spend on tax compliance ~$600/year. TAM = 7.08M * $600 = $4.2B.",
        "technical_complexity": 8,
        "development_time": "6-9 months",
        "team_size": "3-5 developers + tax domain expert",
        "mvp_feasibility": "Feasible for 2-3 country pairs initially (e.g., US-UK, US-Portugal, US-Germany)",
        "tech_stack": ["Python", "React", "PostgreSQL", "Stripe", "Plaid API"],
        "ai_tools": ["Claude API for tax regulation parsing", "GPT-4 for document extraction"],
        "data_source": "reddit",
        "market_size": "$4.2B",
        "problem_frequency": "Annual (tax season) with monthly tracking needs",
        "price_point": "$30-80/month",
        "source_urls": ["https://reddit.com/r/freelance/abc123", "https://reddit.com/r/digitalnomad/def456"],
        "subreddit": "r/freelance",
    },
    {
        "title": "Rural Food Delivery Aggregation",
        "problem": "Small towns and rural areas are underserved by food delivery platforms, leaving local restaurants without online ordering.",
        "description": "While DoorDash and UberEats dominate metro areas, rural communities with populations under 25,000 are largely ignored. Local restaurants lose potential revenue and residents have no convenient delivery option.",
        "country": "USA",
        "region": "North America",
        "industry": "Food & Beverage",
        "ai_summary": "Rural areas with 5k-25k population are systematically ignored by major delivery platforms. Restaurant owners report 20-30% potential revenue loss. Community-driven delivery cooperatives show promise.",
        "tags": ["food-delivery", "rural", "logistics", "marketplace", "local-business"],
        "tam_value": 1800000000,
        "confidence_score": 74,
        "mention_count": 187,
        "estimated_cost": 35000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "Our town of 12k people has zero delivery options. I'd literally pay $5 extra per order - u/rural_foodie",
            "I run a pizza shop in a small town and lose so much business because we can't do delivery efficiently - u/smalltown_chef",
            "We tried building a community delivery co-op and it worked surprisingly well - u/cooperative_dev"
        ],
        "willingness_to_pay": ["$3-5 delivery fee per order", "Restaurants willing to pay 15-20% commission (lower than DoorDash's 30%)"],
        "tam_analysis": "~60M Americans live in rural areas. Average food delivery spend in metro areas is $120/month. Even at 25% penetration and 50% spend level, TAM = 60M * 0.25 * $60 * 12 = $1.8B.",
        "technical_complexity": 5,
        "development_time": "3-4 months",
        "team_size": "2-3 developers",
        "mvp_feasibility": "Highly feasible - can start with a single county and basic order/dispatch flow",
        "tech_stack": ["Next.js", "Supabase", "Stripe", "Google Maps API", "Twilio"],
        "ai_tools": ["ChatGPT for menu digitization", "Claude for customer support automation"],
        "data_source": "reddit",
        "market_size": "$1.8B",
        "problem_frequency": "Daily",
        "price_point": "$3-5 delivery fee + 15-20% restaurant commission",
        "source_urls": ["https://reddit.com/r/smallbusiness/ghi789", "https://reddit.com/r/rural/jkl012"],
        "subreddit": "r/smallbusiness",
    },
    {
        "title": "Small Clinic Patient Scheduling Chaos",
        "problem": "Small clinics in India use manual scheduling (paper/WhatsApp) leading to no-shows, overbooking, and lost revenue.",
        "description": "Independent doctors and small clinics in India (1-5 doctors) lack affordable scheduling software. They rely on WhatsApp messages and paper registers, causing 25-40% no-show rates and constant scheduling conflicts.",
        "country": "India",
        "region": "South Asia",
        "industry": "Healthcare",
        "ai_summary": "Small clinics in India with 1-5 doctors face 25-40% no-show rates due to manual scheduling via WhatsApp. Existing solutions like Practo are too expensive or complex. A WhatsApp-native scheduling bot at Rs 500-1500/month has strong demand.",
        "tags": ["healthcare", "scheduling", "india", "whatsapp", "clinic-management"],
        "tam_value": 890000000,
        "confidence_score": 81,
        "mention_count": 156,
        "estimated_cost": 20000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "I run a clinic in Pune and we lose 3-4 hours/week just managing appointments on WhatsApp - u/dr_pune",
            "Practo charges too much for a solo practitioner. I just need something that sends reminders - u/independent_doc",
            "Built a simple WhatsApp bot for my father's clinic. No-shows dropped from 35% to 12% - u/clinic_dev"
        ],
        "willingness_to_pay": ["Rs 500-1500/month ($6-18) for solo practitioners", "Rs 3000-5000/month ($36-60) for multi-doctor clinics"],
        "tam_analysis": "~1.5M small clinics in India. At Rs 1000/month average and 50% addressable market: 750K * $12 * 12 = $108M in India alone. Expanding to SEA and Africa: $890M.",
        "technical_complexity": 4,
        "development_time": "2-3 months",
        "team_size": "1-2 developers",
        "mvp_feasibility": "Very feasible - WhatsApp Business API + simple scheduling logic",
        "tech_stack": ["Node.js", "WhatsApp Business API", "MongoDB", "Razorpay"],
        "ai_tools": ["Claude for natural language appointment parsing from WhatsApp messages"],
        "data_source": "reddit",
        "market_size": "$890M",
        "problem_frequency": "Daily",
        "price_point": "$6-60/month depending on clinic size",
        "source_urls": ["https://reddit.com/r/india/mno345", "https://reddit.com/r/HealthIT/pqr678"],
        "subreddit": "r/india",
    },
    {
        "title": "Micro-SaaS Billing for Solo Freelancers",
        "problem": "European freelancers need simple invoicing that handles VAT/MOSS compliance across EU member states.",
        "description": "Solo freelancers selling digital services across the EU need to charge the correct VAT rate for each customer's country, file MOSS/OSS returns, and generate compliant invoices. Current tools are either too complex (enterprise) or too simple (no VAT logic).",
        "country": "EU",
        "region": "Europe",
        "industry": "SaaS",
        "ai_summary": "EU freelancers selling digital services struggle with VAT/OSS compliance across 27 member states. Need for a simple invoicing tool that auto-calculates VAT, generates compliant invoices, and prepares OSS filings. Willing to pay EUR 15-40/month.",
        "tags": ["invoicing", "vat", "europe", "freelancer", "saas", "compliance"],
        "tam_value": 520000000,
        "confidence_score": 78,
        "mention_count": 98,
        "estimated_cost": 25000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "I literally cannot figure out if I should charge 19% or 21% VAT for a client in Belgium vs Germany - u/eu_freelancer",
            "Every invoicing app I try either doesn't support OSS or costs EUR 50+/month - u/solopreneur_de",
            "I got fined because my invoices didn't have the right VAT numbers. This shouldn't be this hard - u/invoice_pain"
        ],
        "willingness_to_pay": ["EUR 15-25/month for solo", "EUR 30-50/month for small teams"],
        "tam_analysis": "~10M freelancers in the EU, ~30% sell cross-border digital services. At EUR 20/month average: 3M * EUR 20 * 12 = EUR 720M (~$520M at a discounted addressable rate).",
        "technical_complexity": 6,
        "development_time": "4-5 months",
        "team_size": "2-3 developers",
        "mvp_feasibility": "Feasible starting with top 5 EU markets (DE, FR, NL, ES, IT)",
        "tech_stack": ["React", "Node.js", "PostgreSQL", "Stripe Billing", "VIES API"],
        "ai_tools": ["Claude for invoice data extraction", "GPT-4 for multilingual invoice generation"],
        "data_source": "reddit",
        "market_size": "$520M",
        "problem_frequency": "Weekly to monthly",
        "price_point": "EUR 15-50/month",
        "source_urls": ["https://reddit.com/r/SaaS/stu901", "https://reddit.com/r/eupersonalfinance/vwx234"],
        "subreddit": "r/SaaS",
    },
    {
        "title": "Construction Site Safety Monitoring",
        "problem": "Construction sites in the Middle East lack affordable real-time safety monitoring, leading to high accident rates and regulatory fines.",
        "description": "Mid-size construction companies in the Gulf states face strict safety regulations but can't afford enterprise safety monitoring systems. Manual inspections miss violations and workers frequently bypass safety protocols in extreme heat conditions.",
        "country": "UAE",
        "region": "Middle East",
        "industry": "Real Estate",
        "ai_summary": "Mid-size construction firms in the Gulf region face $50k-200k annual fines for safety violations. Computer vision-based monitoring using existing CCTV cameras can detect PPE violations, heat stress risks, and restricted zone breaches at 80% lower cost than enterprise solutions.",
        "tags": ["construction", "safety", "computer-vision", "iot", "middle-east", "compliance"],
        "tam_value": 3100000000,
        "confidence_score": 72,
        "mention_count": 89,
        "estimated_cost": 60000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "We got fined AED 200k last quarter for safety violations that happened during the night shift - u/gulf_builder",
            "Enterprise safety AI costs $10k/month per site. We have 8 sites. That's insane - u/construction_pm",
            "I've seen workers remove helmets the second the inspector leaves. We need automated monitoring - u/safety_first_me"
        ],
        "willingness_to_pay": ["$500-1500/month per site", "$3000-5000/month for multi-site dashboard"],
        "tam_analysis": "~450K active construction sites in the Middle East. At $500/month average subscription: 450K * 0.15 penetration * $500 * 12 = $4.05B. Discounted to $3.1B for market realities.",
        "technical_complexity": 8,
        "development_time": "6-8 months",
        "team_size": "4-6 developers + ML engineer",
        "mvp_feasibility": "Feasible with pre-trained models for PPE detection on existing CCTV feeds",
        "tech_stack": ["Python", "YOLOv8", "FastAPI", "React", "AWS", "RTSP streaming"],
        "ai_tools": ["Custom fine-tuned YOLO for PPE detection", "Claude for incident report generation"],
        "data_source": "reddit",
        "market_size": "$3.1B",
        "problem_frequency": "Continuous (real-time monitoring)",
        "price_point": "$500-5000/month per site",
        "source_urls": ["https://reddit.com/r/construction/yza567", "https://reddit.com/r/dubai/bcd890"],
        "subreddit": "r/construction",
    },
    {
        "title": "AI-Powered Resume Tailoring for Non-Native English Speakers",
        "problem": "Job seekers in non-English-speaking countries struggle to tailor resumes to Western job market standards and ATS systems.",
        "description": "Professionals in Latin America, Eastern Europe, and Asia applying to remote positions at Western companies face systematic rejection because their resumes don't match ATS formatting, cultural expectations, or Western professional language conventions.",
        "country": "Brazil",
        "region": "Latin America",
        "industry": "HR Tech",
        "ai_summary": "Non-native English speakers applying to remote Western jobs face 70-80% ATS rejection rates due to formatting and language issues. A tool that adapts resumes to Western standards while preserving authentic experience descriptions could capture significant demand at $10-30/use.",
        "tags": ["resume", "ai", "international-hiring", "ats", "localization", "hr-tech"],
        "tam_value": 670000000,
        "confidence_score": 69,
        "mention_count": 214,
        "estimated_cost": 15000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "I've applied to 200+ remote US jobs from Brazil. My skills are solid but I never hear back - u/dev_sp",
            "Switched to a US-formatted resume and suddenly got 5x more callbacks - u/remote_latam",
            "ATS systems flag non-standard date formats, address formats, and even degree names from foreign universities - u/hr_insider"
        ],
        "willingness_to_pay": ["$10-15 per resume tailoring", "$25-30/month for unlimited tailoring"],
        "tam_analysis": "~50M professionals in developing countries actively seeking remote Western jobs. At $15 average per use, 2 uses/year: 50M * 0.1 conversion * $30 = $150M/year growing to $670M with expansion.",
        "technical_complexity": 5,
        "development_time": "2-3 months",
        "team_size": "1-2 developers",
        "mvp_feasibility": "Highly feasible - LLM-powered with resume parsing libraries",
        "tech_stack": ["Next.js", "Python", "Claude API", "Supabase", "Stripe"],
        "ai_tools": ["Claude for resume rewriting", "GPT-4 for ATS optimization scoring"],
        "data_source": "reddit",
        "market_size": "$670M",
        "problem_frequency": "Weekly during job search",
        "price_point": "$10-30 per use or monthly subscription",
        "source_urls": ["https://reddit.com/r/remotework/efg123", "https://reddit.com/r/cscareerquestions/hij456"],
        "subreddit": "r/cscareerquestions",
    },
    {
        "title": "Pet Health Tracking and Vet Communication",
        "problem": "Pet owners lack a centralized way to track pet health records, medication schedules, and communicate with vets between visits.",
        "description": "Pet owners juggle paper records from different vets, forget medication schedules, and can't easily share symptoms or photos with their vet between visits. Vets waste time gathering history at each visit.",
        "country": "USA",
        "region": "North America",
        "industry": "Pet Tech",
        "ai_summary": "Pet owners in the US spend $136B/year on pets but lack a unified health record system. 67% forget medication schedules and 45% can't easily share info between vets. A simple pet health passport app with vet messaging has strong demand.",
        "tags": ["pet-health", "veterinary", "health-records", "mobile-app", "consumer"],
        "tam_value": 2400000000,
        "confidence_score": 76,
        "mention_count": 267,
        "estimated_cost": 40000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "Switched vets and they had zero history on my dog. Had to remember 3 years of vaccines from memory - u/dog_parent_99",
            "My cat is on 3 medications and I literally use sticky notes to track the schedule - u/cat_chaos",
            "As a vet, I wish owners could just share a health timeline instead of trying to remember when symptoms started - u/vet_life_2024"
        ],
        "willingness_to_pay": ["$5-10/month per pet", "$15-20/month family plan (multiple pets)"],
        "tam_analysis": "67M US households own pets. At $8/month average and 30% addressable: 67M * 0.3 * $8 * 12 = $2.4B.",
        "technical_complexity": 6,
        "development_time": "4-5 months",
        "team_size": "2-3 developers",
        "mvp_feasibility": "Feasible - start with health record storage and medication reminders",
        "tech_stack": ["React Native", "Node.js", "PostgreSQL", "Firebase Cloud Messaging", "AWS S3"],
        "ai_tools": ["Claude for symptom analysis from photos", "GPT-4 for medication interaction checking"],
        "data_source": "reddit",
        "market_size": "$2.4B",
        "problem_frequency": "Daily (medication tracking) to monthly (vet visits)",
        "price_point": "$5-20/month",
        "source_urls": ["https://reddit.com/r/pets/klm789", "https://reddit.com/r/veterinary/nop012"],
        "subreddit": "r/pets",
    },
    {
        "title": "Landlord Maintenance Request Management",
        "problem": "Small landlords (1-10 units) lack affordable tools to manage maintenance requests, track repairs, and communicate with tenants.",
        "description": "Independent landlords managing a handful of rental units receive maintenance requests via text, email, phone, and in-person. They lose track of requests, can't easily coordinate with contractors, and have no documentation trail for legal protection.",
        "country": "Canada",
        "region": "North America",
        "industry": "PropTech",
        "ai_summary": "Small landlords managing 1-10 units spend 5-10 hours/week on maintenance coordination across fragmented channels. A simple request portal with contractor dispatch and photo documentation would save time and provide legal protection. Strong demand at $10-25/unit/month.",
        "tags": ["property-management", "landlord", "maintenance", "tenant-communication", "proptech"],
        "tam_value": 1100000000,
        "confidence_score": 83,
        "mention_count": 178,
        "estimated_cost": 30000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "I manage 6 units and get texts at 2am about leaky faucets. Need a proper system but Buildium costs too much - u/landlord_6units",
            "Lost a dispute with a tenant because I had no documentation of the repair timeline - u/ll_legal",
            "Spent $200/month on property management software that's built for 500-unit complexes. Total overkill - u/small_landlord_ca"
        ],
        "willingness_to_pay": ["$10-15/unit/month for basic", "$20-30/unit/month for contractor coordination"],
        "tam_analysis": "~11M small landlords in North America, average 4 units. At $15/unit/month: 11M * 4 * $15 * 12 * 0.15 penetration = $1.1B.",
        "technical_complexity": 4,
        "development_time": "3-4 months",
        "team_size": "2 developers",
        "mvp_feasibility": "Very feasible - tenant portal + landlord dashboard + photo uploads",
        "tech_stack": ["Next.js", "Supabase", "Twilio", "Stripe", "Cloudinary"],
        "ai_tools": ["Claude for categorizing and prioritizing maintenance requests", "GPT-4 for cost estimation from photos"],
        "data_source": "reddit",
        "market_size": "$1.1B",
        "problem_frequency": "Weekly",
        "price_point": "$10-30/unit/month",
        "source_urls": ["https://reddit.com/r/landlord/qrs345", "https://reddit.com/r/realestateinvesting/tuv678"],
        "subreddit": "r/landlord",
    },
    {
        "title": "Niche E-commerce Return Fraud Detection",
        "problem": "Small and mid-size e-commerce stores lose 5-10% of revenue to return fraud and abuse but can't afford enterprise fraud tools.",
        "description": "Shopify and WooCommerce merchants face serial returners, wardrobing, empty box returns, and receipt fraud. Enterprise tools like Signifyd cost thousands monthly. SMB merchants need affordable pattern detection.",
        "country": "USA",
        "region": "North America",
        "industry": "E-commerce",
        "ai_summary": "SMB e-commerce merchants lose $15-30k/year to return fraud. Enterprise solutions are prohibitively expensive at $2k+/month. A Shopify/WooCommerce plugin using pattern detection could serve 500K+ merchants at $50-150/month.",
        "tags": ["ecommerce", "fraud-detection", "returns", "shopify", "woocommerce", "analytics"],
        "tam_value": 950000000,
        "confidence_score": 71,
        "mention_count": 132,
        "estimated_cost": 35000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "One customer returned $4k worth of dresses last year. All 'worn once' with tags removed. Nothing I can do - u/boutique_owner",
            "We banned a customer who returned 47 out of 50 orders. They just made a new account - u/ecom_frustration",
            "Signifyd quoted us $2500/month. We do $30k/month in revenue. That's insane - u/small_ecom_store"
        ],
        "willingness_to_pay": ["$50-100/month for basic pattern detection", "$150-300/month for advanced with blocking capabilities"],
        "tam_analysis": "~2.5M active SMB e-commerce stores globally. At $75/month average and 5% penetration: 2.5M * 0.05 * $75 * 12 = $1.125B, conservatively $950M.",
        "technical_complexity": 7,
        "development_time": "4-6 months",
        "team_size": "2-3 developers + data scientist",
        "mvp_feasibility": "Feasible as Shopify app with basic pattern matching rules first, ML later",
        "tech_stack": ["Python", "FastAPI", "React", "PostgreSQL", "Shopify API", "scikit-learn"],
        "ai_tools": ["Custom ML model for return pattern anomaly detection", "Claude for generating fraud risk explanations"],
        "data_source": "reddit",
        "market_size": "$950M",
        "problem_frequency": "Daily",
        "price_point": "$50-300/month",
        "source_urls": ["https://reddit.com/r/shopify/wxy901", "https://reddit.com/r/ecommerce/zab234"],
        "subreddit": "r/shopify",
    },
    {
        "title": "Language School Student Progress Tracking",
        "problem": "Independent language schools lack affordable tools to track student progress, assign homework, and communicate with parents.",
        "description": "Small language schools (5-50 students) teaching English, Spanish, Mandarin etc. rely on spreadsheets and WhatsApp groups. Teachers can't easily track individual progress, parents don't get visibility, and homework distribution is chaotic.",
        "country": "Japan",
        "region": "East Asia",
        "industry": "EdTech",
        "ai_summary": "Small language schools globally struggle with student progress tracking. Existing LMS platforms are designed for universities, not small language schools. A lightweight tool with progress tracking, homework, and parent communication for $5-15/student/month fills a clear gap.",
        "tags": ["edtech", "language-learning", "student-management", "progress-tracking", "schools"],
        "tam_value": 780000000,
        "confidence_score": 68,
        "mention_count": 94,
        "estimated_cost": 25000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "I run an English school in Tokyo with 30 students. I track everything in Google Sheets and it's a nightmare - u/tokyo_english",
            "Parents constantly ask me how their kid is progressing. I don't have time to write individual reports - u/spanish_teacher_mx",
            "Tried Canvas and Moodle. Way too complex for a 20-student language school - u/mandarin_school_owner"
        ],
        "willingness_to_pay": ["$5-10/student/month for basic", "$12-20/student/month with parent portal and AI assessment"],
        "tam_analysis": "~2M small language schools worldwide, average 25 students. At $8/student/month: 2M * 25 * $8 * 12 * 0.02 penetration = $960M, discounted to $780M.",
        "technical_complexity": 5,
        "development_time": "3-4 months",
        "team_size": "2 developers",
        "mvp_feasibility": "Feasible - start with progress tracking dashboard and parent notification system",
        "tech_stack": ["Next.js", "Supabase", "React Native", "Stripe", "SendGrid"],
        "ai_tools": ["Claude for generating student progress summaries", "Whisper API for pronunciation assessment"],
        "data_source": "reddit",
        "market_size": "$780M",
        "problem_frequency": "Daily for teachers, weekly for parents",
        "price_point": "$5-20/student/month",
        "source_urls": ["https://reddit.com/r/languagelearning/cde567", "https://reddit.com/r/TEFL/fgh890"],
        "subreddit": "r/languagelearning",
    },
    {
        "title": "African Farmer Market Price Transparency",
        "problem": "Smallholder farmers in Sub-Saharan Africa sell crops at unfair prices due to lack of real-time market price information.",
        "description": "Farmers in Nigeria, Kenya, and Ghana have no easy way to check current crop prices at different markets. Middlemen exploit this information asymmetry, paying farmers 30-60% below market rates. USSD/SMS-based price alerts could reach feature phone users.",
        "country": "Nigeria",
        "region": "Sub-Saharan Africa",
        "industry": "AgriTech",
        "ai_summary": "250M+ smallholder farmers in Sub-Saharan Africa lose 30-60% of crop value due to price information asymmetry. USSD/SMS-based market price alerts work on feature phones and can dramatically improve farmer incomes. B2B model with agricultural cooperatives preferred.",
        "tags": ["agriculture", "africa", "market-prices", "sms", "ussd", "farmer-empowerment"],
        "tam_value": 1500000000,
        "confidence_score": 65,
        "mention_count": 67,
        "estimated_cost": 30000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "My uncle in Ogun State sold his cassava for N50k when the Lagos market price was N120k. Middlemen robbed him - u/naija_agri",
            "We built an SMS price alert system for 500 farmers in Kenya. Their income went up 25% in one season - u/agri_impact",
            "The key insight is most African farmers have feature phones, not smartphones. Solution must work via USSD or SMS - u/africa_tech"
        ],
        "willingness_to_pay": ["Farmers: $1-2/month via mobile money", "Cooperatives: $50-200/month for group access", "Agricultural agencies: $500-2000/month for data dashboards"],
        "tam_analysis": "250M smallholder farmers, 5% initial addressable via cooperatives. At $2/farmer/month: 12.5M * $2 * 12 = $300M direct. B2B cooperative and government contracts add $1.2B.",
        "technical_complexity": 6,
        "development_time": "4-5 months",
        "team_size": "2-3 developers + local partnerships",
        "mvp_feasibility": "Feasible - USSD gateway + web scraping of market prices + SMS alerts",
        "tech_stack": ["Python", "Django", "Africa's Talking API", "PostgreSQL", "Flutterwave"],
        "ai_tools": ["Claude for price trend analysis and crop recommendation", "Custom NLP for local language support"],
        "data_source": "reddit",
        "market_size": "$1.5B",
        "problem_frequency": "Weekly (harvest/selling cycles)",
        "price_point": "$1-2/farmer/month or $50-2000/month B2B",
        "source_urls": ["https://reddit.com/r/nigeria/ijk123", "https://reddit.com/r/Kenya/lmn456"],
        "subreddit": "r/africa",
    },
    {
        "title": "Indie Game Localization Workflow",
        "problem": "Indie game developers can't afford professional localization but need to support multiple languages to reach global markets.",
        "description": "Small game studios (1-5 people) want to translate their games into 5-10 languages but professional localization costs $10k-50k. Machine translation misses gaming terminology, cultural references, and tone. They need an affordable middle ground.",
        "country": "Global",
        "region": "Global",
        "industry": "Gaming",
        "ai_summary": "Indie game devs need to localize into 5-10 languages but can't afford $10k+ professional translation. An AI-assisted pipeline that understands gaming context, maintains tone, and enables community review could serve 100K+ indie studios at $100-500 per language.",
        "tags": ["gaming", "localization", "translation", "indie-dev", "ai-translation", "i18n"],
        "tam_value": 340000000,
        "confidence_score": 73,
        "mention_count": 145,
        "estimated_cost": 20000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "Our game has 50k words of dialogue. Quotes for Japanese localization started at $15k. Our total budget is $20k - u/indie_studio_3",
            "Used Google Translate for our game. Japanese players roasted us so hard we had to pull the translation - u/localization_fail",
            "What I really need is AI translation that understands RPG terminology and lets my bilingual Discord members review it - u/gamedev_solo"
        ],
        "willingness_to_pay": ["$100-300 per language for small games (<20k words)", "$300-800 per language for medium games (20-100k words)"],
        "tam_analysis": "~500K active indie game projects/year. Average 3 languages needed. At $200/language: 500K * 3 * $200 * 0.3 adoption = $90M/year growing to $340M with expansion into other content types.",
        "technical_complexity": 7,
        "development_time": "3-5 months",
        "team_size": "2-3 developers + linguist advisor",
        "mvp_feasibility": "Feasible - LLM-powered with gaming glossary fine-tuning and community review interface",
        "tech_stack": ["Python", "React", "PostgreSQL", "Claude API", "Unity Plugin SDK", "Godot Plugin"],
        "ai_tools": ["Claude for context-aware game dialogue translation", "Custom fine-tuned model for gaming terminology"],
        "data_source": "reddit",
        "market_size": "$340M",
        "problem_frequency": "Per game release (every 1-3 years per studio)",
        "price_point": "$100-800 per language",
        "source_urls": ["https://reddit.com/r/gamedev/opq789", "https://reddit.com/r/indiegaming/rst012"],
        "subreddit": "r/gamedev",
    },
    {
        "title": "Restaurant Inventory Waste Prediction",
        "problem": "Independent restaurants waste 10-15% of food inventory because they can't accurately predict demand based on weather, events, and trends.",
        "description": "Small restaurants order inventory based on gut feeling and last week's sales. They don't account for weather changes, local events, holidays, or seasonal trends, leading to significant food waste and lost profit margins.",
        "country": "UK",
        "region": "Europe",
        "industry": "Food & Beverage",
        "ai_summary": "Independent restaurants waste 10-15% of purchased food inventory ($15k-40k/year) due to poor demand forecasting. A lightweight AI tool that integrates POS data with weather, events, and historical patterns could reduce waste by 40-60% and pay for itself in weeks.",
        "tags": ["restaurant", "food-waste", "inventory", "demand-forecasting", "sustainability", "ai"],
        "tam_value": 2100000000,
        "confidence_score": 77,
        "mention_count": 123,
        "estimated_cost": 35000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "We threw away GBP 800 worth of fresh fish last week because it rained all weekend and nobody came in - u/london_restaurant",
            "I prep based on last week's numbers but a football match nearby can double or halve my covers - u/chef_owner_uk",
            "Connected our POS to a weather API and reduced waste by 30% just with basic rules. Imagine what ML could do - u/restaurant_tech"
        ],
        "willingness_to_pay": ["GBP 50-100/month for standalone", "GBP 150-300/month integrated with POS and supplier ordering"],
        "tam_analysis": "~15M independent restaurants globally. At $100/month average and 12% penetration: 15M * 0.12 * $100 * 12 = $2.16B, rounded to $2.1B.",
        "technical_complexity": 7,
        "development_time": "4-6 months",
        "team_size": "2-3 developers + data scientist",
        "mvp_feasibility": "Feasible - start with POS integration + weather API + basic ML regression model",
        "tech_stack": ["Python", "FastAPI", "React", "PostgreSQL", "scikit-learn", "OpenWeatherMap API"],
        "ai_tools": ["Prophet/custom ML for demand forecasting", "Claude for generating daily prep recommendations in natural language"],
        "data_source": "reddit",
        "market_size": "$2.1B",
        "problem_frequency": "Daily",
        "price_point": "GBP 50-300/month",
        "source_urls": ["https://reddit.com/r/restaurantowners/uvw345", "https://reddit.com/r/KitchenConfidential/xyz678"],
        "subreddit": "r/restaurantowners",
    },
    {
        "title": "Therapist Session Note Automation",
        "problem": "Independent therapists spend 15-30 minutes per session on clinical notes, reducing their capacity to see patients.",
        "description": "Solo and small-practice therapists must write detailed session notes (SOAP/DAP format) for insurance, compliance, and continuity of care. This administrative burden takes 2-3 hours daily and leads to burnout, shorter sessions, or incomplete documentation.",
        "country": "Australia",
        "region": "Oceania",
        "industry": "Healthcare",
        "ai_summary": "Therapists spend 15-30 min per session on clinical notes, totaling 2-3 hours/day. An AI tool that listens to sessions (with consent) and generates HIPAA/privacy-compliant SOAP/DAP notes could reclaim 10+ hours/week. Strong demand at $50-100/month with strict privacy requirements.",
        "tags": ["healthcare", "therapy", "clinical-notes", "ai-scribe", "hipaa", "mental-health"],
        "tam_value": 1300000000,
        "confidence_score": 85,
        "mention_count": 289,
        "estimated_cost": 50000,
        "no_code_feasible": 0,
        "evidence_snippets": [
            "I see 6 clients/day and spend 3 hours on notes afterwards. It's the #1 reason for therapist burnout - u/therapist_aus",
            "I'd pay $100/month for something that auto-generates DAP notes from my session audio. In a heartbeat - u/psych_private_practice",
            "The key barrier is privacy. No therapist will use a tool that sends session audio to OpenAI's servers - u/therapy_tech"
        ],
        "willingness_to_pay": ["$50-75/month for text-based note assistance", "$100-150/month for audio transcription + note generation"],
        "tam_analysis": "~1M independent therapists in English-speaking countries. At $80/month average and 15% penetration: 1M * 0.15 * $80 * 12 = $144M. Expanding globally: $1.3B.",
        "technical_complexity": 8,
        "development_time": "5-7 months",
        "team_size": "3-4 developers + clinical advisor",
        "mvp_feasibility": "Feasible with on-device transcription and structured note templates. Privacy-first architecture is critical.",
        "tech_stack": ["Python", "React", "Whisper (local)", "Claude API", "PostgreSQL", "End-to-end encryption"],
        "ai_tools": ["Whisper for local transcription", "Claude for SOAP/DAP note generation", "Custom NER for clinical entity extraction"],
        "data_source": "reddit",
        "market_size": "$1.3B",
        "problem_frequency": "Daily (per session)",
        "price_point": "$50-150/month",
        "source_urls": ["https://reddit.com/r/therapists/abc901", "https://reddit.com/r/psychotherapy/def234"],
        "subreddit": "r/therapists",
    },
    {
        "title": "Nonprofit Donor Engagement and Retention",
        "problem": "Small nonprofits lose 70-80% of first-time donors because they lack tools for personalized follow-up and impact reporting.",
        "description": "Nonprofits with budgets under $500k struggle with donor retention. They send generic thank-you emails, rarely report impact back to donors, and can't segment communication. Enterprise CRMs like Salesforce Nonprofit are too expensive and complex.",
        "country": "USA",
        "region": "North America",
        "industry": "Nonprofit Tech",
        "ai_summary": "Small nonprofits retain only 20-30% of first-time donors, losing billions collectively. A lightweight CRM focused on automated impact reporting, personalized follow-ups, and donor journey mapping could dramatically improve retention at $25-75/month.",
        "tags": ["nonprofit", "donor-retention", "crm", "impact-reporting", "fundraising", "social-impact"],
        "tam_value": 580000000,
        "confidence_score": 70,
        "mention_count": 76,
        "estimated_cost": 30000,
        "no_code_feasible": 1,
        "evidence_snippets": [
            "We raised $50k from new donors last year but only 22% gave again. That's $39k we basically lost - u/nonprofit_ed",
            "Salesforce Nonprofit quoted us $1200/month. Our entire tech budget is $200/month - u/small_npo_director",
            "The single biggest driver of repeat donations is showing donors exactly what their money did. Most nonprofits never do this - u/fundraising_pro"
        ],
        "willingness_to_pay": ["$25-50/month for basic donor CRM", "$75-150/month with automated impact reporting"],
        "tam_analysis": "~1.5M registered nonprofits in the US with budgets under $500k. At $40/month average and 8% penetration: 1.5M * 0.08 * $40 * 12 = $576M, rounded to $580M.",
        "technical_complexity": 5,
        "development_time": "3-4 months",
        "team_size": "2 developers",
        "mvp_feasibility": "Very feasible - donor database + automated email sequences + simple impact dashboard",
        "tech_stack": ["Next.js", "Supabase", "SendGrid", "Stripe", "React"],
        "ai_tools": ["Claude for generating personalized donor updates from program data", "GPT-4 for creating impact stories"],
        "data_source": "reddit",
        "market_size": "$580M",
        "problem_frequency": "Monthly (donor communication cycles)",
        "price_point": "$25-150/month",
        "source_urls": ["https://reddit.com/r/nonprofit/ghi567", "https://reddit.com/r/fundraising/jkl890"],
        "subreddit": "r/nonprofit",
    },
]


def seed_sample_data() -> None:
    """Insert sample problems into the database for development/demo purposes."""
    # Make sure the database exists -- use a path-based import so this works
    # whether the script is invoked as ``python tools/store_problems.py`` or
    # imported as ``from tools.store_problems import seed_sample_data``.
    sys.path.insert(0, str(PROJECT_ROOT))
    from tools.init_db import init_database
    init_database()

    inserted = 0
    for problem in SAMPLE_PROBLEMS:
        problem_id = insert_problem(problem)
        inserted += 1
        print(f"  Inserted: {problem['title']} ({problem_id[:8]}...)")

    total = get_problem_count()
    print(f"\nSeeded {inserted} sample problems. Total in database: {total}")


# ---------------------------------------------------------------------------
# Main entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if "--seed" in sys.argv:
        seed_sample_data()
    else:
        try:
            count = get_problem_count()
            print(f"Current problem count: {count}")
        except Exception as e:
            print(f"Could not query database: {e}")
            print("Run 'python tools/init_db.py' first to initialize the database.")
