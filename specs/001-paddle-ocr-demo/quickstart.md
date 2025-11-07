# Quickstart Guide: Paddle OCR/VL Comparison Platform

**Feature**: 001-paddle-ocr-demo  
**Date**: 2025-11-07

## Overview

This guide helps developers set up the development environment and understand the architecture of the Paddle OCR/VL Comparison Platform POC.

## Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- npm 9 or higher
- Git
- (Optional) NVIDIA GPU with CUDA 12.6 for GPU acceleration

## Quick Start

### 1. Clone and Setup

```bash
# Clone repository (assuming already done)
cd /Users/user/Documents/projects/octopus/codes/_tests/poc_paddle_ocr

# Checkout feature branch
git checkout 001-paddle-ocr-demo
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate   # On Windows

# Install dependencies
# For CPU-only deployment:
pip install -r requirements.txt -r requirements-cpu.txt

# For GPU deployment (requires CUDA 12.6):
pip install -r requirements.txt -r requirements-gpu.txt

# Initialize database
python -m src.core.init_db

# Run backend server
uvicorn src.main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000`  
API documentation at `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

### 4. Run Both Servers Concurrently (Optional)

```bash
# From project root
npm install -g concurrently

# Run both servers
concurrently "cd backend && uvicorn src.main:app --reload" "cd frontend && npm run dev"
```

## Project Structure

```
backend/
├── src/
│   ├── models/           # SQLAlchemy ORM models
│   │   ├── document.py
│   │   ├── test_session.py
│   │   ├── ocr_result.py
│   │   └── vl_result.py
│   ├── services/         # Business logic layer
│   │   ├── ocr_service.py       # PaddleOCR integration
│   │   ├── vl_service.py        # PaddleOCR VL integration
│   │   ├── storage_service.py   # File & DB operations
│   │   └── export_service.py    # JSON export functionality
│   ├── api/             # FastAPI route handlers
│   │   ├── upload.py
│   │   ├── sessions.py
│   │   ├── history.py
│   │   └── export.py
│   ├── core/            # Configuration & infrastructure
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── logging.py
│   │   └── init_db.py
│   └── main.py          # FastAPI app entry point
├── tests/
│   ├── unit/            # Unit tests
│   ├── integration/     # API integration tests
│   └── contract/        # PaddleOCR contract tests
├── requirements.txt     # Common dependencies
├── requirements-gpu.txt # GPU-specific (paddlepaddle-gpu)
├── requirements-cpu.txt # CPU-specific (paddlepaddle)
└── pytest.ini

frontend/
├── src/
│   ├── components/      # Reusable UI components
│   │   ├── UploadForm.jsx
│   │   ├── ResultsView.jsx
│   │   ├── ComparisonPanel.jsx
│   │   ├── HistoryList.jsx
│   │   └── ui/          # shadcn/ui components
│   ├── pages/           # Page-level components
│   │   ├── Dashboard.jsx
│   │   └── HistoryPage.jsx
│   ├── services/        # API client services
│   │   ├── api.js       # Axios instance & config
│   │   ├── uploadService.js
│   │   └── historyService.js
│   ├── hooks/           # Custom React hooks
│   │   ├── useUpload.js
│   │   └── useHistory.js
│   ├── lib/             # Utilities
│   │   └── utils.js
│   └── main.jsx         # App entry point
├── tests/
│   └── unit/
├── package.json
└── vite.config.js

data/                    # Created at runtime
├── uploads/             # Uploaded documents
├── results/             # OCR/VL output files
├── logs/                # Application logs
└── app.db              # SQLite database
```

## Architecture Overview

### Backend Architecture

```
┌─────────────────┐
│   FastAPI App  │
│   (main.py)    │
└────────┬────────┘
         │
    ┌────┴─────┐
    │   API    │  (Route handlers)
    │  Routers │
    └────┬─────┘
         │
    ┌────┴─────┐
    │ Services │  (Business logic)
    │  Layer   │
    └────┬─────┘
         │
    ┌────┴──────┬──────────┐
    │   ORM     │  Paddle  │  File
    │  Models   │  Engines │  System
    └───────────┴──────────┴─────────┘
```

**Key Components**:

- **API Routers**: Handle HTTP requests, validation, responses
- **Services**: Encapsulate business logic (OCR processing, storage, export)
- **Models**: SQLAlchemy ORM for database operations
- **PaddleOCR Integration**: Direct Python SDK calls
- **Background Tasks**: Async processing with FastAPI `BackgroundTasks`

### Frontend Architecture

```
┌──────────────┐
│    Pages     │  (Dashboard, History)
└──────┬───────┘
       │
┌──────┴────────┐
│  Components   │  (UploadForm, ResultsView, etc.)
└──────┬────────┘
       │
┌──────┴─────┬──────────┐
│   Hooks    │ Services │  (Custom hooks, API clients)
└────────────┴──────────┘
```

**Key Patterns**:

- **Component Composition**: Small, single-purpose components
- **Custom Hooks**: Encapsulate stateful logic (useUpload, useHistory)
- **Service Layer**: API communication abstracted from components
- **shadcn/ui**: Consistent, accessible UI components

## Development Workflow

### TDD Approach (Per Constitution)

1. **Write Test First**:
   ```bash
   # Backend
   cd backend
   pytest-watch  # Auto-runs tests on file save
   
   # Frontend
   cd frontend
   npm run test:watch  # Vitest watch mode
   ```

2. **Write Minimal Code to Pass**
3. **Refactor** while keeping tests green
4. **Commit** with descriptive message

### Running Tests

```bash
# Backend unit tests
cd backend
pytest tests/unit -v

