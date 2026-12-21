# Scheme Verification Report — Canonical Registry Audit

Source of truth: [`scheme_verification.py`](scheme_verification.py) (research snapshot date: **`2026-08-28`**).

## Registry Summary
- **Total entries:** 27
- **Active / recommendable entries:** **23**
  - `VERIFIED_PRIMARY_CURRENT`: **8** (`adip`, `divyangjan`, `icds`, `pm_awas_gramin`, `pm_jan_arogya`, `sanjay_gandhi`, `shravan_bal`, `vayoshri_mh`)
  - `VERIFIED_WITH_CHAIN`: **4** (`gharkul`, `ladki_bahin`, `mh_health`, `pm_awas_urban`)
  - `PARTIAL` (official portal/identity confirmed; dated notification still pending re-verification): **9** (`annapurna`, `antyodaya`, `jan_dhan`, `national_family`, `old_age_pension`, `pm_poshan`, `state_emergency`, `ujjwala`, `widow_pension`)
  - `PROGRAM_POLICY` (coordination programme/framework, not a direct cash benefit): **2** (`mh_ration`, `rajmata_jijau`)
- **Non-recommendable entries (automatically blocked):** **4**
  - `DUPLICATE` (aliases resolved to canonical key): **3** (`ayushman` → `pm_jan_arogya`, `accessible_india` → `adip`, `pm_awas` → `pm_awas_gramin`)
  - `CLOSED` (never recommended): **1** (`saubhagya`, officially closed 31 March 2022)

## Official Rule Corrections Applied in Code (Phase 1–2)

| Scheme | Official Rule Confirmed | Code Enforcement & Caveat |
|---|---|---|
| **Majhi Ladki Bahin (`ladki_bahin`)** | Female only, age **21–65**, MH resident, annual family income ≤ **₹2.5 lakh** (~₹20,833/mo), exclusions apply (myscheme.gov.in) | Excludes `male`/`other` and explicit `age_years < 21` or `> 65`; displays confirmation note for MH domicile & exclusions; missing gender shown with confirmation note |
| **IGNWPS (`widow_pension`)** | Widow (female), age **40–79** (higher at 80+), **BPL household** (nsap.nic.in / umang.gov.in) | Excludes `male` widowers and explicit `age_years < 40`; displays BPL & age confirmation note |
| **IGNOAPS (`old_age_pension`)** | Age **60+**, **BPL household**, little/no regular means of subsistence (nsap.nic.in) | Requires `income < 20000` or `ration == 'no'` and explicit `age_years >= 60`; displays BPL confirmation note |
| **PM Ujjwala Yojana 2.0 (`ujjwala`)** | Adult woman **18+**, poor household, **no existing LPG connection** (pmuy.gov.in) | Removed broken `electricity == 'no'` proxy; excludes `male`, `child`, and explicit `age_years < 18`; displays LPG/deprivation confirmation note |
| **AB-PMJAY (`pm_jan_arogya`)** | Base BPL/SECC ₹5 lakh/yr + **universal 70+ expansion** (Cabinet 11 Sept 2024) | Recommends automatically for `age_years >= 70` regardless of income or current medical issue |
| **Annapurna (`annapurna`)** | Age **65+**, destitute, **not receiving IGNOAPS/state pension** (10 kg/mo free grains) | Requires explicit `age_years >= 65` when provided; displays non-pension/destitution confirmation note |
| **Vayoshri (`vayoshri_mh`)** | Age **65+** MH resident, one-time ₹3,000 DBT (GR 2024) | Requires explicit `age_years >= 65` when provided; displays income/medical confirmation note |
| **NFBS (`national_family`)** | BPL family, deceased primary breadwinner aged **18–59**, one-time ₹20,000 (nsap.nic.in) | Displays confirmation note for BPL & breadwinner age 18–59 |

## Remaining Verification Gaps
- The **9 `PARTIAL`** entries have confirmed official departments/portals, but specific current per-state top-ups or dated circular PDFs should still be re-opened during periodic reviews.
- Exact household exclusions (income-taxpayer status, four-wheeler ownership, existing LPG connection, official BPL/SECC list status) are **not** collected in the lightweight form and are therefore transparently surfaced as **"Additional conditions need confirmation."**
