# Research: Paddle OCR/VL Comparison Platform

**Date**: 2025-11-07  
**Feature**: 001-paddle-ocr-demo  
**Phase**: Phase 0 - Outline & Research

## Technology Decisions

### 1. PaddleOCR Integration Strategy

**Decision**: Use PaddleOCR v3.3.1 Python SDK with both `paddleocr ocr` and `paddleocr doc_parser` (VL) commands

**Rationale**:
- Official PaddleOCR library provides well-tested OCR and VL capabilities
- Python SDK offers programmatic access to both engines from single package
- v3.3.1 is stable and production-ready based on user requirements
- Supports multiple document formats (PNG, JPG, JPEG, PDF) out of box
- Provides confidence scores and structured output for comparison

**Alternatives Considered**:
- **CLI-only approach**: Rejected because subprocess calls add complexity, harder to handle errors, and limit control over processing pipeline
- **Separate OCR/VL libraries**: Rejected to avoid dependency conflicts and maintain consistent versioning
- **Earlier PaddleOCR versions**: Rejected as v3.3.1 is specified requirement with latest improvements

**Implementation Notes**:
- Use `paddleocr.PaddleOCR()` for OCR engine initialization
- Use `paddleocr.PPStructure()` for VL (PP-StructureV3) engine
- Separate `requirements-gpu.txt` (paddlepaddle-gpu) and `requirements-cpu.txt` (paddlepaddle) for deployment flexibility
- Install `safetensors==0.7.0rc0` as required dependency for VL model loading

---

### 2. Backend Framework Selection

**Decision**: FastAPI with async support for concurrent document processing

**Rationale**:
- Modern async/await support enables handling 5 concurrent uploads efficiently
- Automatic OpenAPI/Swagger documentation aids frontend development and testing
- Built-in request validation with Pydantic models ensures data integrity
- High performance comparable to Node.js/Go for I/O-bound operations
- Native Python integration with PaddleOCR library (no FFI overhead)
- Type hints improve code quality and IDE support

**Alternatives Considered**:
- **Flask**: Rejected due to lack of native async support, would require Celery for background processing
- **Django**: Rejected as too heavyweight for POC, unnecessary ORM features when using SQLAlchemy directly
- **Node.js + Python bridge**: Rejected to avoid cross-language complexity and maintain single-language backend

**Implementation Notes**:
- Use `BackgroundTasks` for OCR/VL processing to avoid blocking upload response
- WebSocket or SSE for real-time progress updates (optional enhancement)
- File upload handling with `UploadFile` type and size validation (10MB limit)
- CORS middleware for local development (frontend on different port)

---

### 3. Database Choice

**Decision**: SQLite with SQLAlchemy ORM

**Rationale**:
- Zero configuration required - single file database ideal for POC deployment
- SQLAlchemy provides ORM abstraction enabling future migration to PostgreSQL if needed
- Sufficient performance for 5-10 concurrent users and 30-day retention
- ACID compliance ensures data integrity for test results
- Built-in support for concurrent reads (multiple testers viewing history)
- JSON column type available for storing structured OCR/VL output

**Alternatives Considered**:
- **PostgreSQL**: Rejected as overkill for POC scale, requires separate server installation
- **MongoDB/NoSQL**: Rejected because structured queries (filtering, sorting) are core requirement
- **JSON files**: Rejected due to lack of ACID guarantees and difficulty implementing filters/sorting efficiently

**Implementation Notes**:
- Use `JSON` column type for storing OCR/VL results (preserves full structure)
- Indexes on `timestamp`, `document_name`, `status` for efficient filtering
- Foreign key relationships: TestSession → Document, TestSession → ProcessingResult
- Migration strategy: Alembic for schema versioning (future-proofing)

---

### 4. Frontend Framework Selection

**Decision**: React.js with Vite build tool and shadcn/ui component library

**Rationale**:
- React's component model aligns with modularization principle (single responsibility)
- Vite provides fast HMR (hot module replacement) for efficient development workflow
- shadcn/ui delivers accessible, customizable components ensuring UX consistency
- Large ecosystem of testing libraries (Vitest, React Testing Library) supports TDD
- Virtual DOM enables efficient re-renders for real-time progress updates
- JavaScript (not TypeScript) as specified in requirements reduces initial complexity

