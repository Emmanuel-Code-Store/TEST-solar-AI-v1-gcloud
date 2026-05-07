# Solar AI - Comprehensive Project Documentation

This document serves as the single source of truth for the **Solar AI** project—an AI-powered solar panel fault detection and classification system. It covers all product, technical, and operational aspects of the system.

---

## 🟦 1. Product & Business Documentation

### 1.1 Product Requirements Document (PRD)
**Problem Statement:** Solar panel farms and individual owners struggle to manually inspect panels for damages, environmental blockages (snow, dust, bird-drops), or electrical issues, leading to reduced energy output and high maintenance costs.
**Objectives & Goals:** 
- Provide an automated, AI-driven image classification system to instantly detect the condition of solar panels.
- Reduce manual inspection time by 80%.
- Maintain an AI classification accuracy above 90% for 7 distinct panel conditions.
**Target Users:** Solar farm operators, residential solar owners, maintenance technicians.
**Features (High-level):**
- User authentication (Standard & OAuth).
- Image upload and real-time AI classification.
- Webcam-based live classification.
- Historical analysis tracking.
**Success Metrics (KPIs):** 
- Number of images processed per week.
- Model classification accuracy (Target: >95%).
- User retention and regular usage tracking.

### 1.2 Product Strategy / Vision Doc
**Vision Statement:** To become the industry standard for automated, computer-vision-based solar utility maintenance and monitoring.
**Market Positioning:** A developer-friendly, highly accurate, and open-loop tool that bridges the gap between deep learning and accessible web interfaces for renewable energy.
**Competitive Analysis:** Unlike basic hardware sensors, Solar AI provides visual proof and categorizes the exact issue (e.g., Bird-drop vs. Electrical Damage) without needing proprietary IoT hardware.
**Roadmap:**
- *Q1:* Core API, Model V2 integration, Basic UI.
- *Q2:* Real-time video stream classification, mobile-responsive UI enhancements.
- *Q3:* Drone integration API for large-scale farm scanning.

### 1.3 Business Requirements Document (BRD)
**Stakeholders:** Product Owner, Lead AI Researcher, Lead Full-Stack Engineer.
**Business Goals:** Monetize the API for enterprise solar farms while providing a freemium web interface for residential users.
**Constraints:** Operations must be highly efficient as deep learning inference requires compute resources. Must run containerized.
**ROI Expectations:** Expected to reduce operational maintenance costs for B2B clients by up to 40% within the first year of deployment.

### 1.4 User Personas
**1. Maintenance Tech ("Tim")**
- *Pain Points:* Spending hours walking through solar arrays to find a single faulty panel.
- *Goals:* Instantly know which panels need cleaning vs. electrical repair.
- *Behavior:* Will likely use the app via a mobile device or tablet out in the field.

**2. System Admin ("Sarah")**
- *Pain Points:* Managing user access and monitoring system health.
- *Goals:* Ensure the API is running smoothly and track user history.

### 1.5 User Journey / User Flow
1. **Onboarding:** User visits `index.html` -> Signs up via Google/GitHub or standard email -> Receives JWT.
2. **Core Loop:** User navigates to `analyse.html` -> Uploads panel image -> Backend `api/v1/analysis/classify` processes image -> UI displays the condition and confidence score.
3. **Review:** User views past classifications via the history endpoint to track degradation or cleaning cycles.

---

## 🟩 2. Design Documentation

### 2.1 UX/UI Design Specs
- **Wireframes/Mockups:** Standardized clean interface prioritizing the image upload area and clear, color-coded status alerts (e.g., Red for Damage, Green for Clean).
- **Design System:** 
  - *Colors:* Deep Blue (Primary), White (Background), Status colors (Success, Warning, Danger).
  - *Typography:* Modern Sans-serif (e.g., Inter or Roboto).
- **Accessibility:** High contrast text, ARIA labels on forms, and keyboard-navigable upload fields.

