# StudyPilot Frontend (React + TypeScript + Tailwind)

## Setup

```bash
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if not using the Vite proxy
```

## Run

```bash
npm run dev
```

The dev server runs on `http://localhost:5173` and proxies `/api/*` to the
FastAPI backend on `http://localhost:8000` (see `vite.config.ts`).

## Project structure

```
src/
├── models/              # TypeScript interfaces: User, Document, ChatMessage,
│                         # Question, Topic, StudyPlan
├── services/             # BaseService<T> + AuthService, DocumentService,
│                         # ChatService, PYQService, StudyPlanService
├── stores/               # BaseStore + Zustand stores (Auth/Document/Chat/PYQ/StudyPlan)
├── components/
│   ├── common/           # Card, Feedback (Spinner/Error/Empty), BasePanel,
│   │                     # SubjectSelector
│   ├── layout/           # Sidebar, DashboardPage, ProtectedRoute
│   ├── upload/           # UploadPanel
│   ├── chat/             # ChatPanel
│   ├── questionbank/     # QuestionBankPanel, UploadPYQPanel
│   ├── weightage/         # WeightageChart
│   └── studyplan/         # StudyPlanPanel
├── pages/                # Route-level pages (Login, Upload, Chat, Questions,
│                         # Weightage, StudyPlan)
├── types/                # Shared API request/response types
├── App.tsx               # Router setup
└── main.tsx              # Entry point
```

## Architecture notes

- **BaseService<T>** holds the shared Axios instance and error handling;
  `AuthService`, `DocumentService`, `ChatService`, `PYQService`, and
  `StudyPlanService` extend it.
- **BaseStore** (a shared slice via `createBaseSlice`) provides `isLoading`/
  `error` state + setters to every Zustand store.
- **BasePanel** is the shared chrome (title, loading spinner, error banner)
  used by every feature panel.
- All API calls are JWT-authenticated automatically via an Axios request
  interceptor reading `localStorage.studypilot_token`.
