![Hackathon Project](https://img.shields.io/badge/Project-Hackathon_MVP-FF6B6B?style=flat)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat&logo=fastapi)
![AI](https://img.shields.io/badge/AI_Engine-Gemini%20%7C%20OpenAI-4285F4?style=flat)
![UI](https://img.shields.io/badge/Frontend-Lovable_Generated-8B5CF6?style=flat)

## Frontend
Frontend Repo: https://github.com/ori-levental/company-trend-analyzer-ui

## Overview
**Track how any company pivoted its strategy over time in seconds.**

Crescendo analyzes how companies evolve their messaging by comparing live websites with historical Wayback Machine snapshots. Built as a Hackathon MVP, the project focuses heavily on backend orchestration—running parallel web scraping tasks and processing the extracted text through Large Language Models (LLMs) to identify strategic shifts. 

The frontend UI was rapidly prototyped using [Lovable](https://lovable.dev) to keep development strictly focused on the data extraction and AI integration logic.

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

## API Usage Example
To demonstrate the backend capabilities, here is a standard interaction showing a real-world pivot analysis:

**Request:** `POST /api/analyze`
```json
{
  "url": "[https://stripe.com](https://stripe.com)",
  "target_year": "2011"
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "url_analyzed": "[https://stripe.com](https://stripe.com)",
    "historical_timestamp": "20111015120000",
    "analysis_summary": "In 2011, Stripe strictly positioned itself as a simple 'payments API for developers'. The current live site indicates a massive pivot to a comprehensive 'financial infrastructure platform for the internet', expanding its target audience from sole developers to enterprise CFOs and global businesses.",
    "tokens_used": 845
  }
}
```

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
* Node.js & Python 3.9+
* MongoDB Atlas Cluster (or local instance)
* Google Gemini or OpenAI API Key

### Installation & Setup

1. Clone the repository:
   ```sh
   git clone [https://github.com/ori-levental/Crescendo.git](https://github.com/ori-levental/Crescendo.git)
   ```

**Backend:**
2. Navigate to the backend directory, create a virtual environment, and set up variables:
   ```sh
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
   Create a `.env` file:
   ```env
   MONGODB_URI=mongodb+srv://...
   GEMINI_API_KEY=your_gemini_key    # Or OPENAI_API_KEY
   
```
3. Install dependencies and start the server:
   ```sh
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
   *Once running, navigate to `http://localhost:8000/docs` to explore and test the API endpoints via the interactive Swagger UI.*

**Frontend:**
4. Start the frontend development server:
   ```sh
   cd frontend
   npm install
   npm run dev
   ```
   *Open your browser and navigate to `http://localhost:5173` to view the dashboard.*

---

## License
This project is licensed under the MIT License.

## Author & Contact
**Ori Levental**
* LinkedIn: [linkedin.com/in/ori-levental](https://www.linkedin.com/in/ori-levental)
* Email: [orilevental@gmail.com](mailto:orilevental@gmail.com)
* GitHub: [@ori-levental](https://github.com/ori-levental)

**Daniel Bar**

**Shmuel Zaga**

**Ariel Feldmar**