### 2.2 Design System Documentation
- **Components:** 
  - `Button-Primary`: Used for main actions like "Analyze".
  - `Auth-Card`: Centered flexbox card used for Login, Signup, OTP.
  - `Result-Badge`: Dynamic colored badge mapping to the 7 AI classes.

---

## 🟨 3. Technical Documentation (Core)

### 3.1 Software Architecture Document (SAD)
**System Overview:** A monolithic, horizontally scalable FastAPI backend that serves a static frontend, connects to a PostgreSQL database, and loads a TensorFlow Keras model into memory for fast inference.
**Tech Stack:** 
- *Backend:* Python 3.11+, FastAPI, SQLAlchemy, Pydantic, Authlib.
- *ML:* TensorFlow/Keras (`DEV-solar_panel_model-v2.h5`).
- *Database:* PostgreSQL (hosted on Neon).
- *Frontend:* Vanilla HTML/JS/CSS.
- *Infrastructure:* Docker.

### 3.2 API Documentation (OpenAPI / Swagger)
*Available interactively at `http://localhost:8080/docs`*
- **Base Path:** `/api/v1/`
- **Authentication:** `POST /auth/token` (Returns JWT Bearer token).
- **Image Analysis:** `POST /analysis/classify` (Accepts multipart/form-data image, returns `predicted_class` mapped from 7 categories and `confidence`).
- **User History:** `GET /user/analyse-history` (Returns array of past analyses).

### 3.3 Database Design Document
**Schema & Tables:**
- `users`: `id` (PK), `fullname`, `username` (Unique), `hashed_password`, `email` (Unique), `is_active`, `role`.
- `historical_analysis`: `id` (PK), `user_id` (FK -> users.id), `date`, `image_name`, `predicted_class`, `confidence`, `time_elapsed`.
**Relationships:** 1-to-Many (`users` to `historical_analysis`).

### 3.4 Technical Design Document (TDD)
**Feature Overview: Image Classification Pipeline**
- *Approach:* When an image hits `/classify`, it is validated, resized to 224x224 RGB, normalized, and passed to the Keras model `predict()` function.
- *Edge Cases:* Corrupted image uploads, non-image files, rate limiting.
- *Dependencies:* `python-multipart`, `tensorflow`, `Pillow`.

### 3.5 Infrastructure / DevOps Documentation
- **Docker Setup:** Contains a `Dockerfile` that installs requirements, exposes port 8080, and runs `uvicorn`.
- **Environment Configs:** Relies on `.env` file containing `DATABASE_URL`, `SECRET_KEY`, `MODEL_FILE_ID`, OAuth credentials, and SMTP configs.

### 3.6 Security Documentation
- **Authentication:** OAuth2 with Password Flow generating JWT access tokens. Google and GitHub OAuth supported via `Authlib`.
- **Data Protection:** Passwords securely hashed using `passlib(bcrypt)`. Protected routes require verified stateless JWT tokens. CORS configured restrictively.
- **Threat Model:** Endpoints vulnerable to massive file upload DDoS. Mitigated via API rate limits and file size constraints (to be implemented).

---

## 🟧 4. Development Process Documentation

### 4.1 Jira Ticketing Structure
- **Epic:** e.g., "Real-time Video Analysis System"
- **Story:** e.g., "As a user, I want to use my webcam to classify panels live so I don't have to take photos manually."
- **Task:** "Implement `/api/v1/analysis/webcam-classify` endpoint."

### 4.2 Coding Standards / Style Guide
- **Python:** Follow PEP 8. Use standard Type Hints (`def function(data: dict) -> str:`).
- **Structure:** Domain-driven directory layout (`app/api/`, `app/core/`, `app/services/`, `app/schemas/`).
- **Frontend:** Vanilla JS must be modular. Use `const` and `let`, avoid `var`. Fetch API wrapper for all backend calls.

