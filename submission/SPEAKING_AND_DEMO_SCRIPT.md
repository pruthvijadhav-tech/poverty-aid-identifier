# VERSEHACK 1.0 — Slide-Wise Speaking Script & 3-Minute Demo Guide

> **Note:** Replace `[Team Name]`, `[Member Names]`, and `[Institution]` once confirmed. Do **not** deploy the new branch to Render until approved; during a live demo, run locally or clearly disclose which updates are on the local branch vs live Render.

---

## Part 1: Slide-Wise Speaking Script (~3 minutes total)

### Slide 1 — Title & Vision (15 sec)
"Hello judges, we are `[Team Name]`. This is **Poverty Aid Identifier** — a verification-grounded, explainable, multilingual, and offline-capable welfare navigator built for citizens in India who struggle to discover and access government support."

### Slide 2 — The Real Problem (20 sec)
"Millions of eligible families miss out on welfare benefits not because schemes don't exist, but because eligibility rules are fragmented across Central and State portals, written in complex legal language, and require online access. Worse, generic chatbots can recommend outdated or closed schemes, and fake submission flows confuse citizens."

### Slide 3 — Our Proposed Solution (25 sec)
"We built an independent civic-tech prototype — **not** a government portal — that guides a citizen in English, Hindi, or Marathi from a minimal intake with no Aadhaar required and optional phone number, to a transparent 10-parameter Need Score, verified scheme matches, actionable document recovery guidance, and printable preparation worksheets."

### Slide 4 — Innovation & Uniqueness (25 sec)
"What separates us from a typical 'AI chatbot' is our **canonical machine-readable verification registry** covering 27 Central and Maharashtra entries — 23 active and 4 blocked. For example, closed schemes like *Saubhagya* are automatically excluded, duplicates like *Ayushman* resolve to *AB-PMJAY*, and outdated pension figures like *Shravan Bal* are updated to the GR-verified ₹1,500/month."

### Slide 5 — Technology Stack & Working Methodology (25 sec)
"We draw a strict architectural boundary between rules and AI. **Deterministic Python** handles the 0–225 Need Score and eligibility gating. **Google Gemini (`gemini-3.5-flash`)** is optional and strictly grounded in our verified registry for natural-language intake, multilingual guidance, and in-memory OCR. We run on Flask, SQLite WAL, Leaflet + OpenStreetMap, and a synced PWA service worker."

### Slide 6 — Feasibility & Scalability (20 sec)
"The entire prototype uses free, open-source infrastructure — zero MongoDB Atlas or paid APIs required — backed by **91 passing automated tests**, including Node.js online/offline parity checks. To scale nationally, scheme rules move into declarative per-state JSON packs, SQLite moves to PostgreSQL with Redis, and official portal APIs require formal government authorization."

### Slide 7 — Expected Impact, Validation & Future Scope (25 sec)
"We measure success transparently using proposed evaluation metrics — time to discover relevant schemes, matching accuracy against verified rules, task completion, and accessibility — **not** invented impact numbers. We keep evidence tiers strictly separated: automated developer tests (`91` passing), existing informal clinic testing feedback from doctors in Hinganghat, Maharashtra, and planned consented pilots with beneficiaries and volunteers."

### Slide 8 — Prototype, Demo & Closing (15 sec)
"Our code is on GitHub, our prototype is live on Render, and our verified QR code links straight to it. Poverty Aid Identifier proves that responsible civic tech should never mislead vulnerable citizens — thank you!"

---

## Part 2: 3-Minute Live Product Demonstration Script

*(Hypothetical demo persona — **clearly state it is a synthetic demo profile, not a real citizen**)*:  
**"Sunita", 62-year-old widow, rural Hinganghat (Wardha, Maharashtra), monthly income ₹4,000, family size 4, kutcha house, SC category, chronic illness, no phone provided.**

| Time | Action / Click | Expected Output | What to Highlight |
|---|---|---|---|
| **0:00** | Open `/home` | Landing page loads cleanly; independent prototype subtitle visible | Select **मराठी / हिंदी / English**; show `#start-btn` carries language choice |
| **0:25** | Click **Check My Eligibility →** (`/eligibility`) | Minimal intake form; phone is **Optional**; optional `age_years` | Highlight *"No Aadhaar required"* and honest prototype consent notice |
| **0:55** | Enter Sunita's demo values (`age_years=62`, `income=4000`, `female`, `widow_status=yes`, `kutcha`, `rural`, `sc`, `chronic_illness`, `Hinganghat, Maharashtra`) & submit | Result card shows deterministic **0–225 score** + expandable **10-parameter breakdown table** | Explain *"Internal indicator, NOT an official poverty decision or AI guess"* |
| **1:25** | Point to matched scheme cards | Shows **verification status badge**, **last verified date**, and **missing-condition caveats** (e.g., Ladki Bahin age 21–65/exclusions; IGNWPS BPL; Annapurna excluded because age 62 < 65!) | Contrast **62 vs 65** exact-age rule! |
| **1:45** | Open `/scheme/saubhagya?lang=en` vs `/scheme/shravan_bal?lang=en` | `saubhagya` shows **CLOSED (31 Mar 2022)**; `shravan_bal` shows **VERIFIED (Primary Document) — ₹1,500/month** | **Core differentiator:** registry prevents outdated/closed advice |
| **2:05** | Open `/documents/ladki_bahin?lang=mr` | Interactive Marathi checklist with **Why needed / Where to get / If missing** | Helps real rural citizens recover missing documents |
| **2:25** | Open `/apply/pm_jan_arogya?lang=en` | Prominent red banner: *"Application preparation only. This form has not been submitted to any government authority."* + official portal button | Responsible design — zero fake submissions or fake DigiLocker |
| **2:40** | Open `/track-outcome?id=<APP_ID>` and `/heatmap` | Outcome tracker hides PII; heatmap shows privacy note, escaped popups & real DB counts | Show clean end-to-end engineering + honesty |

### Backup Plan (If Live Internet / Render Fails)
1. Switch immediately to the genuine local screenshots in `submission/screenshots/` (`home_desktop.png`, `home_mobile.png`, `eligibility_results.png`, `scheme_verified.png`, `scheme_closed.png`, `documents_mr.png`, `apply_prep.png`, `heatmap.png`).
2. Or run offline demo on `/eligibility` in Airplane Mode showing `static/offline-scoring.js` with snapshot date `2026-08-28` and identical scheme output.
