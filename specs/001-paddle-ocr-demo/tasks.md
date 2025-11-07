---
description: "Implementation tasks for Paddle OCR/VL Comparison Platform"
---

# Tasks: Paddle OCR/VL Comparison Platform

**Input**: Design documents from `/specs/001-paddle-ocr-demo/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are included per Constitution requirement for TDD approach. Tests MUST be written before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`
- **Data**: `data/` (created at runtime)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure per constitution requirements

- [ ] T001 Create backend directory structure (src/models, src/services, src/api, src/core, tests)
- [ ] T002 Create frontend directory structure (src/components, src/pages, src/services, src/hooks, tests)
- [ ] T003 Create data directory structure (uploads, results, logs)
- [ ] T004 [P] Initialize backend Python project with requirements.txt in backend/
- [ ] T005 [P] Initialize frontend npm project with package.json in frontend/
- [ ] T006 [P] Create backend/requirements-gpu.txt for paddlepaddle-gpu dependencies
- [ ] T007 [P] Create backend/requirements-cpu.txt for paddlepaddle dependencies
- [ ] T008 [P] Configure ESLint and Prettier for frontend in frontend/.eslintrc.js and frontend/.prettierrc
- [ ] T009 [P] Configure Ruff and Black for backend in backend/pyproject.toml
- [ ] T010 [P] Setup pytest configuration in backend/pytest.ini
- [ ] T011 [P] Setup Vitest configuration in frontend/vite.config.js
- [ ] T012 [P] Create .env.example files for backend and frontend with required variables
- [ ] T013 [P] Configure Git pre-commit hooks for linting in .pre-commit-config.yaml

**Checkpoint**: Project structure complete - development environment ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Core Infrastructure

- [ ] T014 Create database configuration in backend/src/core/database.py with SQLAlchemy setup
- [ ] T015 Create logging configuration in backend/src/core/logging.py with JSON formatter and verbose level
- [ ] T016 Create application configuration in backend/src/core/config.py with environment variables
- [ ] T017 Create database initialization script in backend/src/core/init_db.py with schema creation
- [ ] T018 [P] Define Document model in backend/src/models/document.py with validation rules
- [ ] T019 [P] Define TestSession model in backend/src/models/test_session.py with status enum
- [ ] T020 [P] Define OCRResult model in backend/src/models/ocr_result.py with JSON fields
- [ ] T021 [P] Define VLResult model in backend/src/models/vl_result.py with JSON fields
- [ ] T022 Create database migration with Alembic in backend/alembic/versions/ for initial schema

### Backend API Foundation

- [ ] T023 Create FastAPI application in backend/src/main.py with CORS middleware
- [ ] T024 [P] Create error handling middleware in backend/src/core/error_handlers.py
- [ ] T025 [P] Create logging middleware in backend/src/core/middleware.py for request/response logging
- [ ] T026 [P] Create file validation utilities in backend/src/core/validators.py (MIME type, size checks)
- [ ] T027 Create health check endpoint in backend/src/api/health.py

### Frontend Foundation

- [ ] T028 Create React app entry point in frontend/src/main.jsx with routing setup
- [ ] T029 [P] Create API client configuration in frontend/src/services/api.js with Axios instance
- [ ] T030 [P] Setup React Router in frontend/src/App.jsx with Dashboard and History routes
- [ ] T031 [P] Create shadcn/ui component imports in frontend/src/components/ui/
- [ ] T032 [P] Create error boundary component in frontend/src/components/ErrorBoundary.jsx
- [ ] T033 [P] Create loading component in frontend/src/components/Loading.jsx

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Upload and Process Documents (Priority: P1) 🎯 MVP

**Goal**: Enable testers to upload documents and receive OCR and VL processing results side-by-side

**Independent Test**: Upload a single document (PNG/JPG/PDF) and verify both OCR and VL results are displayed with comparison metrics

### Tests for User Story 1 (TDD - Write First)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T034 [P] [US1] Contract test for document upload endpoint in backend/tests/contract/test_upload_api.py
- [ ] T035 [P] [US1] Contract test for session retrieval endpoint in backend/tests/contract/test_session_api.py
- [ ] T036 [P] [US1] Unit test for OCR service in backend/tests/unit/test_ocr_service.py
- [ ] T037 [P] [US1] Unit test for VL service in backend/tests/unit/test_vl_service.py
- [ ] T038 [P] [US1] Unit test for storage service in backend/tests/unit/test_storage_service.py
- [ ] T039 [P] [US1] Integration test for upload-process-retrieve flow in backend/tests/integration/test_upload_flow.py
- [ ] T040 [P] [US1] Frontend unit test for UploadForm component in frontend/tests/unit/UploadForm.test.jsx
- [ ] T041 [P] [US1] Frontend unit test for ResultsView component in frontend/tests/unit/ResultsView.test.jsx

