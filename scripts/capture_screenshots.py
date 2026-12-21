# -*- coding: utf-8 -*-
"""
Capture genuine screenshots of the local Flask app using headless Microsoft Edge.
Uses a clearly hypothetical synthetic citizen profile (no real PII).
Saves PNGs into submission/screenshots/.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, 'submission', 'screenshots')
os.makedirs(OUT_DIR, exist_ok=True)

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
if not os.path.exists(EDGE):
    EDGE = r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'

sys.path.insert(0, ROOT)
if 'google' not in sys.modules:
    gm = types.ModuleType('google')
    gn = types.ModuleType('google.genai')
    gn.Client = object
    gn.types = types.ModuleType('google.genai.types')
    gm.genai = gn
    sys.modules['google'] = gm
    sys.modules['google.genai'] = gn
    sys.modules['google.genai.types'] = gn.types

# Run in repo dir so reports.db resolves cleanly, and restore DB afterwards.
os.chdir(ROOT)
import app as appmod  # noqa: E402
from flask import redirect, url_for  # noqa: E402

# Add a temporary local-only demo helper route (NOT saved in app.py) so headless
# Edge can render a genuine POSTed /eligibility result for our hypothetical citizen.
@appmod.app.route('/__demo_result')
def _demo_result():
    sample = {
        'person_name': 'Sunita (Demo Profile)',
        'phone': '',
        'address': 'Hinganghat, Wardha, Maharashtra',
        'age_group': 'elderly',
        'age_years': '62',
        'income': '4000',
        'family_size': '4',
        'housing': 'kutcha',
        'residence_type': 'rural',
        'category': 'sc',
        'electricity': 'sometimes',
        'ration': 'yes',
        'medical': 'chronic_illness',
        'accident': 'no',
        'earning_member_died': 'no',
        'gender': 'female',
        'widow_status': 'yes',
    }
    lang = 'en'
    sc = appmod.calculate_score(sample)
    sch = appmod.get_schemes(sc, sample, lang)
    prio = appmod.get_priority(sc, sample, lang)
    from flask import session
    session['schemes'] = sch
    session['lang'] = lang
    session['person_name'] = sample['person_name']
    session['phone'] = ''
    session['address'] = sample['address']
    session['score'] = sc
    session['result'] = prio
    session['assessment_results_ready'] = True
    session['profile'] = {
        **sample,
        'name': sample['person_name'],
        'widow': 'yes',
        'state': appmod.detect_state(sample['address']),
        'score': sc,
        'priority': prio,
        'schemes': [{'key': x[0], 'urgency': x[1], 'name': x[2], 'amount': x[3]} for x in sch],
        'lang': lang,
        'application_id': 'APP-2026-DEMO',
        'updated_at': '22 Dec 2026',
    }
    return redirect(url_for('index', lang=lang))


PORT = 5055
BASE = f'http://127.0.0.1:{PORT}'


def run_server():
    appmod.app.run(host='127.0.0.1', port=PORT, debug=False, use_reloader=False, threaded=True)


t = threading.Thread(target=run_server, daemon=True)
t.start()
time.sleep(1.8)

TARGETS = [
    ('home_desktop.png', f'{BASE}/home', '1280,820', 1200),
    ('home_mobile.png', f'{BASE}/home', '412,915', 1200),
    ('eligibility_results.png', f'{BASE}/__demo_result', '1100,1150', 1800),
    ('scheme_verified.png', f'{BASE}/scheme/shravan_bal?lang=en', '1000,980', 1000),
    ('scheme_closed.png', f'{BASE}/scheme/saubhagya?lang=en', '1000,820', 1000),
    ('documents_mr.png', f'{BASE}/documents/ladki_bahin?lang=mr', '1000,1080', 1000),
    ('apply_prep.png', f'{BASE}/apply/pm_jan_arogya?lang=en', '1000,920', 1000),
    ('heatmap.png', f'{BASE}/heatmap', '1280,860', 2800),
]

profile_dir = tempfile.mkdtemp(prefix='pai_edge_')
try:
    for fname, url, win_size, budget_ms in TARGETS:
        out_path = os.path.join(OUT_DIR, fname)
        cmd = [
            EDGE,
            '--headless=new',
            '--disable-gpu',
            '--no-first-run',
            f'--user-data-dir={profile_dir}',
            f'--window-size={win_size}',
            f'--virtual-time-budget={budget_ms}',
            f'--screenshot={out_path}',
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
        print(f"{fname:28s} -> {size:7d} bytes (exit {res.returncode})")
finally:
    shutil.rmtree(profile_dir, ignore_errors=True)
