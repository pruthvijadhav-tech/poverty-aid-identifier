# VERSEHACK 1.0 — Submission Checklist & Claims Verification List

## Final Submission Checklist
- [x] Presentation length **≤ 8 slides** including title slide (`8` slides exact).
- [x] Both editable `.pptx` and matching `.pdf` saved in `submission/`.
- [x] Covers all 10 required elements: Title, Problem, Solution, Innovation/Uniqueness, Tech Stack, Working Methodology, Feasibility/Scalability, Expected Impact, Future Scope, Prototype/Demo Links.
- [x] Genuine rendered screenshots captured from the local Flask application (`submission/screenshots/`).
- [x] GitHub URL verified: `https://github.com/pruthvijadhav-tech/poverty-aid-identifier`
- [x] Live Render URL verified (HTTP 200): `https://poverty-aid-identifier.onrender.com/` *(note: Phase 1–4 improvements are currently on local branch `feat/phase2-final-product` and **not yet deployed** until approved).*
- [x] QR code generated and pointed to `https://poverty-aid-identifier.onrender.com/`.
- [x] **91 automated tests passing** (`pytest test_scoring.py test_verification.py test_phase1.py test_integration.py`).
- [x] **Doctor Association testimonial preserved byte-for-byte** (verified SHA-256).
- [ ] **Action for you before submitting:** Fill in confirmed `[Team Name]`, `[Member Names]`, and `[College/Institution]` on Slide 1.
- [ ] **Action for you before submitting:** Decide whether to merge & deploy `feat/phase2-final-product` to Render so judges clicking the live URL see all Phase 1–4 upgrades (not the older `cbcc034` commit).
- [ ] **Action for you before submitting:** Visually open both `.pptx` and `.pdf` in PowerPoint/Edge to verify font rendering on your system.

## Claims Requiring Further Verification / Honest Framing
| Claim / Item | Status | Required Action |
|---|---|---|
| **Doctor Association, Hinganghat clinic review** | Preserved exactly as requested on `/home` (`SHA-256` verified). Written consent / testing date / sample size are not stored in the git repo. | Keep documented permission/notes on hand if judges ask during Q&A. |
| **9 `PARTIAL` schemes in `scheme_verification.py`** | Official department/portal confirmed; dated circular PDFs & per-state top-ups still pending re-verification. | Clearly labeled *Partially Verified* in UI & deck. |
| **Live Gemini API quality (`gemini-3.5-flash`)** | Code, grounding block, and delimiters tested locally; live LLM responses require `GEMINI_API_KEY` in runtime env. | Verify one live EN/HI/MR chat & OCR run with your key before live demo. |
| **Beneficiary adoption / outcome metrics** | **None exist yet** (no field pilot completed). | Presented strictly as *proposed evaluation metrics*, never claimed results. |
| **Official government portal integration** | **Not integrated** (no SECC/DigiLocker/e-KYC APIs). | Disclosed explicitly in UI (`/apply`, `/track-outcome`, `/privacy`) and slides. |
| **Committed legacy `reports.db` / `.flask_session/`** | Exist in original commit `cbcc034`. | Untrack from git and rotate any credentials before wide public launch. |