### Backend Implementation for User Story 1

- [ ] T042 [P] [US1] Implement storage service in backend/src/services/storage_service.py (save files, create DB records)
- [ ] T043 [P] [US1] Implement OCR service in backend/src/services/ocr_service.py using PaddleOCR SDK
- [ ] T044 [P] [US1] Implement VL service in backend/src/services/vl_service.py using PaddleOCR VL SDK
- [ ] T045 [US1] Create processing orchestration service in backend/src/services/processing_service.py (coordinates OCR+VL, handles partial failures)
- [ ] T046 [US1] Implement upload endpoint in backend/src/api/upload.py with file validation and background task
- [ ] T047 [US1] Implement session retrieval endpoint in backend/src/api/sessions.py (GET /api/sessions/{id})
- [ ] T048 [US1] Add verbose logging to all US1 services and endpoints
- [ ] T049 [US1] Implement partial failure handling in processing service per clarification
- [ ] T050 [US1] Add retry endpoint in backend/src/api/sessions.py (POST /api/sessions/{id}/retry)

### Frontend Implementation for User Story 1

- [ ] T051 [P] [US1] Create useUpload custom hook in frontend/src/hooks/useUpload.js
- [ ] T052 [P] [US1] Create upload service in frontend/src/services/uploadService.js
- [ ] T053 [US1] Implement UploadForm component in frontend/src/components/UploadForm.jsx with drag-drop
- [ ] T054 [US1] Implement progress indicator in frontend/src/components/ProgressIndicator.jsx
- [ ] T055 [US1] Implement ResultsView component in frontend/src/components/ResultsView.jsx (side-by-side display)
- [ ] T056 [US1] Implement ComparisonPanel component in frontend/src/components/ComparisonPanel.jsx
- [ ] T057 [US1] Create Dashboard page in frontend/src/pages/Dashboard.jsx (combines Upload + Results)
- [ ] T058 [US1] Implement error display with retry button in frontend/src/components/ErrorDisplay.jsx per clarification
- [ ] T059 [US1] Add file validation on frontend (size, MIME type) before upload

**Checkpoint**: At this point, User Story 1 (MVP) should be fully functional - upload, process, view results

---

## Phase 4: User Story 2 - Compare Performance Metrics (Priority: P2)

**Goal**: Display performance metrics (processing time, confidence scores) to enable data-driven comparison

**Independent Test**: Process a document and verify processing times, confidence scores, and character counts are displayed for both engines

### Tests for User Story 2 (TDD - Write First)

- [ ] T060 [P] [US2] Unit test for performance metrics calculation in backend/tests/unit/test_metrics_service.py
- [ ] T061 [P] [US2] Frontend unit test for MetricsPanel component in frontend/tests/unit/MetricsPanel.test.jsx

### Implementation for User Story 2

- [ ] T062 [P] [US2] Create metrics calculation service in backend/src/services/metrics_service.py
- [ ] T063 [US2] Extend session endpoint to include performance_metrics field in backend/src/api/sessions.py
- [ ] T064 [US2] Implement MetricsPanel component in frontend/src/components/MetricsPanel.jsx
- [ ] T065 [US2] Add metrics visualization (faster engine, more confident engine) in frontend/src/components/MetricsComparison.jsx
- [ ] T066 [US2] Integrate MetricsPanel into ResultsView in frontend/src/components/ResultsView.jsx
- [ ] T067 [US2] Add aggregated statistics display for multiple documents in frontend/src/components/AggregatedStats.jsx

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - upload + metrics

---

## Phase 5: User Story 3 - Store and Retrieve Test Results (Priority: P3)

**Goal**: Persist test results and enable retrieval of past sessions with all data intact

**Independent Test**: Process documents, close application, reopen, and verify all past results are loadable

### Tests for User Story 3 (TDD - Write First)

- [ ] T068 [P] [US3] Integration test for persistence in backend/tests/integration/test_persistence.py
- [ ] T069 [P] [US3] Unit test for session listing in backend/tests/unit/test_session_list.py
- [ ] T070 [P] [US3] Frontend unit test for HistoryList component in frontend/tests/unit/HistoryList.test.jsx

### Implementation for User Story 3