# Backend integration tests
pytest tests/integration -v

# Backend contract tests (requires PaddleOCR)
pytest tests/contract -v

# Frontend unit tests
cd frontend
npm run test

# Frontend with coverage
npm run test:coverage
```

### Code Quality Checks

```bash
# Backend linting & formatting
cd backend
ruff check src/
black --check src/
mypy src/

# Auto-fix
ruff check --fix src/
black src/

# Frontend linting & formatting
cd frontend
npm run lint
npm run format

# Auto-fix
npm run lint:fix
npm run format:write
```

## Key Development Patterns

### Backend: Async Processing Pattern

```python
# api/upload.py
from fastapi import BackgroundTasks

@router.post("/upload")
async def upload_document(
    file: UploadFile,
    background_tasks: BackgroundTasks
):
    # 1. Validate file
    # 2. Save to filesystem
    # 3. Create DB records
    # 4. Queue background processing
    background_tasks.add_task(process_document, session_id)
    return {"session_id": session_id, "status": "queued"}

# services/ocr_service.py
async def process_document(session_id: str):
    # Runs in background, doesn't block upload response
    try:
        ocr_result = await run_ocr(document_path)
        vl_result = await run_vl(document_path)
        # Update session status based on results
    except Exception as e:
        # Log error, update session to failed
```

### Frontend: Custom Hook Pattern

```javascript
// hooks/useUpload.js
export function useUpload() {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);

  const upload = async (file) => {
    setUploading(true);
    setError(null);
    try {
      const result = await uploadService.upload(file, (progress) => {
        setProgress(progress);
      });
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setUploading(false);
    }
  };

  const retry = async (file) => {
    return upload(file);  // Retry uses same upload logic
  };

  return { upload, retry, uploading, progress, error };
}

// components/UploadForm.jsx
function UploadForm() {
  const { upload, retry, uploading, error } = useUpload();
  
  const handleUpload = async (file) => {
    try {
      const result = await upload(file);
      // Navigate to results view
    } catch (err) {
      // Error displayed via error state
    }
  };

  return (
    <div>
      <input type="file" onChange={(e) => handleUpload(e.target.files[0])} />
      {uploading && <Progress />}
      {error && (
        <div>
          <p>{error}</p>
          <Button onClick={() => retry(lastFile)}>Retry</Button>
        </div>
      )}
    </div>
  );
}
```

## Common Development Tasks

### Add New API Endpoint

1. Define contract in `contracts/api.yaml`
2. Write test in `tests/integration/test_<router>.py`
3. Add route handler in `api/<router>.py`
4. Implement service logic in `services/<service>.py`
5. Run tests: `pytest tests/integration/test_<router>.py -v`

### Add New UI Component

1. Write test in `tests/unit/<Component>.test.jsx`
2. Create component in `components/<Component>.jsx`
3. Import shadcn/ui components as needed
4. Implement component logic
5. Run tests: `npm run test`

### Update Database Schema

1. Modify model in `models/<model>.py`
2. Create Alembic migration: `alembic revision --autogenerate -m "description"`
3. Review migration in `alembic/versions/`
4. Apply: `alembic upgrade head`
5. Update tests with new schema

## Environment Configuration

### Backend (.env)

```env
# Database
DATABASE_URL=sqlite:///data/app.db

# Logging
LOG_LEVEL=DEBUG
LOG_FILE=data/logs/app.log

# Storage
UPLOAD_DIR=data/uploads
RESULTS_DIR=data/results
MAX_FILE_SIZE=10485760

# PaddleOCR
PADDLEOCR_USE_GPU=true
PADDLEOCR_LANG=en

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:5173
```

### Frontend (.env)

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_MAX_FILE_SIZE=10485760
```

## Debugging

### Backend Debugging

- **Verbose logging enabled**: Check `data/logs/app.log`
- **SQLAlchemy echo**: See all SQL queries in console
- **FastAPI docs**: `http://localhost:8000/docs` for interactive API testing
- **Python debugger**: Add `breakpoint()` in code, run with debugger attached

### Frontend Debugging

- **React DevTools**: Browser extension for component inspection
- **Network tab**: Monitor API calls and responses
- **Console logs**: Services log all API interactions
- **Vite HMR**: Instant feedback on code changes

## Performance Targets

- Document upload response: < 100ms (excluding file transfer)
- OCR/VL processing: < 30s for documents < 5MB
- Historical result retrieval: < 3s
- Concurrent uploads: Support 5 simultaneous without degradation

## Next Steps

1. Review [spec.md](./spec.md) for functional requirements
2. Review [data-model.md](./data-model.md) for database schema
3. Review [contracts/api.yaml](./contracts/api.yaml) for API specification
4. Run `/speckit.tasks` to generate implementation task list
5. Start development with TDD workflow

## Troubleshooting

### PaddleOCR Installation Issues

```bash
# GPU version fails
pip uninstall paddlepaddle-gpu
pip install -r requirements-cpu.txt

# safetensors version conflict
pip install safetensors==0.7.0rc0 --force-reinstall
```

### Database Locked Errors

```bash
# Enable WAL mode
sqlite3 data/app.db "PRAGMA journal_mode=WAL;"
```

### Frontend Build Errors

```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install
```

## Resources

- [PaddleOCR Documentation](https://github.com/PaddlePaddle/PaddleOCR)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [shadcn/ui Components](https://ui.shadcn.com/)
- [Vite Documentation](https://vitejs.dev/)
