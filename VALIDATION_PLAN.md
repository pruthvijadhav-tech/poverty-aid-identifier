# Real-World Validation Plan — Poverty Aid Identifier

This document establishes a **responsible, consent-first validation plan** and explicitly separates different tiers of evidence so we never confuse developer checks with real-world beneficiary outcomes.

## Evidence Categories (Never Conflate These)

| Category | Current Status | What It Proves |
|---|---|---|
| **Developer & Automated Testing** | Completed (`91 passed` across unit, integration, security, and Node.js offline parity tests) | Code correctness, rule consistency, route health, security guards |
| **Synthetic Demonstration Profiles** | Completed (used in tests & hackathon walkthrough) | End-to-end UX clarity for a *hypothetical* rural Maharashtra citizen |
| **Doctor Testing (Hinganghat Clinic)** | Existing early qualitative feedback preserved verbatim on `/home` | Informal clinic-setting review noting Marathi, Aadhaar-free flow, and rural OPD relevance. Does *not* prove formal partnership, statistical accuracy, or beneficiary approvals. |
| **Structured Beneficiary & Volunteer Testing** | **Planned (Not Yet Conducted)** | Real usability, language comprehension, task completion, drop-off points |
| **Verified Real-World Scheme Outcomes** | **Not Yet Collected** | Whether discovery led to completed official applications and approvals |

---

## Planned Validation Protocol (Informed Consent, Minimal PII)

### Target Participants (Pilot Round)
1. **Potential beneficiaries (5–10 participants):** Rural/semi-urban residents preferring Marathi or Hindi on low-cost Android phones.
2. **Local volunteers / CSC / Anganwadi / NGO workers (2–3 participants):** People who regularly help citizens fill welfare applications.
3. **Social workers / policy-aware reviewers (1–2 participants):** To audit clarity of eligibility caveats and document recovery instructions.

### Ethical Safeguards
- Explain clearly before starting: *"This is an independent student prototype, not a government portal. Nothing is submitted to any government department."*
- Obtain verbal or written **informed consent** to observe the session.
- Use **fictional/range-based inputs** during usability testing unless the participant explicitly chooses to check their own general awareness; **do not record Aadhaar numbers, bank numbers, phone numbers, or addresses**.
- Allow stopping at any time with zero consequence.

### Tasks to Observe (No Coaching Unless Stuck)
1. Switch language to Marathi or Hindi on `/home` and open Eligibility.
2. Complete the form without entering a phone number; optionally enter exact age.
3. Explain in their own words what the `0–225` Need Score *does* and *does not* mean.
4. Pick one recommended scheme and identify:
   - Whether any additional conditions need confirmation.
   - Where to obtain one missing document.
   - Which official link or office accepts the actual application.
5. Open `/apply/<scheme_key>` and confirm whether they understand it is **preparation only** (not submitted).
6. Test offline fallback by toggling Airplane Mode on a previously loaded page.

### Feedback Recording Template (Per Session — Anonymous ID Only)
- Session ID: `VAL-01` (no name/phone)
- Participant group: Beneficiary / Volunteer / Social Worker
- Language used: EN / HI / MR
- Device & network: e.g., Entry Android / 4G or Offline
- Tasks completed without help (out of 6):
- Approximate time from `/home` to viewing schemes:
- Confusing words/labels noticed:
- Missing document/scheme gaps raised:
- Trust reaction (did disclaimers feel clear?):
- Verbatim quotes (only with explicit permission to publish):
