# StudyPilot Backend (FastAPI)

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then edit values (esp. LLM_API_KEY, JWT_SECRET_KEY)
```

System dependencies (for OCR):
- Tesseract OCR (`tesseract` binary on PATH)
- Poppler (`pdftoppm` for pdf2image)

## Run

```bash
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`.

## Project structure

```
app/
├── core/                # config, database, DI composition root
├── interfaces/          # ITextExtractor, IClassifier, ProgressTracker
├── infrastructure/       # JWTHandler, EmbeddingEngine, VectorStore, OCRProcessor,
│   ├── extractors/      # LLMClient, PDFExtractor, OCRExtractor
│   └── classifiers/     # KeywordClassifier, NLPClassifier
├── models/              # SQLAlchemy ORM models (from ER diagram)
├── repositories/        # BaseRepository + concrete repos
├── schemas/              # Pydantic request/response schemas
├── services/             # Business logic (BaseService + concrete services)
├── routers/              # BaseRouter + concrete FastAPI routers
└── main.py               # FastAPI app factory
```
