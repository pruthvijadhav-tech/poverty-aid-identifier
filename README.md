# Poverty Aid Identifier

An **independent student-developed civic-tech prototype** (not an official government portal) that helps citizens in India discover potentially relevant Central and Maharashtra welfare schemes in **English, Hindi, and Marathi**, with transparent rule-based prioritisation, official document checklists, verification references, and an offline-capable PWA.

## Key Capabilities (Verified)

- **Multilingual interface** — English, Hindi, and Marathi
- **Deterministic Need Score (0–225, 10 parameters)** — Transparent Python rule engine (including `widow_status` +15). It is an internal assistance indicator — *not* calculated by Gemini and *not* an official poverty classification.
- **23 Active / Recommendable Schemes** — Central + Maharashtra entries managed via `scheme_verification.py` (27 total registry entries: 8 primary-verified, 4 verified-with-chain, 9 partially verified, 2 programme/policy, 3 duplicates excluded, 1 closed scheme `saubhagya` blocked from recommendations).
- **Gemini AI Case Worker (Optional)** — Uses `gemini-3.5-flash` grounded dynamically in the active scheme registry for natural-language intake, multilingual guidance, and in-memory document OCR (falls back gracefully when no API key is configured).
- **Application Preparation Only** — `/apply/<scheme_key>` generates printable preparation worksheets and official portal links; it does *not* submit applications to any government authority.
- **Outcome & Grievance Tracking** — `/track-outcome` (self-reported outcome tracking) and `/track` (complaint tracking backed by a SHA-256 hash-chained `audit_ledger`).
- **Offline PWA Sync** — `static/offline-scoring.js` is generated directly from the canonical Python registry via `scripts/sync_offline_data.py`.

## Tech Stack

- **Backend:** Python, Flask, Gunicorn
- **Database:** SQLite (WAL mode + busy timeout)
- **Frontend:** HTML, CSS, JavaScript, Leaflet.js + OpenStreetMap
- **AI (optional):** Google Gemini (`google-genai`, `gemini-3.5-flash`)
- **Security:** Salted Werkzeug password hashing, session CSRF tokens, role-based admin access, upload MIME/extension/size validation, escaped map popups, env-var secrets

## Environment Variables

- `SECRET_KEY` — Required in production (`RENDER=true` or `FLASK_ENV=production`)
- `GEMINI_API_KEY` — Optional; enables live Gemini chat and in-memory OCR
- `ADMIN_PASSWORD`, `PRUTHVI_PASSWORD`, `OFFICER1_PASSWORD`, `OFFICER2_PASSWORD` — Optional; only needed to seed initial admin/officer accounts when setting up a fresh DB
- `ENABLE_KEEP_ALIVE` — Optional (`false` by default)

## Setup & Tests

```bash
git clone https://github.com/pruthvijadhav-tech/poverty-aid-identifier.git
cd poverty-aid-identifier
pip install -r requirements.txt

# Regenerate offline scoring bundle from canonical Python registry
python scripts/sync_offline_data.py

# Run test suite
pytest -q

# Start locally
python app.py
```

## Important Limitations

- Not affiliated with the Government of India or Government of Maharashtra.
- Official eligibility is determined solely by the concerned government department.
- Public complaint and outcome trackers are prototype-local databases and are not connected to government portals.
- Synthetic ML training script (`ml_scoring.py`) is archived and disabled; it is not trained on real NFHS-5 microdata.