- [ ] T071 [US3] Implement session listing endpoint in backend/src/api/history.py (GET /api/sessions with pagination)
- [ ] T072 [US3] Add filtering logic (date, status, document name) in backend/src/api/history.py
- [ ] T073 [US3] Add sorting logic (created_at, duration, status) in backend/src/api/history.py
- [ ] T074 [US3] Implement document file retrieval endpoint in backend/src/api/documents.py (GET /api/documents/{id}/file)
- [ ] T075 [P] [US3] Create useHistory custom hook in frontend/src/hooks/useHistory.js with React Query caching
- [ ] T076 [P] [US3] Create history service in frontend/src/services/historyService.js
- [ ] T077 [US3] Implement HistoryList component in frontend/src/components/HistoryList.jsx with pagination
- [ ] T078 [US3] Implement HistoryPage in frontend/src/pages/HistoryPage.jsx
- [ ] T079 [US3] Add session detail loading from history in frontend/src/components/SessionDetail.jsx
- [ ] T080 [US3] Implement 30-day retention cleanup job in backend/src/core/cleanup.py

**Checkpoint**: All user stories 1, 2, AND 3 should now work independently - full persistence

---

## Phase 6: User Story 4 - Review Historical Test Data (Priority: P4)

**Goal**: Enable filtering, sorting, and exporting of historical results for analysis

**Independent Test**: Load application with pre-existing test data, filter by date range, sort by duration, export to JSON

### Tests for User Story 4 (TDD - Write First)

- [ ] T081 [P] [US4] Unit test for export service in backend/tests/unit/test_export_service.py
- [ ] T082 [P] [US4] Integration test for export endpoint in backend/tests/integration/test_export_api.py
- [ ] T083 [P] [US4] Frontend unit test for FilterPanel component in frontend/tests/unit/FilterPanel.test.jsx

### Implementation for User Story 4

- [ ] T084 [P] [US4] Create export service in backend/src/services/export_service.py for JSON generation
- [ ] T085 [US4] Implement export endpoint in backend/src/api/export.py (POST /api/export)
- [ ] T086 [US4] Add filter panel component in frontend/src/components/FilterPanel.jsx (date range, status, document type)
- [ ] T087 [US4] Implement export button and download logic in frontend/src/components/ExportButton.jsx
- [ ] T088 [US4] Add sort controls to HistoryList component in frontend/src/components/HistoryList.jsx
- [ ] T089 [US4] Integrate filtering with history endpoint in frontend/src/hooks/useHistory.js

**Checkpoint**: All user stories complete - full platform functionality delivered

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final integration, optimization, and production readiness

### Documentation & Developer Experience

- [ ] T090 [P] Create README.md with setup instructions, tech stack, and quick start
- [ ] T091 [P] Create backend/README.md with API documentation and development guide
- [ ] T092 [P] Create frontend/README.md with component documentation and development guide
- [ ] T093 [P] Document environment variables in .env.example files
- [ ] T094 [P] Create Docker Compose configuration in docker-compose.yml for easy deployment
- [ ] T095 [P] Write deployment guide in DEPLOYMENT.md

### Performance Optimization

- [ ] T096 Add SQLite WAL mode enablement in backend/src/core/init_db.py
- [ ] T097 Add database indexes for filter/sort columns in backend/src/core/init_db.py
- [ ] T098 Implement React Query caching for history data in frontend/src/hooks/useHistory.js
- [ ] T099 Add frontend code splitting in frontend/vite.config.js
- [ ] T100 Implement lazy loading for result images in frontend/src/components/ResultsView.jsx

### Error Handling & Edge Cases

- [ ] T101 [P] Add unsupported file format handling in backend/src/core/validators.py
- [ ] T102 [P] Add file size limit enforcement in backend/src/api/upload.py
- [ ] T103 [P] Add storage capacity checks in backend/src/services/storage_service.py
- [ ] T104 [P] Add timeout handling for long processing in backend/src/services/processing_service.py
- [ ] T105 [P] Add concurrent upload queueing in backend/src/services/processing_service.py
- [ ] T106 [P] Add network error handling with retry in frontend/src/services/api.js

### Testing & Quality Assurance

- [ ] T107 [P] Run full backend test suite and achieve >80% coverage
- [ ] T108 [P] Run full frontend test suite and achieve >80% coverage
- [ ] T109 [P] Perform manual end-to-end testing of all user stories
- [ ] T110 [P] Test with various document types (PNG, JPG, PDF, multi-page)
- [ ] T111 [P] Test concurrent upload scenarios (5 simultaneous uploads)
- [ ] T112 [P] Verify performance targets (<30s processing, <3s retrieval)
- [ ] T113 [P] Validate verbose logging output in data/logs/app.log

### Code Quality & Constitution Compliance

- [ ] T114 Run linters (ESLint, Ruff) and fix all violations
- [ ] T115 Run formatters (Prettier, Black) across entire codebase
- [ ] T116 Review all code for modularization compliance (single responsibility)
- [ ] T117 Verify TDD approach was followed (all tests written before implementation)
- [ ] T118 Review documentation completeness (docstrings, JSDoc)
- [ ] T119 Final constitution compliance check against all 6 principles