### 4.3 Git Workflow Documentation
- **Branch Strategy:** Trunk-based development. Feature branches branched from `main`.
- **PR Rules:** Must pass Pytest suite and require at least 1 code review approval.
- **Commit Format:** Conventional Commits (`feat: add webcam schema`, `fix: resolve auth 401 loop`, `docs: update readme`).

---

## 🟥 5. Testing Documentation

### 5.1 Test Plan
**Scope:** API endpoints (Auth, User, Analysis), Database models, and ML Model inference accuracy.
**Types:** Unit tests (Services/Models), Integration tests (API routing), E2E tests.
**Tools:** `pytest`, `pytest-cov`, `httpx` (for FastAPI TestClient).

### 5.2 Test Cases Document
- *TC-01 (Auth):* Submit correct credentials to `/api/v1/auth/token` -> Expect 200 OK + JWT.
- *TC-02 (Analysis):* Upload a known 'Dusty' panel image to `/api/v1/analysis/classify` -> Expect 200 OK, `predicted_class == 'Dusty'`, Confidence > 0.80.
- *TC-03 (Security):* Access `/user/analyse-history` without token -> Expect 401 Unauthorized.

### 5.3 QA / Bug Tracking Process
- Bugs are logged in the issue tracker mapping to specific micro-versions.
- Fixes must include a regression test in `tests/test_api.py` to prevent recurrence.

---

## 🟪 6. Release & Operations Documentation

### 6.1 Release Notes
**Current Release:** v1.0.0
- *New Features:* Complete async API redesign, PostgreSQL Neon DB integration, JWT & OAuth integration, 7-class Keras AI model loaded into memory, Vanilla JS frontend sync.
- *Bug Fixes:* Fixed 404 endpoint routing mismatches between frontend and backend.

### 6.2 Deployment Guide
**Local Deployment:**
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env # (And fill in variables)
./start.sh
```
**Production Deployment:**
```bash
docker build -t solar-ai .
docker run -p 8080:8080 --env-file .env solar-ai
```

### 6.3 Runbook / Operations Guide
- **Monitoring:** API health checked via `/health` endpoint.
- **Incident Handling:** If the AI model fails to load, verify the Google Drive `MODEL_FILE_ID` in `.env`. If the DB connection drops, check Neon dashboard and restart the container.

---

## 🟫 7. User & External Documentation

### 7.1 User Manual / Help Docs
1. **Accessing the System:** Go to the home page and click "Login" or "Sign Up".
2. **Uploading an Image:** Navigate to the Dashboard, click "Upload Image", select a clear photo of your solar panel.
3. **Reading Results:** The system will output the condition (e.g., "Clean" or "Physical-Damage"). A confidence percentage indicates the AI's certainty.
4. **History:** View past logs in the "History" tab to track panel degradation over months.

### 7.2 API Consumer Docs
External integrators can use our API logic directly:
- **Auth:** Standard OAuth2 Password Bearer implementation. Send `username`/`password` in `x-www-form-urlencoded` format to `/api/v1/auth/token`.
- **Classification:** Requires Bearer Token. POST `multipart/form-data` with `file` key containing the image binary to `/api/v1/analysis/classify`.

---

## 🟨 8. Optional Documentation

### 8.1 RFC (Request for Comments)
**Proposal:** "Migrating from Keras to ONNX Runtime for Inference"
- *Context:* Keras/TensorFlow dependencies are heavy (~1GB+).
- *Solution:* Convert `.h5` model to `.onnx`. Use `onnxruntime` for inference.
- *Expected Impact:* Docker image size reduced by 60%, inference latency improved by 20%. Awaiting team feedback.

### 8.2 Postmortem Document
**(Template for future use)**
- *Incident:* [Date] API Downtime
- *Root Cause:* Database connection pool exhaustion due to missing `db.close()` in a specific route dependency.
- *Fix:* Implemented `try...finally` block in `get_db()` dependency injection to ensure session closure.
- *Prevention:* Added load testing to CI/CD pipeline to catch connection leaks early.
