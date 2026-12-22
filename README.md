# SignalCup – Backend API

![Hackathon Project](https://img.shields.io/badge/Project-Hackathon_MVP-FF6B6B?style=flat)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat&logo=fastapi)
![AI](https://img.shields.io/badge/AI_Engine-Gemini%20%7C%20OpenAI-4285F4?style=flat)
![UI](https://img.shields.io/badge/Frontend-Lovable_Generated-8B5CF6?style=flat)

## Frontend
Frontend Repo: https://github.com/ori-levental/company-trend-analyzer-ui

## Overview
**Track how any company pivoted its strategy over time in seconds.**

SignalCup analyzes how companies evolve their messaging by comparing live websites with historical Wayback Machine snapshots. Built as a Hackathon MVP, the project focuses heavily on backend orchestration—running parallel web scraping tasks and processing the extracted text through Large Language Models (LLMs) to identify strategic shifts. 

The frontend UI was rapidly prototyped using [Lovable](https://lovable.dev) to keep development strictly focused on the data extraction and AI integration logic.

---

## What I built

I focused on the backend: FastAPI workflows that connect website scraping, AI comparisons, and MongoDB persistence. The historical comparison route runs the live and Wayback scans concurrently.

- [API routes and request models](https://github.com/ori-levental/company-trend-analyzer/blob/main/main.py)
- [Scraper and analysis services](https://github.com/ori-levental/company-trend-analyzer/tree/main/ScraperEngine)
- Representative changes: [CORS configuration](https://github.com/ori-levental/company-trend-analyzer/commit/316d7e6), [dependency list](https://github.com/ori-levental/company-trend-analyzer/commit/f7c951a), [API documentation](https://github.com/ori-levental/company-trend-analyzer/commit/0be4b5b)

This was a team project. The [separate UI repository](https://github.com/ori-levental/company-trend-analyzer-ui) was prototyped with Lovable.

---

## Core Functionality
1. **Historical Data Retrieval:** The system constructs URLs for the Internet Archive's Wayback Machine (using the `id_` flag to fetch raw HTML) to retrieve past versions of a target company's website.
2. **Parallel Scraping:** Using `asyncio.to_thread`, the backend runs two headless Selenium instances concurrently to scrape the live website and the historical archive simultaneously.
3. **Deep LLM Analysis:** The text differences are routed through an `AnalyzerFactory` (supporting Google Gemini and OpenAI). Instead of just summarizing text, the prompt engine extracts specific business metrics: shifts in Ideal Customer Profile (ICP), tone of voice, and core value proposition.

---

## Architecture
The project is structured as a decoupled Client-Server application.
```text
┌──────────────────────────────────────────┐      REST API      ┌──────────────────────────────────────────┐
│  Client Application (Frontend)           │ ◄────────────────► │  API Server (Backend)                    │
│  React (Vite) + Tailwind                 │      JSON          │  FastAPI + Uvicorn                       │
├──────────────────────────────────────────┤                    ├──────────────────────────────────────────┤
│  • UI generated via Lovable              │                    │  • Routing & Request Validation          │
│  • Client-side state filtering           │                    │  • ScraperEngine (Selenium)              │
│  • Dashboard rendering                   │                    │  • AnalyzerFactory (OpenAI / Gemini)     │
└──────────────────────────────────────────┘                    │  • Data Access (MongoDB Atlas)           │
                                                                └──────────────────────────────────────────┘
```

---

## API

The API is served on port `8002` by default. The routes currently implemented are:

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/analyze` | Scrape a company's current website and save the snapshot |
| `POST` | `/compare` | Compare two supplied texts with the configured analyzer |
| `POST` | `/analyze-compare` | Scrape the live site and a Wayback snapshot, then compare them |
| `GET` | `/companies` | List saved snapshots |
| `GET` | `/companies/{name}` | List snapshots for a company |
| `DELETE` | `/companies/{snapshot_id}` | Delete a saved snapshot |

Example request body for a historical comparison:

```json
{
  "company_name": "Stripe",
  "url": "https://stripe.com",
  "target_date": "2011-10-15"
}
```

Send it to `POST /analyze-compare`:

```sh
curl -X POST http://localhost:8002/analyze-compare \
  -H "Content-Type: application/json" \
  -d '{"company_name":"Stripe","url":"https://stripe.com","target_date":"2011-10-15"}'
```

The response contains `live_data`, `archive_data`, and the analyzer's `comparison`. Interactive API documentation is available at `http://localhost:8002/docs`.

---

## Technical Decisions
* **Client-Side Filtering:** To reduce unnecessary LLM API calls and limit token usage, basic historical comparisons (e.g., comparing current data against a scan from last week) are handled by filtering the local React state rather than querying the database or triggering new AI analyses.
* **Model Flexibility:** The `AnalyzerFactory` abstracts the LLM provider, allowing the system to switch seamlessly between OpenAI and Gemini without altering the core comparison logic.
* **CORS Configuration:** The FastAPI backend restricts cross-origin requests to explicit local development ports (`8080`, `5173`) rather than using a wildcard (`*`) to prevent unauthorized API usage.

---

## Hackathon MVP & Future Roadmap
Given the time constraints of the hackathon, the current MVP focuses on textual analysis of the homepage. Planned future improvements include:
* **Deep Crawling:** Implementing recursive scraping to analyze sitemaps rather than just the index page.
* **Database Caching Layer:** Storing frequently requested company analyses in MongoDB to bypass the scraping and LLM steps entirely for cached results.

---

## Technology Stack
* **Backend:** Python 3.9+, FastAPI, Uvicorn, Selenium WebDriver
* **AI Integration:** Google Gemini API, OpenAI API
* **Database:** MongoDB Atlas
* **Frontend:** React, Vite, Tailwind CSS

---

## Getting Started

### Prerequisites
* Python 3.9+
* A reachable MongoDB instance
* A Google Gemini API key for AI comparisons

### Installation & Setup

1. Clone the backend repository and enter its root:
   ```sh
   git clone https://github.com/ori-levental/company-trend-analyzer.git
   cd company-trend-analyzer
   ```

2. Create and activate a virtual environment:
   ```sh
   python -m venv .venv
   source .venv/bin/activate
   ```
   On Windows, activate it with `.venv\Scripts\activate`.

3. Install dependencies and configure environment variables:
   ```sh
   pip install -r requirements.txt
   cp .env.example .env
   ```
   Set `MONGODB_URI` and `GEMINI_API_KEY` in `.env`.

4. Start the API:
   ```sh
   uvicorn main:app --reload --port 8002
   ```

5. To run the UI, follow the instructions in the [frontend repository](https://github.com/ori-levental/company-trend-analyzer-ui). Configure it to use `http://localhost:8002`.

---

## License
This project is licensed under the MIT License.

## Author & Contact
**Ori Levental**
* LinkedIn: [linkedin.com/in/ori-levental](https://www.linkedin.com/in/ori-levental)
* GitHub: [@ori-levental](https://github.com/ori-levental)

**Daniel Bar**

**Shmuel Zaga**

**Ariel Feldmar**
