# Architecture, Security & Scalability Assessment

## Current Architecture (Preserved)
- **Web framework:** Python 3 / Flask (`app.py`) served via Gunicorn
- **Database:** SQLite (`reports.db`) with `WAL` journal mode, `timeout=15`, `busy_timeout=5000`
- **Canonical Scheme Registry:** `scheme_verification.py` (27 entries; 23 active/recommendable)
- **Offline Sync:** `scripts/sync_offline_data.py` → `static/offline-scoring.js` (deterministic 10-factor scoring + scheme matching + snapshot date)
- **Document Guidance:** `document_guidance.py` (EN/HI/MR *why needed / where to obtain / if missing*)
- **Optional AI Layer:** Google Gemini (`google-genai`, `gemini-3.5-flash`) strictly for natural-language intake, multilingual guidance, and in-memory OCR — **never** for score calculation
- **Maps:** Leaflet.js + OpenStreetMap (stored DB coordinates preferred; popups HTML-escaped)

## Security & Privacy Review Summary

### Implemented Controls
- Environment-variable `SECRET_KEY` (fails closed in production; ephemeral key in local dev)
- No auto-seeded hardcoded admin/officer passwords (seeded only via env vars)
- Salted Werkzeug password hashing (`pbkdf2`/`scrypt`)
- Session cookies: `HttpOnly`, `SameSite=Lax`, `Secure` in production
- Synchronizer-token CSRF protection (`hmac.compare_digest`) across all 12 browser POST forms
- Role-based authorization (`@role_required('admin', 'superadmin')`) on `/admin`, `/admin/export`, and `/admin/stories/*`
- `POST`-only state changes for story approval/rejection
- Upload validation on `/corruption`: allowlist (`jpg/jpeg/png/webp/pdf`), MIME check, `5 MB` cap, randomized filename prefix
- `MAX_CONTENT_LENGTH = 10 MB` hard cap per request
- XSS mitigations: `escapeHtml()` in Leaflet popups, DOM `textContent` / `createTextNode` in offline results and chatbot UI
- Privacy-by-design: Aadhaar not required, phone optional on `/eligibility`, PII omitted on public `/track`, `/track-outcome`, and `/heatmap`, `/privacy` notice page, in-memory OCR
- Prompt-injection boundaries: `<citizen_message>` tags + registry-grounded system prompt

### Known Security & Deployment Limitations (Honest Disclosure)
- **Not formally audited/certified:** No third-party penetration test or DPDP compliance audit has been conducted.
- **SQLite & ephemeral disk on Render free tier:** Redeploys reset local DB/uploaded files; multi-worker Gunicorn (`--workers 4`) can contend on heavy concurrent writes even with WAL.
- **Per-worker in-memory rate limiter:** `request_counts` dict resets on restart and is not shared across Gunicorn workers.
- **Filesystem Flask-Session:** Works on a single host; multi-instance horizontal scaling requires a shared session store.
- **Legacy tracked files in original git history:** `reports.db` and `.flask_session/` existed in the original commit (`cbcc034`). Before public production launch, untrack runtime artifacts from git (`git rm --cached`) and deploy with fresh env-configured credentials.

## Pragmatic Scalability Roadmap (No Premature Rewrites)
1. **Stage 1 — Current Prototype (Low Cost / Free Tier):** Keep Flask + SQLite WAL + 1–2 Gunicorn workers (`--threads 4`) to avoid SQLite contention; run `scripts/sync_offline_data.py` in CI whenever `scheme_verification.py` changes.
2. **Stage 2 — State & Scheme Expansion:** Move hardcoded `SCHEMES` / `MH_SCHEMES` Python dicts into declarative per-state JSON packs validated by schema + automated parity tests so NGOs/researchers can add schemes without touching Python logic.
3. **Stage 3 — District / Multi-State Pilot:** Migrate SQLite → PostgreSQL (managed free/low-tier), session/rate-limit → Redis, proof uploads → private object storage with signed expiring URLs, and add admin approval queues for volunteer accounts.
4. **Stage 4 — Authorized Government Integrations (Requires Approvals):** Connect official portals/APIs (myScheme, UMANG, DigiLocker, e-KYC) only after formal authorization and data-sharing agreements.