**Alternatives Considered**:
- **Vue.js**: Rejected to match team specification (React.js explicitly requested)
- **Next.js**: Rejected as SSR/SSG features unnecessary for local deployment POC
- **Plain HTML/JS**: Rejected due to manual state management complexity for dynamic UI

**Implementation Notes**:
- React Router for navigation (Dashboard ↔ History pages)
- Custom hooks (`useUpload`, `useHistory`) encapsulate business logic
- shadcn/ui components: Button, Card, Table, Dialog, Progress for consistent design
- Axios or Fetch API for backend communication
- React Query for caching historical results (3-second retrieval target)

---

### 5. File Storage Strategy

**Decision**: Local filesystem storage with organized directory structure

**Rationale**:
- Requirements explicitly specify local file system (not cloud)
- Direct filesystem access provides fastest read/write for documents
- Simple cleanup strategy for 30-day retention (cron job or startup check)
- Document paths stored in SQLite enable retrieval without file scanning
- Supports viewing original documents alongside results (FR-013)

**Alternatives Considered**:
- **Blob storage in SQLite**: Rejected due to 10MB file size limit causing database bloat
- **Cloud storage (S3, Azure Blob)**: Rejected per explicit local storage requirement
- **In-memory storage**: Rejected as results must persist across application restarts

**Implementation Notes**:
- Directory structure: `data/uploads/{session_id}/`, `data/results/{session_id}/`
- Store relative paths in database for portability
- Atomic writes with temp files to prevent corruption during processing
- MIME type validation before saving (PNG, JPG, JPEG, PDF only)

---

### 6. Logging Strategy

**Decision**: Python `logging` module with structured JSON output and verbose DEBUG level

**Rationale**:
- Requirements specify verbose logging (all API calls, queries, processing steps, user actions)
- JSON format enables parsing for analysis and monitoring
- Standard library solution (no external dependencies)
- Configurable log levels per module (can reduce verbosity in production)
- File rotation prevents disk space issues during extended testing

**Alternatives Considered**:
- **structlog**: Rejected to minimize dependencies for POC
- **Plain text logs**: Rejected as structured data easier to analyze and export
- **Minimal logging**: Rejected as explicit verbose debugging requirement (FR-017)

**Implementation Notes**:
- Log all FastAPI requests/responses (middleware)
- Log PaddleOCR/VL processing start/complete/fail with timing
- Log SQLite queries (SQLAlchemy echo mode for debugging)
- Log file location: `data/logs/app.log` with daily rotation
- Separate error log: `data/logs/error.log` for quick issue identification

---

### 7. Error Handling Patterns

**Decision**: Partial failure handling with user-friendly error messages and retry mechanisms

**Rationale**:
- Clarification: Continue with partial results when one engine fails (better UX)
- Clarification: Upload failures show error with retry button (immediate recovery)
- Enables POC demonstration even if one engine has issues
- Clear indication of which engine failed and why (FR-016, FR-010)
- Retry button reduces friction for network/transient failures

**Alternatives Considered**:
- **All-or-nothing processing**: Rejected per clarification (display partial results preferred)
- **Automatic retry**: Rejected in favor of user-controlled retry for transparency
- **Silent failures**: Rejected as meaningful error messages required (FR-010)

**Implementation Notes**:
- Try/except blocks around OCR and VL processing independently
- HTTP 207 Multi-Status for partial success responses
- Error response format: `{engine: "OCR"|"VL", error: string, succeeded: "OCR"|"VL"|null}`
- Frontend retry: preserve uploaded file in state, re-POST on retry click
- Graceful degradation: show available metrics even if some missing

---

### 8. Testing Strategy

**Decision**: TDD approach with pytest (backend), Vitest (frontend), and contract tests

**Rationale**:
- Constitution requirement: Tests written before implementation (TDD mandatory)
- pytest provides fixtures, parametrization, and async test support
- Vitest offers Vite-native testing with fast execution and component testing
- Contract tests validate PaddleOCR/VL integration points
- Separate unit/integration/contract tests enable focused testing at each level

