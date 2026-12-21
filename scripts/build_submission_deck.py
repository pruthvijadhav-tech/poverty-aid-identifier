# -*- coding: utf-8 -*-
"""
Build the VERSEHACK 1.0 submission deck (strictly 8 slides, 16:9 widescreen):
  - submission/Poverty_Aid_Identifier_VERSEHACK.pptx  (editable PowerPoint)
  - submission/Poverty_Aid_Identifier_VERSEHACK.pdf   (matching vector PDF)

All screenshots are genuine local Flask renders from submission/screenshots/.
No fabricated stats, testimonials, government partnerships, or outcomes.
"""
import os
import qrcode
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas as rl_canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUB_DIR = os.path.join(ROOT, 'submission')
SHOT_DIR = os.path.join(SUB_DIR, 'screenshots')
os.makedirs(SUB_DIR, exist_ok=True)

GITHUB_URL = 'https://github.com/pruthvijadhav-tech/poverty-aid-identifier'
LIVE_URL = 'https://poverty-aid-identifier.onrender.com/'

# Generate verified QR code pointing to live demo URL.
QR_PATH = os.path.join(SUB_DIR, 'live_demo_qr.png')
qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
qr.add_data(LIVE_URL)
qr.make(fit=True)
qr_img = qr.make_image(fill_color='#081636', back_color='#FFFFFF')
qr_img.save(QR_PATH)

# Design Palette
NAVY_DARK = '#081636'
NAVY = '#0B1F4D'
BG_LIGHT = '#F8FAFC'
WHITE = '#FFFFFF'
BORDER = '#CBD5E1'
SAFFRON = '#E8751A'
EMERALD = '#0D7A5F'
EMERALD_BG = '#ECFDF5'
CRIMSON = '#B91C1C'
CRIMSON_BG = '#FEF2F2'
AMBER_BG = '#FFFBEB'
BLUE_ACCENT = '#1D4ED8'
TEXT_DARK = '#0F172A'
TEXT_MUTED = '#475569'
TEXT_LIGHT = '#E2E8F0'


