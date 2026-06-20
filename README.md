# StudyPilot

**AI-Powered Academic Intelligence System**

StudyPilot is an AI-powered academic assistant that analyzes notes, syllabi, and previous-year question papers to generate personalized study plans, answer doubts, and identify high-priority exam topics.

## Features

* **Ask Doubts (RAG)** — answers grounded in uploaded notes with source citations
* **Syllabus-Aware Topics** — upload a syllabus once to automatically identify topics without hardcoded lists
* **PYQ Analysis** — extracts and classifies questions from previous-year question papers
* **Topic Weightage** — identifies the most frequently examined topics
* **Personalized Study Plan** — generates a day-by-day study schedule based on the exam date

## Tech Stack

### Frontend

* React
* TypeScript
* Vite
* Zustand

### Backend

* FastAPI
* SQLAlchemy
* SQLite

### AI & Processing

* OCR
* Vector Search
* Large Language Models (LLMs)

## Structure

```text
studypilot/
├── studypilot-backend/    # FastAPI REST API + AI processing
└── studypilot-frontend/   # React + TypeScript SPA
```

Setup instructions and implementation details are available in:

* `studypilot-backend/README.md`
* `studypilot-frontend/README.md`

## Quick Start

```bash
# Backend
cd studypilot-backend
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd studypilot-frontend
cp .env.example .env
npm install
npm run dev
```

**Backend:** `http://localhost:8000`
**Frontend:** `http://localhost:5173`