**Alternatives Considered**:
- **unittest**: Rejected in favor of pytest's simpler syntax and better fixtures
- **Jest**: Rejected as Vitest better integrates with Vite build tool
- **End-to-end only**: Rejected as pyramid approach (more unit, fewer E2E) more maintainable

**Implementation Notes**:
- Backend unit tests: Mock PaddleOCR/VL calls, test business logic
- Backend integration tests: Test API endpoints with test database
- Contract tests: Verify PaddleOCR/VL API compatibility and response formats
- Frontend unit tests: Component rendering, user interactions, service logic
- Mocking strategy: `pytest-mock` (backend), Vitest `vi.mock()` (frontend)
- Test data: Sample documents in `tests/fixtures/` directory

---

### 9. Development Tools

**Decision**: Vite dev server (frontend), uvicorn with `--reload` (backend), pytest-watch for TDD

**Rationale**:
- Constitution requirement: Use tools like nodemon, watchdog for development facilitation
- Vite provides sub-second HMR for instant feedback during frontend development
- uvicorn `--reload` auto-restarts on Python file changes (nodemon equivalent)
- pytest-watch runs tests automatically on file save (TDD workflow support)
- All tools support hot reload pattern for efficient iteration

**Alternatives Considered**:
- **webpack**: Rejected as Vite significantly faster for development builds
- **Django dev server**: Rejected as FastAPI + uvicorn preferred stack
- **Manual test execution**: Rejected as automated test running improves TDD adherence

**Implementation Notes**:
- Frontend: `npm run dev` → Vite dev server on port 5173
- Backend: `uvicorn src.main:app --reload --port 8000`
- TDD: `ptw` (pytest-watch) in separate terminal for continuous testing
- Concurrent dev setup: Use `concurrently` npm package to run both servers
- Environment variables: `.env` file for configuration (ports, log levels, paths)

---

### 10. Performance Optimization

**Decision**: Async processing, result caching, and progress indicators

**Rationale**:
- Target: <30s processing for documents <5MB, <3s historical retrieval
- Async FastAPI endpoints prevent blocking during OCR/VL processing
- React Query caching reduces database queries for frequently accessed history
- Progress indicators manage user expectations during processing
- SQLite indexes on filter/sort columns enable fast queries

**Alternatives Considered**:
- **Synchronous processing**: Rejected as blocks server for other requests
- **No caching**: Rejected as 3-second retrieval target challenging without cache
- **Pre-loading all results**: Rejected due to memory constraints with large result sets

**Implementation Notes**:
- `BackgroundTasks` for async OCR/VL execution
- SQLite indexes: `CREATE INDEX idx_timestamp ON test_sessions(timestamp)`
- Frontend: React Query with 5-minute stale time for history data
- Pagination for history list (20 results per page) if dataset grows
- Lazy loading of images/results in comparison view

---

## Technical Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| PaddleOCR GPU dependency unavailable | High - No processing capability | Provide both GPU and CPU requirements files, auto-detect at runtime |
| Large documents exceed 30s target | Medium - Poor UX | Implement timeout with partial results, warn users about large files |
| SQLite locking under concurrent writes | Medium - Failed saves | Use WAL mode, implement retry logic, acceptable for 5-10 users |
| Frontend bundle size with shadcn/ui | Low - Slow initial load | Tree-shaking, code splitting, acceptable for local deployment |
| safetensors version compatibility | High - VL engine failure | Pin exact version (0.7.0rc0), test in CI, document version requirement |

---

## Open Questions (To Be Resolved in Phase 1)

1. **Deployment packaging**: Docker container or local installation? (Recommendation: Docker for reproducibility)
2. **Multi-page PDF handling**: Process all pages or first page only? (Default: first page, with option to select)
3. **Progress granularity**: Real-time progress updates or simple loading state? (Start simple: loading state only)
4. **Result comparison UI**: Side-by-side panels or tabbed view? (Phase 1 design decision)
5. **Export filename convention**: Timestamp-based or user-selectable? (Default: `export_{timestamp}.json`)

These will be addressed during Phase 1 design when creating contracts and data models.
