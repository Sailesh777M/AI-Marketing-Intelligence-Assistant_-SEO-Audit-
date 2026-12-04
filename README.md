# SEO Scope – Technical SEO Audit Tool

SEO Scope is a locally run technical SEO audit application that helps website owners and marketers identify common technical SEO issues.

Simply enter a website URL, and SEO Scope crawls up to 25 pages from that website, analyzes important SEO factors, and generates an overall SEO score with actionable recommendations.

The application uses Python-based analysis and a transparent scoring system. Google Gemini is used optionally to generate recommendations, but it does not calculate SEO metrics or determine the final score.

## Key Features

- **Website Crawling:** Automatically discovers and analyzes up to 25 pages within the submitted website.
- **SEO Analysis:** Evaluates five important technical SEO factors: titles and meta descriptions, internal links, H1 structure, image alt text, and structured data.
- **SEO Score:** Calculates an overall score using predefined weights and a deterministic scoring method.
- **Broken Link Detection:** Checks discovered internal links and identifies unsuccessful destinations.
- **AI-Powered Recommendations:** Uses Google Gemini to generate practical recommendations based on audit findings.
- **Fallback Recommendations:** Provides rule-based recommendations when Gemini is unavailable or not configured.
- **Interactive Dashboard:** Displays the SEO score, metric breakdown, crawl summary, affected URLs, and recommended actions.
- **URL Security:** Validates website URLs and blocks requests to localhost, private IP addresses, and internal hosts.
- **Error Handling:** Handles inaccessible pages, redirects, timeouts, and other crawling errors.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| Web Crawling | HTTPX, BeautifulSoup4 |
| Data Validation | Pydantic |
| AI Integration | Google Gemini API |
| Testing | Pytest |

## Project Structure

```text
SEO Audit/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── crawler.py
│   │   ├── metrics.py
│   │   ├── models.py
│   │   ├── recommendations.py
│   │   ├── scoring.py
│   │   └── validation.py
│   │
│   └── tests/
│       └── test_audit.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── package.json
│   └── package-lock.json
│
├── .env
├── .env.example
├── .gitignore
├── README.md
├── RESULTS.md
├── DECISIONS.md
└── AI_USAGE.md
```

## Getting Started

Follow these steps to run SEO Scope on your local machine.

### Prerequisites

Make sure you have installed:

- Python 3.10 or later
- Node.js 18 or later
- npm

### 1. Clone or Download the Project

Open your terminal and navigate to the project directory.

### 2. Set Up the Python Environment

From the project root, run:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

### 3. Configure Environment Variables

Create your environment file:

```bash
cp .env.example .env
```

Open `.env` and configure your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Gemini integration is optional. If an API key is not configured or the API request fails, the application continues to work using its built-in recommendation system.

**Important:** The Gemini API key is used only by the backend. Do not expose it in frontend code or commit your `.env` file to GitHub.

### 4. Install Frontend Dependencies

Open a new terminal window and run:

```bash
cd frontend
npm install
```

## Running the Application

SEO Scope requires the backend and frontend to run separately.

### Start the Backend

In your backend terminal:

```bash
cd "/Users/saileshmakala/Documents/Projects/SEO Audit"
source venv/bin/activate
set -a
source .env
set +a
cd backend
../venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend API will be available at:

`http://127.0.0.1:8000`

You can access the interactive API documentation at:

`http://127.0.0.1:8000/docs`

### Start the Frontend

Open another terminal window:

```bash
cd "/Users/saileshmakala/Documents/Projects/SEO Audit/frontend"
npm run dev
```

Open the URL displayed by Vite, normally:

`http://127.0.0.1:5173`

You can now enter a website URL and start an SEO audit.

## API Endpoints

The backend provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks whether the backend is running |
| POST | `/api/audit` | Starts a technical SEO audit |

### Example Audit Request

```json
{
  "url": "https://example.com"
}
```

The API returns the submitted URL, crawl summary, analyzed pages, crawl errors, SEO metrics, overall score, and recommendations.

## SEO Metrics and Scoring

SEO Scope evaluates five technical SEO factors.

| SEO Metric | Weight |
|---|---:|
| Titles and Meta Descriptions | 25% |
| Internal Links | 20% |
| H1 Structure | 20% |
| Image Alt Text | 15% |
| Structured Data | 20% |
| **Total** | **100%** |

### How the Metrics Are Evaluated

**1. Titles and Meta Descriptions**

Checks whether page titles and meta descriptions exist and fall within the recommended character ranges.

- Title: 30–60 characters
- Meta description: 70–160 characters

**2. Internal Links**

Checks discovered internal links and identifies destinations returning unsuccessful HTTP status codes (4xx or 5xx).

**3. H1 Structure**

Checks whether each analyzed page contains exactly one H1 heading.

**4. Image Alt Text**

Measures the percentage of images that contain non-empty alt attributes.

**5. Structured Data**

Detects JSON-LD structured data containing schema.org type information.

### Overall SEO Score

Each metric is calculated independently and contributes to the final score according to its assigned weight.

Crawl errors also affect the final score through a coverage adjustment, helping distinguish a fully analyzed website from one with inaccessible pages.

The scoring system is deterministic, meaning the same audit findings produce the same score. Gemini does not influence the scoring calculation.

## Testing

The backend includes automated tests for URL validation, crawling, SEO metrics, scoring, and API behavior.

To run the test suite:

```bash
cd "/Users/saileshmakala/Documents/Projects/SEO Audit/backend"
../venv/bin/python -m pytest -q
```

The tests use synthetic HTML and mocked requests, so they do not intentionally crawl public websites.

## Limitations

SEO Scope is designed as a lightweight technical SEO assessment tool. It has some limitations:

- Crawling is limited to 25 pages per audit.
- Only HTML pages are analyzed; JavaScript-rendered content is not supported.
- Sitemap ingestion is not currently implemented.
- Pages requiring authentication or CAPTCHA verification cannot be analyzed.
- Internal link checks are limited to 50 unique discovered links.
- Broken links are checked using HTTP GET requests, which may take additional time.
- Image alt analysis checks whether an attribute is present, not whether its description is meaningful.
- Structured data detection does not guarantee Google rich-result eligibility.
- The application does not predict actual search engine rankings.
- Public-host validation provides protection against unsafe destinations, but is not a substitute for hardened network isolation.

Always audit websites you own or have permission to assess.

## Future Improvements

Potential improvements include:

- XML sitemap discovery and crawling.
- JavaScript-rendered page analysis.
- More detailed structured data validation.
- Exportable PDF audit reports.
- Historical audit reports and score comparisons.
- Additional technical SEO checks.

## Conclusion

SEO Scope brings website crawling, technical SEO analysis, deterministic scoring, and AI-assisted recommendations together in one application.

It provides a simple way to identify common technical SEO issues, understand their impact, and prioritize improvements through a clear dashboard.