# Data Model: Paddle OCR/VL Comparison Platform

**Date**: 2025-11-07  
**Feature**: 001-paddle-ocr-demo  
**Phase**: Phase 1 - Design & Contracts

## Entity-Relationship Overview

```
Document (1) ──────────────> (1) TestSession
                                    │
                                    ├──> (1) OCRResult
                                    │
                                    └──> (1) VLResult
```

## Entities

### 1. Document

Represents an uploaded file that will be processed by OCR and VL engines.

**Attributes**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Not Null | Unique identifier |
| `filename` | String(255) | Not Null | Original filename from upload |
| `file_path` | String(512) | Not Null, Unique | Relative path to stored file |
| `file_size` | Integer | Not Null | Size in bytes (max 10MB = 10485760) |
| `mime_type` | String(50) | Not Null | MIME type (image/png, image/jpeg, application/pdf) |
| `uploaded_at` | DateTime | Not Null, Default: UTC now | Upload timestamp |
| `checksum` | String(64) | Not Null | SHA256 hash for integrity verification |

**Validation Rules**:
- `file_size` ≤ 10485760 bytes (10MB limit per FR-015)
- `mime_type` IN ('image/png', 'image/jpeg', 'image/jpg', 'application/pdf') per FR-001
- `filename` sanitized to prevent path traversal attacks
- `file_path` must be within designated upload directory

**Indexes**:
- Primary key on `id`
- Index on `uploaded_at` for chronological queries

---

### 2. TestSession

Represents a single document processing event with results from both engines.

**Attributes**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Not Null | Unique identifier |
| `document_id` | UUID | Foreign Key, Not Null | References Document.id |
| `status` | Enum | Not Null | Processing status (queued, processing, completed, partial, failed) |
| `created_at` | DateTime | Not Null, Default: UTC now | Session creation timestamp |
| `started_at` | DateTime | Nullable | Processing start time |
| `completed_at` | DateTime | Nullable | Processing completion time |
| `total_duration` | Float | Nullable | Total processing time in seconds |
| `error_message` | Text | Nullable | Error details if status is failed |

**Enum: Status**:
- `queued`: Upload completed, processing not started
- `processing`: Currently being processed
- `completed`: Both OCR and VL succeeded
- `partial`: One engine succeeded, one failed (per clarification)
- `failed`: Both engines failed

**Validation Rules**:
- `started_at` ≥ `created_at` when not null
- `completed_at` ≥ `started_at` when not null
- `total_duration` = `completed_at` - `started_at` when both exist
- `status` = 'partial' implies exactly one of (OCRResult, VLResult) has error
- `status` = 'failed' implies both have errors or processing crashed

**Indexes**:
- Primary key on `id`
- Foreign key index on `document_id`
- Index on `created_at` for history filtering (FR-014)
- Index on `status` for filtering failed/partial sessions

**Relationships**:
- One-to-one with Document (via `document_id`)
- One-to-one with OCRResult (via TestSession.id)
- One-to-one with VLResult (via TestSession.id)

---

### 3. OCRResult

Contains output from PaddleOCR engine processing.

**Attributes**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Not Null | Unique identifier |
| `session_id` | UUID | Foreign Key, Not Null, Unique | References TestSession.id |
| `processing_time` | Float | Nullable | Processing duration in seconds |
| `extracted_text` | Text | Nullable | Full extracted text content |
| `structured_data` | JSON | Nullable | OCR output structure (boxes, confidence, layout) |
| `confidence_score` | Float | Nullable | Average confidence (0.0 to 1.0) |
| `character_count` | Integer | Nullable | Total characters extracted |
| `error` | Text | Nullable | Error message if processing failed |
| `engine_version` | String(50) | Not Null | PaddleOCR version used |
| `processed_at` | DateTime | Not Null, Default: UTC now | Processing timestamp |

**JSON Structure for `structured_data`**:
```json
{
  "boxes": [
    {
      "text": "extracted text",
      "confidence": 0.95,
      "coordinates": [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
    }
  ],
  "layout": {
    "orientation": "horizontal",
    "text_direction": "ltr"
  }
}
```

**Validation Rules**:
- `confidence_score` BETWEEN 0.0 AND 1.0 when not null
- `processing_time` ≥ 0 when not null
- `character_count` ≥ 0 when not null
- If `error` is not null, other fields (except `session_id`, `processed_at`, `engine_version`) should be null
- `structured_data` validated against JSON schema if present

**Indexes**:
- Primary key on `id`
- Unique foreign key index on `session_id`

---

### 4. VLResult

Contains output from PaddleOCR VL (Vision-Language) engine processing.