---

## Implementation Strategy

### MVP Scope (Deliver First)

**Phase 3: User Story 1 only**
- Upload documents
- Process with OCR and VL
- Display results side-by-side
- Handle partial failures with retry

**Rationale**: User Story 1 is independently testable and provides complete value proposition for business demo

### Incremental Delivery Order

1. **Sprint 1**: Phase 1-2 (Setup + Foundation) + Phase 3 (US1 MVP)
2. **Sprint 2**: Phase 4 (US2 Metrics)
3. **Sprint 3**: Phase 5 (US3 Persistence)
4. **Sprint 4**: Phase 6 (US4 Analysis) + Phase 7 (Polish)

### Parallel Execution Opportunities

**Within Phase 1 (Setup)**:
- T004-T013 can all run in parallel (independent project setup tasks)

**Within Phase 2 (Foundation)**:
- Database models (T018-T021) can run in parallel
- Backend API foundation (T024-T026) can run in parallel  
- Frontend foundation (T029-T033) can run in parallel

**Within Phase 3 (US1)**:
- All test writing tasks (T034-T041) can run in parallel
- Backend services (T042-T044) can run in parallel
- Frontend components without dependencies (T051-T052, T054, T058) can run in parallel

**Within Phase 4 (US2)**:
- T062-T064 can run in parallel after tests complete

**Within Phase 5 (US3)**:
- T071-T074 backend tasks can run in parallel
- T075-T076 frontend tasks can run in parallel

**Within Phase 6 (US4)**:
- T084-T085 backend tasks can run in parallel
- T086-T087 frontend tasks can run in parallel

**Within Phase 7 (Polish)**:
- All documentation tasks (T090-T095) can run in parallel
- All performance tasks (T096-T100) can run in parallel
- All error handling tasks (T101-T106) can run in parallel
- All testing tasks (T107-T113) can run in parallel after implementation complete

---

## Dependencies & Execution Order

### Critical Path (Must Complete in Order)

1. Phase 1 (Setup) → Phase 2 (Foundation) → Phase 3 (US1 MVP)
2. Within each phase: Tests → Implementation → Validation

### User Story Dependencies

- **US1** (Phase 3): No dependencies - can start after Foundation
- **US2** (Phase 4): Depends on US1 (extends results display)
- **US3** (Phase 5): Independent of US1-2 (could be done in parallel with US2)
- **US4** (Phase 6): Depends on US3 (requires persisted data to filter/export)

### Suggested Parallel Tracks

**Track A** (Backend Focus):
- Phase 1 → Phase 2 → Phase 3 Backend → Phase 4 Backend → Phase 5 Backend → Phase 6 Backend

**Track B** (Frontend Focus):
- Phase 1 → Phase 2 → Phase 3 Frontend → Phase 4 Frontend → Phase 5 Frontend → Phase 6 Frontend

**Track C** (Testing Focus):
- Continuous: Write tests for each phase as specifications are defined

---

## Task Summary

**Total Tasks**: 119

**By Phase**:
- Phase 1 (Setup): 13 tasks
- Phase 2 (Foundation): 20 tasks
- Phase 3 (US1 - MVP): 26 tasks
- Phase 4 (US2): 8 tasks
- Phase 5 (US3): 13 tasks
- Phase 6 (US4): 9 tasks
- Phase 7 (Polish): 30 tasks

**By Category**:
- Tests: 20 tasks (TDD requirement)
- Backend: 45 tasks
- Frontend: 30 tasks
- Infrastructure: 13 tasks
- Documentation: 6 tasks
- Quality: 5 tasks

**Parallelizable Tasks**: 67 tasks marked with [P] (56% can run in parallel)

**MVP Scope**: 59 tasks (Phase 1 + Phase 2 + Phase 3)

**Independent Test Criteria**:
- US1: Upload document → View OCR+VL results side-by-side with retry on failure
- US2: Process document → View performance metrics comparison
- US3: Process documents → Close app → Reopen → Load past results
- US4: Load history → Filter by date → Export to JSON

---

## Validation Checklist

✅ All tasks follow checkbox format: `- [ ] [ID] [P?] [Story?] Description with path`
✅ Tasks organized by user story for independent implementation
✅ Each user story has complete test coverage (TDD approach)
✅ Each user story has clear independent test criteria
✅ MVP scope clearly identified (Phase 3 - US1)
✅ Dependencies documented with suggested execution order
✅ Parallel execution opportunities identified (67 parallelizable tasks)
✅ File paths included for all implementation tasks
✅ Constitution compliance (TDD, modularization, development tools)
✅ All 4 user stories from spec.md covered
✅ All entities from data-model.md assigned to user stories
✅ All endpoints from contracts/api.yaml assigned to user stories