def rgb(hex_str):
    h = hex_str.lstrip('#')
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def fit_image_dims(img_path, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return iw * ratio, ih * ratio


def shot(name):
    return os.path.join(SHOT_DIR, name)


# ---------------------------------------------------------------------------
# POWERPOINT BUILDER (13.333" x 7.5")
# ---------------------------------------------------------------------------
def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def set_bg(slide, hex_color):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = rgb(hex_color)

    def rect(slide, x, y, w, h, fill_hex=WHITE, border_hex=None, radius=False, line_w=1.0):
        st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            try:
                sh.adjustments[0] = 0.06
            except Exception:
                pass
        if fill_hex:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill_hex)
        else:
            sh.fill.background()
        if border_hex:
            sh.line.color.rgb = rgb(border_hex)
            sh.line.width = Pt(line_w)
        else:
            sh.line.fill.background()
        return sh

    def textbox(slide, x, y, w, h, text, size=14, color=TEXT_DARK, bold=False,
                align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, font='Calibri', link=None):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = valign
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = font
        r.font.size = Pt(size)
        r.font.color.rgb = rgb(color)
        r.font.bold = bold
        if link:
            r.hyperlink.address = link
        return tb

    def add_bullets(slide, x, y, w, h, items, size=12, color=TEXT_DARK, space=6):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)
        tf.margin_top = Inches(0.02)
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(space)
            r = p.add_run()
            r.text = f'▪  {item}'
            r.font.name = 'Calibri'
            r.font.size = Pt(size)
            r.font.color.rgb = rgb(color)

    def add_img_fit(slide, path, x, y, max_w, max_h, frame_hex=BORDER):
        fw, fh = fit_image_dims(path, max_w, max_h)
        cx = x + (max_w - fw) / 2
        cy = y + (max_h - fh) / 2
        if frame_hex:
            rect(slide, cx - 0.04, cy - 0.04, fw + 0.08, fh + 0.08, fill_hex=WHITE, border_hex=frame_hex, line_w=0.8)
        slide.shapes.add_picture(path, Inches(cx), Inches(cy), Inches(fw), Inches(fh))

    def header_bar(slide, num, kicker, title):
        set_bg(slide, BG_LIGHT)
        rect(slide, 0, 0, 13.333, 0.08, fill_hex=SAFFRON)
        rect(slide, 4.44, 0, 4.45, 0.08, fill_hex=WHITE)
        rect(slide, 8.89, 0, 4.45, 0.08, fill_hex=EMERALD)
        textbox(slide, 0.65, 0.30, 8.5, 0.28, kicker.upper(), size=10, color=SAFFRON, bold=True)
        textbox(slide, 0.65, 0.55, 11.4, 0.55, title, size=26, color=NAVY, bold=True)
        rect(slide, 0.65, 1.15, 1.2, 0.05, fill_hex=SAFFRON)
        textbox(slide, 11.9, 7.05, 0.9, 0.30, f'{num} / 8', size=10, color=TEXT_MUTED, bold=True, align=PP_ALIGN.RIGHT)
        textbox(slide, 0.65, 7.05, 9.5, 0.30, 'Poverty Aid Identifier  ·  VERSEHACK 1.0  ·  Independent Student Prototype', size=9.5, color=TEXT_MUTED)

    # ---------- SLIDE 1: TITLE & VISION ----------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY_DARK)
    rect(s1, 0, 0, 13.333, 0.10, fill_hex=SAFFRON)
    rect(s1, 4.44, 0, 4.45, 0.10, fill_hex=WHITE)
    rect(s1, 8.89, 0, 4.45, 0.10, fill_hex=EMERALD)
    rect(s1, 0.70, 1.25, 3.3, 0.36, fill_hex='#1E3A8A', radius=True)
    textbox(s1, 0.80, 1.30, 3.1, 0.28, 'VERSEHACK 1.0  ·  ROUND 1 SUBMISSION', size=10, color='#FDE68A', bold=True, align=PP_ALIGN.CENTER)
    textbox(s1, 0.70, 1.88, 6.8, 1.45, 'Poverty Aid\nIdentifier', size=48, color=WHITE, bold=True)
    textbox(s1, 0.70, 3.55, 6.5, 1.05,
            'A verification-grounded, explainable, multilingual, and offline-capable welfare navigator for citizens across India.',
            size=17, color=TEXT_LIGHT)
    rect(s1, 0.70, 4.80, 1.6, 0.06, fill_hex=SAFFRON)
    textbox(s1, 0.70, 5.05, 6.5, 0.35, 'Team: [Team Name — Confirm Before Submitting]', size=13, color='#FDBA74', bold=True)
    textbox(s1, 0.70, 5.40, 6.5, 0.35, 'Members: [Member Names]   |   Institution: [College / Institute]', size=11.5, color=TEXT_LIGHT)
    textbox(s1, 0.70, 5.95, 6.5, 0.45,
            'Independent student-developed civic-tech prototype (not an official government portal).',
            size=10, color='#94A3B8')
    add_img_fit(s1, shot('home_desktop.png'), 7.65, 1.45, 5.0, 4.7, frame_hex='#334155')
    textbox(s1, 7.65, 6.22, 5.0, 0.30, 'Live Prototype Landing Screen (Actual Render)', size=9.5, color='#94A3B8', align=PP_ALIGN.CENTER)

    # ---------- SLIDE 2: THE REAL PROBLEM ----------
    s2 = prs.slides.add_slide(blank)
    header_bar(s2, 2, 'Problem Statement', 'Why Eligible Citizens Still Miss Government Welfare Schemes')
    cards_s2 = [
        ('Fragmented Portals', 'Central & state schemes sit across separate websites with differing rules, forms, and terminology.', SAFFRON),
        ('Language & Literacy Gaps', 'Rules published in dense official English/bureaucratic text exclude rural & first-time smartphone users.', BLUE_ACCENT),
        ('Connectivity & Access', 'Unreliable rural networks and early Aadhaar/account demands create drop-off before discovery.', EMERALD),
        ('Outdated / Misleading Advice', 'Generic chatbots and stale lists can surface closed schemes (e.g. Saubhagya) or fake submission flows.', CRIMSON),
    ]
    for idx, (hd, body, col) in enumerate(cards_s2):
        cx = 0.65 + idx * 3.05
        rect(s2, cx, 1.55, 2.85, 2.35, fill_hex=WHITE, border_hex=BORDER, radius=True)
        rect(s2, cx, 1.55, 2.85, 0.10, fill_hex=col)
        textbox(s2, cx + 0.18, 1.82, 2.48, 0.42, hd, size=14.5, color=NAVY, bold=True)
        textbox(s2, cx + 0.18, 2.30, 2.48, 1.35, body, size=11.5, color=TEXT_MUTED)

    textbox(s2, 0.65, 4.28, 12.0, 0.35, 'TYPICAL CITIZEN FRICTION JOURNEY', size=11, color=NAVY, bold=True)
    steps_s2 = [
        ('1. Unaware', 'Does not know which Central or State schemes exist'),
        ('2. Confused', 'Cannot decode age, income, BPL & exclusion rules'),
        ('3. Missing Docs', 'Lacks Income/BPL/UDID paper & knows no recovery path'),
        ('4. Drop-Off / Risk', 'Misses benefit or trusts unofficial middlemen / bad info'),
    ]
    for idx, (t, d) in enumerate(steps_s2):
        sx = 0.65 + idx * 3.08
        rect(s2, sx, 4.72, 2.68, 1.25, fill_hex='#EFF6FF' if idx < 3 else CRIMSON_BG, border_hex='#BFDBFE' if idx < 3 else '#FECACA', radius=True)
        textbox(s2, sx + 0.16, 4.88, 2.36, 0.32, t, size=13, color=NAVY if idx < 3 else CRIMSON, bold=True)
        textbox(s2, sx + 0.16, 5.24, 2.36, 0.62, d, size=10.5, color=TEXT_MUTED)
        if idx < 3:
            textbox(s2, sx + 2.70, 5.10, 0.36, 0.40, '→', size=20, color=SAFFRON, bold=True, align=PP_ALIGN.CENTER)

    rect(s2, 0.65, 6.22, 12.03, 0.56, fill_hex=AMBER_BG, border_hex='#FCD34D', radius=True)
    textbox(s2, 0.85, 6.32, 11.6, 0.38,
            'Focus: We treat Poverty Aid Identifier as a complementary last-mile guidance layer — NOT a replacement for official government portals.',
            size=11, color='#78350F', bold=True, valign=MSO_ANCHOR.MIDDLE)

    # ---------- SLIDE 3: PROPOSED SOLUTION ----------
    s3 = prs.slides.add_slide(blank)
    header_bar(s3, 3, 'Proposed Solution', 'End-to-End Citizen Guidance in English, Hindi & Marathi')
    add_bullets(s3, 0.65, 1.48, 5.55, 2.65, [
        'Low-friction multilingual intake (EN / HI / MR) — no Aadhaar required, phone number optional, optional exact age.',
        'Transparent 0–225 Need Score across 10 deterministic parameters with an expandable point-by-point breakdown.',
        'Preliminary scheme matching across 23 active Central + Maharashtra entries with verification status & caveats.',
        'Actionable document recovery guide: why needed, where to obtain, and next step if missing.',
        'Honest preparation worksheets (never claims submission) + outcome tracking (/track-outcome) & grievance ledger (/track).',
    ], size=12, color=TEXT_DARK, space=8)

    rect(s3, 0.65, 4.35, 5.55, 2.25, fill_hex=WHITE, border_hex=BORDER, radius=True)
    textbox(s3, 0.85, 4.50, 5.15, 0.30, 'CITIZEN JOURNEY FLOW (IMPLEMENTED)', size=10.5, color=SAFFRON, bold=True)
    jflow = ['Choose\nLanguage', 'Minimal\nIntake', '10-Factor\nScore', 'Verified\nMatches', 'Docs &\nPrep Sheet']
    for i, label in enumerate(jflow):
        bx = 0.80 + i * 1.07
        rect(s3, bx, 4.95, 0.90, 0.82, fill_hex=NAVY if i % 2 == 0 else EMERALD, radius=True)
        textbox(s3, bx + 0.04, 5.05, 0.82, 0.64, label, size=9.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if i < 4:
            textbox(s3, bx + 0.89, 5.18, 0.19, 0.32, '›', size=16, color=SAFFRON, bold=True, align=PP_ALIGN.CENTER)
    textbox(s3, 0.85, 5.95, 5.15, 0.50,
            'Demo Persona (Synthetic): "Sunita", 62, rural Wardha (MH), ₹4,000/mo, kutcha, SC, chronic illness → 125/225 with 10-factor breakdown.',
            size=9.5, color=TEXT_MUTED)

    add_img_fit(s3, shot('eligibility_results.png'), 6.45, 1.45, 4.45, 5.20)
    add_img_fit(s3, shot('home_mobile.png'), 11.05, 1.95, 1.85, 4.00)
    textbox(s3, 6.45, 6.68, 4.45, 0.25, 'Actual /eligibility Result Card (Demo Profile)', size=9, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
    textbox(s3, 11.00, 6.02, 1.95, 0.35, 'Mobile PWA\nView', size=9, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # ---------- SLIDE 4: INNOVATION & UNIQUENESS ----------
    s4 = prs.slides.add_slide(blank)
    header_bar(s4, 4, 'Innovation & Uniqueness', 'Verification-Grounded Civic Tech — Not Just Another Chatbot')
    pillars = [
        ('Canonical Verification Registry', '27 entries: 8 Primary-Verified, 4 Evidence-Chain, 9 Partial, 2 Policy, 3 Duplicates merged, 1 Closed blocked.', EMERALD),
        ('Honest AI / Rules Separation', 'Python handles scoring & eligibility. Gemini explains, extracts & guides — never invents benefits or scores.', NAVY),
        ('Single-Source Offline Sync', 'scripts/sync_offline_data.py builds offline JS from Python with snapshot date & Node.js parity tests.', BLUE_ACCENT),
        ('Anti-Harm UX Safeguards', 'Blocks fake DigiLocker/submission wording; flags missing conditions; protects PII & escapes map popups.', SAFFRON),
    ]
    for i, (t, d, c) in enumerate(pillars):
        py = 1.48 + i * 1.24
        rect(s4, 0.65, py, 5.75, 1.06, fill_hex=WHITE, border_hex=BORDER, radius=True)
        rect(s4, 0.65, py, 0.11, 1.06, fill_hex=c)
        textbox(s4, 0.90, py + 0.13, 5.35, 0.30, t, size=13, color=NAVY, bold=True)
        textbox(s4, 0.90, py + 0.45, 5.35, 0.52, d, size=10.5, color=TEXT_MUTED)

    textbox(s4, 6.75, 1.42, 6.0, 0.28, 'LIVE COMPARISON FROM CANONICAL REGISTRY', size=10, color=SAFFRON, bold=True)
    add_img_fit(s4, shot('scheme_verified.png'), 6.70, 1.75, 2.95, 3.85, frame_hex=EMERALD)
    add_img_fit(s4, shot('scheme_closed.png'), 9.85, 1.75, 2.95, 3.85, frame_hex=CRIMSON)
    textbox(s4, 6.70, 5.66, 2.95, 0.35, 'Active · Verified Primary Doc\nShravan Bal (₹1,500/mo GR)', size=9.5, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)
    textbox(s4, 9.85, 5.66, 2.95, 0.35, 'Closed · Auto-Blocked\nSaubhagya (Closed 31 Mar 2022)', size=9.5, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    rect(s4, 6.70, 6.18, 6.10, 0.58, fill_hex=EMERALD_BG, border_hex='#6EE7B7', radius=True)
    textbox(s4, 6.85, 6.26, 5.80, 0.42,
            'Implemented Now: Registry gating, exact-age rules, offline sync, doc recovery.\nPlanned Next: Per-state JSON packs & authorized govt portal APIs.',
            size=9.5, color='#065F46', bold=True)

    # ---------- SLIDE 5: TECH STACK & WORKING METHODOLOGY ----------
    s5 = prs.slides.add_slide(blank)
    header_bar(s5, 5, 'Technology Stack & Methodology', 'Clear Separation: Deterministic Python Rules vs. Optional Gemini AI')
    pipeline = [
        ('Citizen Input', 'EN / HI / MR\nNo Aadhaar\nOpt. Phone & Age', NAVY),
        ('Validation', 'Type, Range & CSRF\nRejects negative\nincome / bad age', BLUE_ACCENT),
        ('Scoring Engine', 'Deterministic Python\n10 factors · 0–225\n(Not Gemini AI)', SAFFRON),
        ('Scheme Registry', 'scheme_verification\n23 active · 4 blocked\nExact-age rules', EMERALD),
        ('Gemini Layer', 'Optional · Grounded\nChat, Intake & OCR\n(in-memory only)', '#6D28D9'),
        ('Guidance & Track', 'Doc recovery, Prep\nworksheet, Outcome\n& SHA-256 ledger', NAVY_DARK),
    ]
    for i, (t, d, c) in enumerate(pipeline):
        px = 0.65 + i * 2.04
        rect(s5, px, 1.55, 1.80, 1.48, fill_hex=c, radius=True)
        textbox(s5, px + 0.10, 1.70, 1.60, 0.34, t, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        rect(s5, px + 0.25, 2.06, 1.30, 0.03, fill_hex=WHITE)
        textbox(s5, px + 0.08, 2.18, 1.64, 0.78, d, size=9.5, color='#F1F5F9', align=PP_ALIGN.CENTER)
        if i < 5:
            textbox(s5, px + 1.80, 2.08, 0.24, 0.35, '→', size=16, color=SAFFRON, bold=True, align=PP_ALIGN.CENTER)

    # Stack grid
    stack_boxes = [
        ('Backend & Data', ['Python 3 + Flask 3.0 + Gunicorn', 'SQLite (WAL mode + busy timeout)', 'Salted Werkzeug hashes · Session CSRF', 'SHA-256 hash-chained audit_ledger']),
        ('Frontend & Offline', ['Responsive HTML5, CSS3 & Vanilla JS', 'PWA Service Worker + Manifest', 'Auto-synced static/offline-scoring.js', 'Leaflet.js + OpenStreetMap (escaped)']),
        ('AI & Quality Assurance', ['google-genai (gemini-3.5-flash)', 'Dynamic registry-grounded system prompt', 'In-memory document OCR + rule fallback', '91 passing pytest + Node.js parity tests']),
    ]
    for i, (hd, pts) in enumerate(stack_boxes):
        bx = 0.65 + i * 4.10
        rect(s5, bx, 3.40, 3.82, 2.38, fill_hex=WHITE, border_hex=BORDER, radius=True)
        rect(s5, bx, 3.40, 3.82, 0.42, fill_hex=NAVY)
        textbox(s5, bx + 0.16, 3.48, 3.50, 0.28, hd, size=12.5, color=WHITE, bold=True)
        add_bullets(s5, bx + 0.16, 3.96, 3.50, 1.70, pts, size=10.8, color=TEXT_DARK, space=8)

    rect(s5, 0.65, 6.08, 12.03, 0.68, fill_hex='#EFF6FF', border_hex='#93C5FD', radius=True)
    textbox(s5, 0.85, 6.18, 11.63, 0.48,
            'Key Engineering Note: Scoring weights (Income 40, Age 30, Medical 30, Accident 25, Breadwinner Death 25, Housing 20, Family 20, Widow 15, Electricity 10, Ration 10 = 225) are fixed deterministic rules. Synthetic ML demo tab was removed to keep credibility intact.',
            size=10.2, color='#1E3A8A', valign=MSO_ANCHOR.MIDDLE)

    # ---------- SLIDE 6: FEASIBILITY & SCALABILITY ----------
    s6 = prs.slides.add_slide(blank)
    header_bar(s6, 6, 'Feasibility & Scalability', 'Built Affordable Today — Clear Path to National Scale')
    rect(s6, 0.65, 1.48, 5.75, 2.55, fill_hex=WHITE, border_hex=BORDER, radius=True)
    rect(s6, 0.65, 1.48, 5.75, 0.42, fill_hex=EMERALD)
    textbox(s6, 0.85, 1.56, 5.35, 0.28, 'PRESENT CAPABILITY (FEASIBLE TODAY)', size=11.5, color=WHITE, bold=True)
    add_bullets(s6, 0.85, 2.02, 5.35, 1.85, [
        'Free, open-source stack — zero paid database (no MongoDB Atlas required).',
        'Live deployment active on Render free tier + local reproducibility.',
        '91 automated tests passing (scoring, registry, security, exact-age, offline parity).',
        'Graceful fallback when GEMINI_API_KEY is absent — core discovery keeps working.',
        'Privacy-first design reduces compliance risk (no Aadhaar, optional phone).',
    ], size=10.8, color=TEXT_DARK, space=6)

    rect(s6, 6.90, 1.48, 5.78, 2.55, fill_hex=WHITE, border_hex=BORDER, radius=True)
    rect(s6, 6.90, 1.48, 5.78, 0.42, fill_hex=SAFFRON)
    textbox(s6, 7.10, 1.56, 5.38, 0.28, 'SCALING REQUIREMENTS (FUTURE WORK)', size=11.5, color=WHITE, bold=True)
    add_bullets(s6, 7.10, 2.02, 5.38, 1.85, [
        'Infrastructure: SQLite → PostgreSQL, per-worker limits → Redis, ephemeral disk → object storage.',
        'Multi-state schemes: move Python dicts to declarative per-state JSON packs + CI parity checks.',
        'Languages: extend EN/HI/MR localization bundles to additional regional languages.',
        'Operations: periodic GR review workflow for the 9 currently PARTIAL schemes.',
        'Official integrations (myScheme / UMANG / DigiLocker): require formal govt approval.',
    ], size=10.8, color=TEXT_DARK, space=6)

    textbox(s6, 0.65, 4.32, 12.0, 0.30, 'FOUR-STAGE SCALABILITY PATH', size=10.5, color=NAVY, bold=True)
    stages = [
        ('Stage 1 · Now', 'Flask + SQLite WAL\n23 Central + MH schemes\nEN/HI/MR · Offline PWA', EMERALD),
        ('Stage 2 · Multi-State', 'JSON scheme packs\nCommunity GR review\nMore regional languages', BLUE_ACCENT),
        ('Stage 3 · Pilot Scale', 'PostgreSQL + Redis\nSigned upload storage\nVerified NGO onboarding', SAFFRON),
        ('Stage 4 · Ecosystem', 'Authorized govt APIs\nLive IVR/SMS gateway\nDPDP security audit', NAVY),
    ]
    for i, (t, d, c) in enumerate(stages):
        sx = 0.65 + i * 3.08
        rect(s6, sx, 4.70, 2.75, 1.45, fill_hex=WHITE, border_hex=c, line_w=1.8, radius=True)
        textbox(s6, sx + 0.16, 4.86, 2.43, 0.30, t, size=12.5, color=c, bold=True)
        textbox(s6, sx + 0.16, 5.22, 2.43, 0.78, d, size=10.5, color=TEXT_MUTED)
        if i < 3:
            textbox(s6, sx + 2.75, 5.22, 0.33, 0.35, '→', size=18, color=SAFFRON, bold=True, align=PP_ALIGN.CENTER)

    rect(s6, 0.65, 6.32, 12.03, 0.48, fill_hex='#F1F5F9', border_hex=BORDER, radius=True)
    textbox(s6, 0.85, 6.39, 11.63, 0.34,
            'Honest Limit: Current Render free-tier uses ephemeral disk & SQLite; persistent multi-district rollout requires Stage 3 infrastructure.',
            size=10, color=TEXT_MUTED, valign=MSO_ANCHOR.MIDDLE)

    # ---------- SLIDE 7: EXPECTED IMPACT, VALIDATION & FUTURE SCOPE ----------
    s7 = prs.slides.add_slide(blank)
    header_bar(s7, 7, 'Expected Impact & Future Scope', 'Who Benefits, How We Will Measure It & Honest Validation Status')
    audiences = [
        ('Citizens', 'Discover potentially relevant schemes faster in EN/HI/MR without upfront Aadhaar barriers.', NAVY),
        ('Rural Communities', 'Offline snapshot parity & plain-language doc recovery reduce repeated office trips.', EMERALD),
        ('Volunteers / NGOs', 'Consistent scoring, printable prep sheets & structured outcome follow-up.', SAFFRON),
        ('Administrators', 'Aggregated, PII-free complaint heatmap & hash-chained grievance status audit log.', BLUE_ACCENT),
    ]
    for i, (t, d, c) in enumerate(audiences):
        ax = 0.65 + i * 3.05
        rect(s7, ax, 1.48, 2.85, 1.60, fill_hex=WHITE, border_hex=BORDER, radius=True)
        rect(s7, ax, 1.48, 2.85, 0.08, fill_hex=c)
        textbox(s7, ax + 0.16, 1.68, 2.52, 0.30, t, size=13, color=c, bold=True)
        textbox(s7, ax + 0.16, 2.04, 2.52, 0.90, d, size=10.5, color=TEXT_MUTED)

    rect(s7, 0.65, 3.35, 5.85, 3.35, fill_hex=WHITE, border_hex=BORDER, radius=True)
    textbox(s7, 0.85, 3.52, 5.45, 0.30, 'PROPOSED EVALUATION METRICS (NOT YET MEASURED)', size=10.5, color=SAFFRON, bold=True)
    add_bullets(s7, 0.85, 3.92, 5.45, 2.55, [
        'Discovery time: minutes from landing page to verified scheme shortlist.',
        'Rule accuracy: agreement rate vs. verified official case scenarios.',
        'Task completion: share of users completing intake & reading next steps unassisted.',
        'Accessibility: Marathi/Hindi comprehension & low-cost Android offline usability.',
        'Referral clarity: successful navigation to official portal/office & doc checklist.',
    ], size=11, color=TEXT_DARK, space=8)

    rect(s7, 6.75, 3.35, 5.93, 3.35, fill_hex=WHITE, border_hex=BORDER, radius=True)
    textbox(s7, 6.95, 3.52, 5.53, 0.30, 'VALIDATION TIERS & FUTURE SCOPE', size=10.5, color=EMERALD, bold=True)
    add_bullets(s7, 6.95, 3.92, 5.53, 1.65, [
        'Developer Testing (Done): 91 passing automated unit, integration, security & offline parity tests.',
        'Clinic Review (Existing): Informal rural clinic feedback from Doctor Association, Hinganghat (distinct from beneficiary outcomes).',
        'Pilot Testing (Planned): Consented usability sessions per VALIDATION_PLAN.md (5–10 citizens, 2–3 volunteers).',
    ], size=10.5, color=TEXT_DARK, space=7)
    rect(s7, 6.95, 5.65, 5.53, 0.86, fill_hex='#F8FAFC', border_hex=BORDER, radius=True)
    textbox(s7, 7.10, 5.75, 5.23, 0.66,
            'Future Scope: Complete verification of 9 PARTIAL schemes · Add schemes like MNREGA/PM-KISAN/IGNDPS after GR verification · Live IVR/SMS · Independent security audit.',
            size=9.8, color=TEXT_MUTED)

    # ---------- SLIDE 8: PROTOTYPE, DEMO & CLOSING ----------
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, NAVY_DARK)
    rect(s8, 0, 0, 13.333, 0.10, fill_hex=SAFFRON)
    rect(s8, 4.44, 0, 4.45, 0.10, fill_hex=WHITE)
    rect(s8, 8.89, 0, 4.45, 0.10, fill_hex=EMERALD)
    textbox(s8, 0.65, 0.35, 8.0, 0.28, 'PROTOTYPE, DEMO & CLOSING', size=10.5, color=SAFFRON, bold=True)
    textbox(s8, 0.65, 0.62, 11.8, 0.55, 'Built to Help Real People — Honest, Explainable & Ready to Demo', size=24, color=WHITE, bold=True)

    # Screenshot strip
    add_img_fit(s8, shot('documents_mr.png'), 0.65, 1.38, 3.80, 3.10, frame_hex='#334155')
    add_img_fit(s8, shot('apply_prep.png'), 4.68, 1.38, 3.80, 3.10, frame_hex='#334155')
    add_img_fit(s8, shot('heatmap.png'), 8.71, 1.38, 3.97, 3.10, frame_hex='#334155')
    textbox(s8, 0.65, 4.55, 3.80, 0.28, 'Marathi Doc Recovery Guide', size=9.5, color=TEXT_LIGHT, align=PP_ALIGN.CENTER)
    textbox(s8, 4.68, 4.55, 3.80, 0.28, 'Honest Prep-Only Worksheet', size=9.5, color=TEXT_LIGHT, align=PP_ALIGN.CENTER)
    textbox(s8, 8.71, 4.55, 3.97, 0.28, 'Privacy-Preserving Heatmap', size=9.5, color=TEXT_LIGHT, align=PP_ALIGN.CENTER)

    # Links + QR box
    rect(s8, 0.65, 5.05, 8.95, 1.65, fill_hex='#0F2557', border_hex='#334155', radius=True)
    textbox(s8, 0.90, 5.20, 8.45, 0.30, 'VERIFIED PROJECT LINKS (CLICKABLE)', size=10, color='#FDBA74', bold=True)
    textbox(s8, 0.90, 5.56, 8.45, 0.32, f'GitHub Repository:  {GITHUB_URL}', size=12, color='#93C5FD', bold=True, link=GITHUB_URL)
    textbox(s8, 0.90, 5.92, 8.45, 0.32, f'Live Prototype URL:  {LIVE_URL}', size=12, color='#6EE7B7', bold=True, link=LIVE_URL)
    textbox(s8, 0.90, 6.28, 8.45, 0.30, 'Note: Latest Phase 1–4 upgrades are verified locally (91/91 tests passing); deploy pending owner approval.', size=9.5, color='#CBD5E1')

    rect(s8, 9.90, 5.05, 2.78, 1.65, fill_hex=WHITE, radius=True)
    s8.shapes.add_picture(QR_PATH, Inches(10.12), Inches(5.17), Inches(1.40), Inches(1.40))
    textbox(s8, 11.55, 5.38, 1.06, 0.98, 'Scan for\nLive\nPrototype\n(Render)', size=9.5, color=NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE)

    textbox(s8, 0.65, 6.90, 10.5, 0.35,
            '"Welfare tech earns trust by never misleading vulnerable citizens."   ·   Team: [Team Name Placeholder]',
            size=10.5, color='#FDE68A', bold=True)
    textbox(s8, 11.8, 6.90, 0.9, 0.35, '8 / 8', size=10, color='#94A3B8', bold=True, align=PP_ALIGN.RIGHT)

    out_pptx = os.path.join(SUB_DIR, 'Poverty_Aid_Identifier_VERSEHACK.pptx')
    prs.save(out_pptx)
    print(f'[OK] Saved PPTX ({len(prs.slides)} slides): {out_pptx}')


# ---------------------------------------------------------------------------
# MATCHING VECTOR PDF BUILDER (13.333" x 7.5" -> 960 x 540 pt)
# ---------------------------------------------------------------------------
def build_pdf():
    W, H = 960, 540  # exact 16:9 points (72 pt = 1 inch)
    S = 72.0         # inches -> points
    out_pdf = os.path.join(SUB_DIR, 'Poverty_Aid_Identifier_VERSEHACK.pdf')
    c = rl_canvas.Canvas(out_pdf, pagesize=(W, H))

    def y_pt(top_in, h_in=0):
        return H - (top_in + h_in) * S

    def rrect(x, y, w, h, fill=WHITE, stroke=None, rad=6, lw=0.8):
        if fill:
            c.setFillColor(HexColor(fill))
        if stroke:
            c.setStrokeColor(HexColor(stroke))
            c.setLineWidth(lw)
        c.roundRect(x * S, y_pt(y, h), w * S, h * S, rad, fill=1 if fill else 0, stroke=1 if stroke else 0)

    def box(x, y, w, h, fill=WHITE, stroke=None, lw=0.8):
        if fill:
            c.setFillColor(HexColor(fill))
        if stroke:
            c.setStrokeColor(HexColor(stroke))
            c.setLineWidth(lw)
        c.rect(x * S, y_pt(y, h), w * S, h * S, fill=1 if fill else 0, stroke=1 if stroke else 0)

    def wrap_lines(text, font, size, max_w_pt):
        words = text.split(' ')
        lines, cur = [], ''
        for w in words:
            cand = (cur + ' ' + w).strip()
            if c.stringWidth(cand, font, size) <= max_w_pt:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def draw_text(x, y, w, text, size=11, color=TEXT_DARK, bold=False, align='left', leading=None, link=None):
        font = 'Helvetica-Bold' if bold else 'Helvetica'
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        lead = leading or size * 1.32
        max_w_pt = w * S
        cy = y * S
        all_lines = []
        for para in text.split('\n'):
            all_lines.extend(wrap_lines(para, font, size, max_w_pt) if para else [''])
        for line in all_lines:
            baseline = H - cy - size
            if align == 'center':
                c.drawCentredString((x + w / 2) * S, baseline, line)
            elif align == 'right':
                c.drawRightString((x + w) * S, baseline, line)
            else:
                c.drawString(x * S, baseline, line)
            cy += lead
        if link:
            c.linkURL(link, (x * S, H - cy, (x + w) * S, H - y * S), relative=0)

    def draw_bullets(x, y, w, items, size=10.5, color=TEXT_DARK, gap=5):
        cy = y
        for item in items:
            font = 'Helvetica'
            lines = wrap_lines(f'-  {item}', font, size, w * S)
            c.setFont(font, size)
            c.setFillColor(HexColor(color))
            for line in lines:
                c.drawString(x * S, H - cy * S - size, line)
                cy += (size * 1.28) / S
            cy += gap / S

    def draw_img(path, x, y, max_w, max_h, frame=BORDER):
        fw, fh = fit_image_dims(path, max_w, max_h)
        cx = x + (max_w - fw) / 2
        cy = y + (max_h - fh) / 2
        if frame:
            box(cx - 0.04, cy - 0.04, fw + 0.08, fh + 0.08, fill=WHITE, stroke=frame, lw=0.7)
        c.drawImage(ImageReader(path), cx * S, y_pt(cy, fh), fw * S, fh * S, mask='auto')

    def pdf_header(num, kicker, title):
        box(0, 0, 13.333, 7.5, fill=BG_LIGHT)
        box(0, 0, 4.44, 0.08, fill=SAFFRON)
        box(4.44, 0, 4.45, 0.08, fill=WHITE)
        box(8.89, 0, 4.45, 0.08, fill=EMERALD)
        draw_text(0.65, 0.30, 8.5, kicker.upper(), size=9.5, color=SAFFRON, bold=True)
        draw_text(0.65, 0.56, 11.8, title, size=22, color=NAVY, bold=True)
        box(0.65, 1.12, 1.2, 0.05, fill=SAFFRON)
        draw_text(0.65, 7.08, 9.5, 'Poverty Aid Identifier  |  VERSEHACK 1.0  |  Independent Student Prototype', size=8.5, color=TEXT_MUTED)
        draw_text(11.9, 7.08, 0.85, f'{num} / 8', size=9, color=TEXT_MUTED, bold=True, align='right')

    # Slide 1
    box(0, 0, 13.333, 7.5, fill=NAVY_DARK)
    box(0, 0, 4.44, 0.10, fill=SAFFRON)
    box(4.44, 0, 4.45, 0.10, fill=WHITE)
    box(8.89, 0, 4.45, 0.10, fill=EMERALD)
    rrect(0.70, 1.25, 3.3, 0.34, fill='#1E3A8A', rad=8)
    draw_text(0.75, 1.32, 3.2, 'VERSEHACK 1.0  |  ROUND 1 SUBMISSION', size=9, color='#FDE68A', bold=True, align='center')
    draw_text(0.70, 1.92, 6.8, 'Poverty Aid\nIdentifier', size=44, color=WHITE, bold=True, leading=48)
    draw_text(0.70, 3.55, 6.4, 'A verification-grounded, explainable, multilingual, and offline-capable welfare navigator for citizens across India.', size=15.5, color=TEXT_LIGHT)
    box(0.70, 4.82, 1.6, 0.06, fill=SAFFRON)
    draw_text(0.70, 5.08, 6.5, 'Team: [Team Name - Confirm Before Submitting]', size=12, color='#FDBA74', bold=True)
    draw_text(0.70, 5.44, 6.5, 'Members: [Member Names]  |  Institution: [College / Institute]', size=10.5, color=TEXT_LIGHT)
    draw_text(0.70, 5.98, 6.5, 'Independent student-developed civic-tech prototype (not an official government portal).', size=9.5, color='#94A3B8')
    draw_img(shot('home_desktop.png'), 7.65, 1.45, 5.0, 4.7, frame='#334155')
    draw_text(7.65, 6.24, 5.0, 'Live Prototype Landing Screen (Actual Render)', size=8.5, color='#94A3B8', align='center')
    c.showPage()

    # Slide 2
    pdf_header(2, 'Problem Statement', 'Why Eligible Citizens Still Miss Government Welfare Schemes')
    for idx, (hd, body, col) in enumerate([
        ('Fragmented Portals', 'Central & state schemes sit across separate websites with differing rules, forms, and terminology.', SAFFRON),
        ('Language & Literacy Gaps', 'Rules in dense bureaucratic English exclude rural & first-time smartphone users.', BLUE_ACCENT),
        ('Connectivity & Access', 'Unreliable rural networks and early Aadhaar/account demands cause drop-off before discovery.', EMERALD),
        ('Outdated / Misleading Advice', 'Generic chatbots & stale lists can surface closed schemes (e.g. Saubhagya) or fake submissions.', CRIMSON),
    ]):
        cx = 0.65 + idx * 3.05
        rrect(cx, 1.55, 2.85, 2.35, fill=WHITE, stroke=BORDER, rad=8)
        box(cx, 1.55, 2.85, 0.10, fill=col)
        draw_text(cx + 0.18, 1.82, 2.48, hd, size=13, color=NAVY, bold=True)
        draw_text(cx + 0.18, 2.28, 2.48, body, size=10.2, color=TEXT_MUTED)
    draw_text(0.65, 4.28, 12.0, 'TYPICAL CITIZEN FRICTION JOURNEY', size=10, color=NAVY, bold=True)
    for idx, (t, d) in enumerate([
        ('1. Unaware', 'Does not know which Central or State schemes exist'),
        ('2. Confused', 'Cannot decode age, income, BPL & exclusion rules'),
        ('3. Missing Docs', 'Lacks Income/BPL/UDID paper & knows no recovery path'),
        ('4. Drop-Off / Risk', 'Misses benefit or trusts unofficial middlemen / bad info'),
    ]):
        sx = 0.65 + idx * 3.08
        rrect(sx, 4.72, 2.68, 1.25, fill='#EFF6FF' if idx < 3 else CRIMSON_BG, stroke='#BFDBFE' if idx < 3 else '#FECACA', rad=8)
        draw_text(sx + 0.16, 4.90, 2.36, t, size=12, color=NAVY if idx < 3 else CRIMSON, bold=True)
        draw_text(sx + 0.16, 5.26, 2.36, d, size=9.8, color=TEXT_MUTED)
        if idx < 3:
            draw_text(sx + 2.70, 5.15, 0.36, '>', size=18, color=SAFFRON, bold=True, align='center')
    rrect(0.65, 6.22, 12.03, 0.56, fill=AMBER_BG, stroke='#FCD34D', rad=6)
    draw_text(0.85, 6.38, 11.6, 'Focus: Poverty Aid Identifier is a complementary last-mile guidance layer - NOT a replacement for official government portals.', size=10.2, color='#78350F', bold=True)
    c.showPage()

    # Slide 3
    pdf_header(3, 'Proposed Solution', 'End-to-End Citizen Guidance in English, Hindi & Marathi')
    draw_bullets(0.65, 1.48, 5.55, [
        'Low-friction multilingual intake (EN / HI / MR) - no Aadhaar required, optional phone & exact age.',
        'Transparent 0-225 Need Score across 10 deterministic parameters with full breakdown.',
        'Preliminary matching across 23 active Central + Maharashtra entries with verification status & caveats.',
        'Actionable document recovery guide: why needed, where to obtain, and next step if missing.',
        'Honest preparation worksheets (not submitted) + outcome tracking (/track-outcome) & complaint ledger.',
    ], size=10.8, color=TEXT_DARK, gap=7)
    rrect(0.65, 4.35, 5.55, 2.25, fill=WHITE, stroke=BORDER, rad=8)
    draw_text(0.85, 4.52, 5.15, 'CITIZEN JOURNEY FLOW (IMPLEMENTED)', size=9.5, color=SAFFRON, bold=True)
    for i, lbl in enumerate(['Choose\nLanguage', 'Minimal\nIntake', '10-Factor\nScore', 'Verified\nMatches', 'Docs &\nPrep Sheet']):
        bx = 0.80 + i * 1.07
        rrect(bx, 4.95, 0.90, 0.82, fill=NAVY if i % 2 == 0 else EMERALD, rad=6)
        draw_text(bx + 0.04, 5.12, 0.82, lbl, size=9, color=WHITE, bold=True, align='center')
        if i < 4:
            draw_text(bx + 0.90, 5.24, 0.17, '>', size=13, color=SAFFRON, bold=True, align='center')
    draw_text(0.85, 5.98, 5.15, 'Demo Persona (Synthetic): "Sunita", 62, rural Wardha (MH), Rs. 4,000/mo, kutcha, SC, chronic illness -> 125/225 with 10-factor breakdown.', size=8.8, color=TEXT_MUTED)
    draw_img(shot('eligibility_results.png'), 6.45, 1.45, 4.45, 5.20)
    draw_img(shot('home_mobile.png'), 11.05, 1.95, 1.85, 4.00)
    draw_text(6.45, 6.68, 4.45, 'Actual /eligibility Result Card (Demo Profile)', size=8.5, color=TEXT_MUTED, align='center')
    draw_text(11.00, 6.02, 1.95, 'Mobile PWA View', size=8.5, color=TEXT_MUTED, align='center')
    c.showPage()

    # Slide 4
    pdf_header(4, 'Innovation & Uniqueness', 'Verification-Grounded Civic Tech - Not Just Another Chatbot')
    for i, (t, d, col) in enumerate([
        ('Canonical Verification Registry', '27 entries: 8 Primary-Verified, 4 Evidence-Chain, 9 Partial, 2 Policy, 3 Duplicates merged, 1 Closed blocked.', EMERALD),
        ('Honest AI / Rules Separation', 'Python handles scoring & eligibility. Gemini explains, extracts & guides - never invents benefits or scores.', NAVY),
        ('Single-Source Offline Sync', 'scripts/sync_offline_data.py builds offline JS from Python with snapshot date & Node.js parity tests.', BLUE_ACCENT),
        ('Anti-Harm UX Safeguards', 'Blocks fake DigiLocker/submission wording; flags missing conditions; protects PII & escapes map popups.', SAFFRON),
    ]):
        py = 1.48 + i * 1.24
        rrect(0.65, py, 5.75, 1.06, fill=WHITE, stroke=BORDER, rad=7)
        box(0.65, py, 0.11, 1.06, fill=col)
        draw_text(0.90, py + 0.16, 5.35, t, size=12, color=NAVY, bold=True)
        draw_text(0.90, py + 0.48, 5.35, d, size=9.8, color=TEXT_MUTED)
    draw_text(6.75, 1.42, 6.0, 'LIVE COMPARISON FROM CANONICAL REGISTRY', size=9.5, color=SAFFRON, bold=True)
    draw_img(shot('scheme_verified.png'), 6.70, 1.75, 2.95, 3.85, frame=EMERALD)
    draw_img(shot('scheme_closed.png'), 9.85, 1.75, 2.95, 3.85, frame=CRIMSON)
    draw_text(6.70, 5.66, 2.95, 'Active - Verified Primary Doc\nShravan Bal (Rs. 1,500/mo GR)', size=8.8, color=EMERALD, bold=True, align='center')
    draw_text(9.85, 5.66, 2.95, 'Closed - Auto-Blocked\nSaubhagya (Closed 31 Mar 2022)', size=8.8, color=CRIMSON, bold=True, align='center')
    rrect(6.70, 6.18, 6.10, 0.58, fill=EMERALD_BG, stroke='#6EE7B7', rad=6)
    draw_text(6.85, 6.28, 5.80, 'Implemented Now: Registry gating, exact-age rules, offline sync, doc recovery.\nPlanned Next: Per-state JSON packs & authorized govt portal APIs.', size=8.8, color='#065F46', bold=True)
    c.showPage()

    # Slide 5
    pdf_header(5, 'Technology Stack & Methodology', 'Clear Separation: Deterministic Python Rules vs. Optional Gemini AI')
    for i, (t, d, col) in enumerate([
        ('Citizen Input', 'EN / HI / MR\nNo Aadhaar\nOpt. Phone & Age', NAVY),
        ('Validation', 'Type, Range & CSRF\nRejects negative\nincome / bad age', BLUE_ACCENT),
        ('Scoring Engine', 'Deterministic Python\n10 factors | 0-225\n(Not Gemini AI)', SAFFRON),
        ('Scheme Registry', 'scheme_verification\n23 active | 4 blocked\nExact-age rules', EMERALD),
        ('Gemini Layer', 'Optional | Grounded\nChat, Intake & OCR\n(in-memory only)', '#6D28D9'),
        ('Guidance & Track', 'Doc recovery, Prep\nworksheet, Outcome\n& SHA-256 ledger', NAVY_DARK),
    ]):
        px = 0.65 + i * 2.04
        rrect(px, 1.55, 1.80, 1.48, fill=col, rad=8)
        draw_text(px + 0.08, 1.74, 1.64, t, size=11, color=WHITE, bold=True, align='center')
        box(px + 0.25, 2.06, 1.30, 0.025, fill=WHITE)
        draw_text(px + 0.08, 2.20, 1.64, d, size=8.8, color='#F1F5F9', align='center')
        if i < 5:
            draw_text(px + 1.80, 2.12, 0.24, '>', size=15, color=SAFFRON, bold=True, align='center')
    for i, (hd, pts) in enumerate([
        ('Backend & Data', ['Python 3 + Flask 3.0 + Gunicorn', 'SQLite (WAL mode + busy timeout)', 'Salted Werkzeug hashes & CSRF', 'SHA-256 hash-chained audit_ledger']),
        ('Frontend & Offline', ['Responsive HTML5, CSS3 & Vanilla JS', 'PWA Service Worker + Manifest', 'Auto-synced static/offline-scoring.js', 'Leaflet.js + OSM (HTML-escaped)']),
        ('AI & Quality Assurance', ['google-genai (gemini-3.5-flash)', 'Dynamic registry-grounded prompt', 'In-memory OCR + rule fallback', '91 passing pytest + Node parity tests']),
    ]):
        bx = 0.65 + i * 4.10
        rrect(bx, 3.40, 3.82, 2.38, fill=WHITE, stroke=BORDER, rad=8)
        box(bx, 3.40, 3.82, 0.42, fill=NAVY)
        draw_text(bx + 0.16, 3.51, 3.50, hd, size=11.5, color=WHITE, bold=True)
        draw_bullets(bx + 0.16, 3.98, 3.50, pts, size=9.8, color=TEXT_DARK, gap=7)
    rrect(0.65, 6.08, 12.03, 0.66, fill='#EFF6FF', stroke='#93C5FD', rad=6)
    draw_text(0.85, 6.20, 11.63, 'Key Engineering Note: Scoring weights (Income 40, Age 30, Medical 30, Accident 25, Breadwinner Death 25, Housing 20, Family 20, Widow 15, Electricity 10, Ration 10 = 225) are fixed deterministic rules. Synthetic ML demo tab was removed to preserve technical credibility.', size=9.3, color='#1E3A8A')
    c.showPage()

    # Slide 6
    pdf_header(6, 'Feasibility & Scalability', 'Built Affordable Today - Clear Path to National Scale')
    rrect(0.65, 1.48, 5.75, 2.55, fill=WHITE, stroke=BORDER, rad=8)
    box(0.65, 1.48, 5.75, 0.42, fill=EMERALD)
    draw_text(0.85, 1.59, 5.35, 'PRESENT CAPABILITY (FEASIBLE TODAY)', size=10.5, color=WHITE, bold=True)
    draw_bullets(0.85, 2.04, 5.35, [
        'Free, open-source stack - zero paid database required.',
        'Live deployment active on Render free tier + local setup.',
        '91 automated tests passing (incl. Node.js offline parity).',
        'Graceful fallback when GEMINI_API_KEY is absent.',
        'Privacy-first design (no Aadhaar, optional phone).',
    ], size=9.9, color=TEXT_DARK, gap=5)
    rrect(6.90, 1.48, 5.78, 2.55, fill=WHITE, stroke=BORDER, rad=8)
    box(6.90, 1.48, 5.78, 0.42, fill=SAFFRON)
    draw_text(7.10, 1.59, 5.38, 'SCALING REQUIREMENTS (FUTURE WORK)', size=10.5, color=WHITE, bold=True)
    draw_bullets(7.10, 2.04, 5.38, [
        'Infrastructure: SQLite -> PostgreSQL, Redis & object storage.',
        'Multi-state: declarative per-state JSON packs + CI parity.',
        'Languages: extend EN/HI/MR bundles to more states.',
        'Operations: periodic GR review for 9 PARTIAL entries.',
        'Govt APIs (myScheme/UMANG/DigiLocker): formal approval.',
    ], size=9.9, color=TEXT_DARK, gap=5)
    draw_text(0.65, 4.32, 12.0, 'FOUR-STAGE SCALABILITY PATH', size=9.8, color=NAVY, bold=True)
    for i, (t, d, col) in enumerate([
        ('Stage 1 - Now', 'Flask + SQLite WAL\n23 Central + MH schemes\nEN/HI/MR | Offline PWA', EMERALD),
        ('Stage 2 - Multi-State', 'JSON scheme packs\nCommunity GR review\nMore regional languages', BLUE_ACCENT),
        ('Stage 3 - Pilot Scale', 'PostgreSQL + Redis\nSigned upload storage\nVerified NGO onboarding', SAFFRON),
        ('Stage 4 - Ecosystem', 'Authorized govt APIs\nLive IVR/SMS gateway\nDPDP security audit', NAVY),
    ]):
        sx = 0.65 + i * 3.08
        rrect(sx, 4.70, 2.75, 1.45, fill=WHITE, stroke=col, rad=8, lw=1.6)
        draw_text(sx + 0.16, 4.88, 2.43, t, size=11.5, color=col, bold=True)
        draw_text(sx + 0.16, 5.24, 2.43, d, size=9.6, color=TEXT_MUTED)
        if i < 3:
            draw_text(sx + 2.75, 5.26, 0.33, '>', size=16, color=SAFFRON, bold=True, align='center')
    rrect(0.65, 6.32, 12.03, 0.48, fill='#F1F5F9', stroke=BORDER, rad=6)
    draw_text(0.85, 6.46, 11.63, 'Honest Limit: Current Render free-tier uses ephemeral disk & SQLite; persistent multi-district rollout requires Stage 3 infrastructure.', size=9.2, color=TEXT_MUTED)
    c.showPage()

    # Slide 7
    pdf_header(7, 'Expected Impact & Future Scope', 'Who Benefits, How We Will Measure It & Honest Validation Status')
    for i, (t, d, col) in enumerate([
        ('Citizens', 'Discover potentially relevant schemes faster in EN/HI/MR without upfront Aadhaar barriers.', NAVY),
        ('Rural Communities', 'Offline snapshot parity & plain-language doc recovery reduce repeated office trips.', EMERALD),
        ('Volunteers / NGOs', 'Consistent scoring, printable prep sheets & structured outcome follow-up.', SAFFRON),
        ('Administrators', 'Aggregated, PII-free complaint heatmap & hash-chained grievance status audit log.', BLUE_ACCENT),
    ]):
        ax = 0.65 + i * 3.05
        rrect(ax, 1.48, 2.85, 1.60, fill=WHITE, stroke=BORDER, rad=8)
        box(ax, 1.48, 2.85, 0.08, fill=col)
        draw_text(ax + 0.16, 1.70, 2.52, t, size=12, color=col, bold=True)
        draw_text(ax + 0.16, 2.04, 2.52, d, size=9.6, color=TEXT_MUTED)
    rrect(0.65, 3.35, 5.85, 3.35, fill=WHITE, stroke=BORDER, rad=8)
    draw_text(0.85, 3.52, 5.45, 'PROPOSED EVALUATION METRICS (NOT YET MEASURED)', size=9.5, color=SAFFRON, bold=True)
    draw_bullets(0.85, 3.94, 5.45, [
        'Discovery time: minutes from landing page to verified shortlist.',
        'Rule accuracy: agreement vs. verified official case scenarios.',
        'Task completion: completing intake & reading next steps unassisted.',
        'Accessibility: Marathi/Hindi clarity & low-cost Android offline use.',
        'Referral clarity: reaching official portal/office & doc checklist.',
    ], size=10, color=TEXT_DARK, gap=7)
    rrect(6.75, 3.35, 5.93, 3.35, fill=WHITE, stroke=BORDER, rad=8)
    draw_text(6.95, 3.52, 5.53, 'VALIDATION TIERS & FUTURE SCOPE', size=9.5, color=EMERALD, bold=True)
    draw_bullets(6.95, 3.94, 5.53, [
        'Developer Testing (Done): 91 passing unit, integration, security & offline parity tests.',
        'Clinic Review (Existing): Informal rural clinic feedback from Doctor Association, Hinganghat (distinct from beneficiary outcomes).',
        'Pilot Testing (Planned): Consented usability sessions per VALIDATION_PLAN.md (5-10 citizens, 2-3 volunteers).',
    ], size=9.8, color=TEXT_DARK, gap=6)
    rrect(6.95, 5.65, 5.53, 0.86, fill='#F8FAFC', stroke=BORDER, rad=6)
    draw_text(7.10, 5.78, 5.23, 'Future Scope: Complete verification of 9 PARTIAL schemes | Add MNREGA/PM-KISAN/IGNDPS after GR check | Live IVR/SMS | Security audit.', size=9.0, color=TEXT_MUTED)
    c.showPage()

    # Slide 8
    box(0, 0, 13.333, 7.5, fill=NAVY_DARK)
    box(0, 0, 4.44, 0.10, fill=SAFFRON)
    box(4.44, 0, 4.45, 0.10, fill=WHITE)
    box(8.89, 0, 4.45, 0.10, fill=EMERALD)
    draw_text(0.65, 0.35, 8.0, 'PROTOTYPE, DEMO & CLOSING', size=9.5, color=SAFFRON, bold=True)
    draw_text(0.65, 0.62, 11.8, 'Built to Help Real People - Honest, Explainable & Ready to Demo', size=21.5, color=WHITE, bold=True)
    draw_img(shot('documents_mr.png'), 0.65, 1.38, 3.80, 3.10, frame='#334155')
    draw_img(shot('apply_prep.png'), 4.68, 1.38, 3.80, 3.10, frame='#334155')
    draw_img(shot('heatmap.png'), 8.71, 1.38, 3.97, 3.10, frame='#334155')
    draw_text(0.65, 4.56, 3.80, 'Marathi Doc Recovery Guide', size=8.8, color=TEXT_LIGHT, align='center')
    draw_text(4.68, 4.56, 3.80, 'Honest Prep-Only Worksheet', size=8.8, color=TEXT_LIGHT, align='center')
    draw_text(8.71, 4.56, 3.97, 'Privacy-Preserving Heatmap', size=8.8, color=TEXT_LIGHT, align='center')
    rrect(0.65, 5.05, 8.95, 1.65, fill='#0F2557', stroke='#334155', rad=8)
    draw_text(0.90, 5.22, 8.45, 'VERIFIED PROJECT LINKS (CLICKABLE)', size=9.2, color='#FDBA74', bold=True)
    draw_text(0.90, 5.58, 8.45, f'GitHub Repository:  {GITHUB_URL}', size=10.8, color='#93C5FD', bold=True, link=GITHUB_URL)
    draw_text(0.90, 5.94, 8.45, f'Live Prototype URL:  {LIVE_URL}', size=10.8, color='#6EE7B7', bold=True, link=LIVE_URL)
    draw_text(0.90, 6.32, 8.45, 'Note: Latest Phase 1-4 upgrades are verified locally (91/91 tests passing); deploy pending owner approval.', size=8.8, color='#CBD5E1')
    rrect(9.90, 5.05, 2.78, 1.65, fill=WHITE, rad=8)
    c.drawImage(ImageReader(QR_PATH), 10.12 * S, y_pt(5.17, 1.40), 1.40 * S, 1.40 * S)
    draw_text(11.55, 5.45, 1.06, 'Scan for\nLive\nPrototype\n(Render)', size=8.8, color=NAVY, bold=True)
    draw_text(0.65, 6.96, 10.5, '"Welfare tech earns trust by never misleading vulnerable citizens."   |   Team: [Team Name Placeholder]', size=9.5, color='#FDE68A', bold=True)
    draw_text(11.8, 6.96, 0.9, '8 / 8', size=9, color='#94A3B8', bold=True, align='right')
    c.showPage()
    c.save()
    print(f'[OK] Saved PDF (8 pages): {out_pdf}')


if __name__ == '__main__':
    build_pptx()
    build_pdf()