**Attributes**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | Primary Key, Not Null | Unique identifier |
| `session_id` | UUID | Foreign Key, Not Null, Unique | References TestSession.id |
| `processing_time` | Float | Nullable | Processing duration in seconds |
| `extracted_text` | Text | Nullable | Full extracted text with markdown formatting |
| `structured_data` | JSON | Nullable | VL output structure (tables, images, formulas) |
| `confidence_score` | Float | Nullable | Average confidence (0.0 to 1.0) |
| `character_count` | Integer | Nullable | Total characters extracted |
| `table_count` | Integer | Nullable | Number of tables detected |
| `image_count` | Integer | Nullable | Number of images detected |
| `error` | Text | Nullable | Error message if processing failed |
| `engine_version` | String(50) | Not Null | PaddleOCR VL version used |
| `processed_at` | DateTime | Not Null, Default: UTC now | Processing timestamp |

**JSON Structure for `structured_data`**:
```json
{
  "tables": [
    {
      "html": "<table>...</table>",
      "markdown": "| col1 | col2 |\n|------|------|",
      "confidence": 0.92
    }
  ],
  "images": [
    {
      "path": "relative/path/to/extracted_image.png",
      "caption": "detected caption",
      "type": "figure"
    }
  ],
  "formulas": [
    {
      "latex": "E = mc^2",
      "confidence": 0.88
    }
  ],
  "layout": {
    "sections": ["title", "abstract", "body"],
    "reading_order": [0, 1, 2, 3]
  }
}
```

**Validation Rules**:
- `confidence_score` BETWEEN 0.0 AND 1.0 when not null
- `processing_time` ≥ 0 when not null
- `character_count`, `table_count`, `image_count` ≥ 0 when not null
- If `error` is not null, other fields (except `session_id`, `processed_at`, `engine_version`) should be null
- `structured_data` validated against JSON schema if present

**Indexes**:
- Primary key on `id`
- Unique foreign key index on `session_id`

---

## Aggregated Views (Not Stored)

### PerformanceMetrics

Computed on-demand from OCRResult and VLResult for comparison display (FR-004, FR-012).

**Computed Fields**:

| Field | Source | Description |
|-------|--------|-------------|
| `ocr_processing_time` | OCRResult.processing_time | OCR engine duration |
| `vl_processing_time` | VLResult.processing_time | VL engine duration |
| `ocr_confidence` | OCRResult.confidence_score | OCR average confidence |
| `vl_confidence` | VLResult.confidence_score | VL average confidence |
| `ocr_char_count` | OCRResult.character_count | Characters extracted by OCR |
| `vl_char_count` | VLResult.character_count | Characters extracted by VL |
| `ocr_status` | "success" if no error else "failed" | OCR processing outcome |
| `vl_status` | "success" if no error else "failed" | VL processing outcome |
| `faster_engine` | Comparison of processing times | Which engine was faster |
| `more_confident_engine` | Comparison of confidence scores | Which engine more confident |

---

## State Transitions

### TestSession Status Flow

```
[Upload] → queued
           │
           ↓
         processing ──┬──> completed (both succeeded)
           │          │
           │          ├──> partial (one succeeded, per clarification)
           │          │
           │          └──> failed (both failed)
           │
           └──> failed (processing crashed)
```

**Transition Rules**:
1. Initial state: `queued` upon document upload
2. `queued` → `processing`: When background task starts
3. `processing` → `completed`: Both OCRResult and VLResult have no errors
4. `processing` → `partial`: Exactly one result has error (FR-016 clarification)
5. `processing` → `failed`: Both results have errors OR uncaught exception
6. No transitions allowed from terminal states (`completed`, `partial`, `failed`)

---

## Database Schema (SQLite)

```sql
-- Documents table
CREATE TABLE documents (
    id TEXT PRIMARY KEY,  -- UUID as text
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(512) NOT NULL UNIQUE,
    file_size INTEGER NOT NULL CHECK(file_size > 0 AND file_size <= 10485760),
    mime_type VARCHAR(50) NOT NULL CHECK(mime_type IN ('image/png', 'image/jpeg', 'image/jpg', 'application/pdf')),
    uploaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    checksum VARCHAR(64) NOT NULL
);

CREATE INDEX idx_documents_uploaded_at ON documents(uploaded_at);

-- Test sessions table
CREATE TABLE test_sessions (
    id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL CHECK(status IN ('queued', 'processing', 'completed', 'partial', 'failed')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    total_duration REAL,
    error_message TEXT,
    CHECK(started_at IS NULL OR started_at >= created_at),
    CHECK(completed_at IS NULL OR completed_at >= started_at)
);

CREATE INDEX idx_test_sessions_document_id ON test_sessions(document_id);
CREATE INDEX idx_test_sessions_created_at ON test_sessions(created_at);
CREATE INDEX idx_test_sessions_status ON test_sessions(status);

-- OCR results table
CREATE TABLE ocr_results (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL UNIQUE REFERENCES test_sessions(id) ON DELETE CASCADE,
    processing_time REAL CHECK(processing_time IS NULL OR processing_time >= 0),
    extracted_text TEXT,
    structured_data TEXT,  -- JSON stored as text
    confidence_score REAL CHECK(confidence_score IS NULL OR (confidence_score >= 0.0 AND confidence_score <= 1.0)),
    character_count INTEGER CHECK(character_count IS NULL OR character_count >= 0),
    error TEXT,
    engine_version VARCHAR(50) NOT NULL,
    processed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX idx_ocr_results_session_id ON ocr_results(session_id);

-- VL results table
CREATE TABLE vl_results (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL UNIQUE REFERENCES test_sessions(id) ON DELETE CASCADE,
    processing_time REAL CHECK(processing_time IS NULL OR processing_time >= 0),
    extracted_text TEXT,
    structured_data TEXT,  -- JSON stored as text
    confidence_score REAL CHECK(confidence_score IS NULL OR (confidence_score >= 0.0 AND confidence_score <= 1.0)),
    character_count INTEGER CHECK(character_count IS NULL OR character_count >= 0),
    table_count INTEGER CHECK(table_count IS NULL OR table_count >= 0),
    image_count INTEGER CHECK(image_count IS NULL OR image_count >= 0),
    error TEXT,
    engine_version VARCHAR(50) NOT NULL,
    processed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX idx_vl_results_session_id ON vl_results(session_id);

-- Enable WAL mode for better concurrent access
PRAGMA journal_mode=WAL;
```

---

## Data Retention Policy

Per requirements (30-day retention):

1. **Automatic Cleanup**: Daily job removes test sessions older than 30 days
2. **Cascade Delete**: Foreign key constraints ensure related documents, OCR, and VL results are removed
3. **File Cleanup**: Physical files in `data/uploads/` and `data/results/` deleted after database cleanup
4. **Audit Log**: Log all deletions for debugging (separate from main application log)

**Cleanup Query**:
```sql
DELETE FROM test_sessions 
WHERE created_at < datetime('now', '-30 days');

-- Cascade will auto-delete related documents, ocr_results, vl_results
```

---

## Example Data Flow

### Upload → Process → Store

1. **Upload Request**:
   ```json
   POST /api/upload
   Content-Type: multipart/form-data
   
   file: [binary data]
   ```

2. **Document Created**:
   ```json
   {
     "id": "550e8400-e29b-41d4-a716-446655440000",
     "filename": "invoice.pdf",
     "file_path": "data/uploads/550e8400.../invoice.pdf",
     "file_size": 2048576,
     "mime_type": "application/pdf",
     "uploaded_at": "2025-11-07T10:30:00Z",
     "checksum": "abc123..."
   }
   ```

3. **TestSession Created** (status: queued):
   ```json
   {
     "id": "660e8400-e29b-41d4-a716-446655440001",
     "document_id": "550e8400-e29b-41d4-a716-446655440000",
     "status": "queued",
     "created_at": "2025-11-07T10:30:01Z"
   }
   ```

4. **Background Processing Starts** (status: processing)

5. **OCRResult Stored**:
   ```json
   {
     "id": "770e8400-e29b-41d4-a716-446655440002",
     "session_id": "660e8400-e29b-41d4-a716-446655440001",
     "processing_time": 12.5,
     "extracted_text": "Invoice\nTotal: $500.00",
     "confidence_score": 0.95,
     "character_count": 23,
     "engine_version": "3.3.1"
   }
   ```

6. **VLResult Stored** (with error - partial success scenario):
   ```json
   {
     "id": "880e8400-e29b-41d4-a716-446655440003",
     "session_id": "660e8400-e29b-41d4-a716-446655440001",
     "error": "safetensors model load failed: file not found",
     "engine_version": "3.3.1"
   }
   ```

7. **TestSession Updated** (status: partial):
   ```json
   {
     "id": "660e8400-e29b-41d4-a716-446655440001",
     "status": "partial",
     "started_at": "2025-11-07T10:30:02Z",
     "completed_at": "2025-11-07T10:30:18Z",
     "total_duration": 16.0,
     "error_message": "VL processing failed, OCR succeeded"
   }
   ```

---

## Export Format (JSON)

Per FR-019, historical results exported as JSON with full detail preservation:

```json
{
  "export_metadata": {
    "exported_at": "2025-11-07T12:00:00Z",
    "total_sessions": 42,
    "filters_applied": {
      "date_from": "2025-10-01",
      "date_to": "2025-11-07"
    }
  },
  "sessions": [
    {
      "session_id": "660e8400-e29b-41d4-a716-446655440001",
      "document": {
        "filename": "invoice.pdf",
        "file_size": 2048576,
        "mime_type": "application/pdf",
        "uploaded_at": "2025-11-07T10:30:00Z"
      },
      "status": "partial",
      "created_at": "2025-11-07T10:30:01Z",
      "total_duration": 16.0,
      "ocr_result": {
        "processing_time": 12.5,
        "extracted_text": "Invoice\nTotal: $500.00",
        "confidence_score": 0.95,
        "character_count": 23,
        "structured_data": { /* full JSON */ }
      },
      "vl_result": {
        "error": "safetensors model load failed",
        "processing_time": null
      }
    }
  ]
}
```
