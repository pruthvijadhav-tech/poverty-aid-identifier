# -*- coding: utf-8 -*-
"""
Phase 1 verification suite — integration, security, eligibility, offline parity,
privacy, localization, and Doctor Association testimonial preservation tests.
"""
import hashlib
import io
import json
import os
import subprocess
import sys
import types

import pytest

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

if 'google' not in sys.modules:
    google_mod = types.ModuleType('google')
    genai_mod = types.ModuleType('google.genai')
    genai_mod.Client = object
    genai_mod.types = types.ModuleType('google.genai.types')
    google_mod.genai = genai_mod
    sys.modules['google'] = google_mod
    sys.modules['google.genai'] = genai_mod
    sys.modules['google.genai.types'] = genai_mod.types

import app as appmod  # noqa: E402
import scheme_verification as sv  # noqa: E402

DOCTOR_TESTIMONIAL_SHA256 = '7cbe28f50339d10fec9041aed88a431b4a16604b3f1e2ccca3a88d353e72fd32'


def _get_csrf(client, get_url='/eligibility'):
    client.get(get_url)
    with client.session_transaction() as sess:
        return sess.get('csrf_token', '')


@pytest.fixture()
def client():
    appmod.app.config['TESTING'] = True
    appmod.app.config['CSRF_ENABLED'] = True
    appmod.request_counts.clear()
    with appmod.app.test_client() as c:
        yield c


# ---------- Protected Doctor Association Testimonial ----------

def test_doctor_testimonial_exact_sha256_preserved():
    home_path = os.path.join(ROOT, 'templates', 'home.html')
    with open(home_path, 'r', encoding='utf-8') as f:
        src = f.read()
    start = src.index('<div class="feedback-sec">')
    end = src.index('</div>\n<div class="install-banner"', start) + len('</div>')
    block = src[start:end]
    actual = hashlib.sha256(block.encode('utf-8')).hexdigest()
    assert actual == DOCTOR_TESTIMONIAL_SHA256, (
        f'Protected Doctor Association testimonial changed! Expected {DOCTOR_TESTIMONIAL_SHA256}, got {actual}'
    )


# ---------- Home & Stale Claims Removal ----------

def test_home_no_impersonation_no_mnrega_no_fake_counts(client):
    res = client.get('/home')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'भारत सरकार - कल्याण पोर्टल' not in html
    assert 'MNREGA' not in html
    assert '270M+' not in html
    assert 'powered by Google Gemini AI' not in html
    assert '23 Active Schemes' in html
    assert "'start-btn'" in html


# ---------- Synthetic ML Disabled ----------

def test_ml_metrics_disabled_and_no_nfhs5_claim(client):
    res = client.get('/api/ml-metrics')
    assert res.status_code == 200
    payload = res.get_json()
    assert payload['success'] is False
    assert payload['status'] == 'disabled'
    assert 'NFHS-5' not in json.dumps(payload)
    assert '87' not in json.dumps(payload)

    with open(os.path.join(ROOT, 'templates', 'admin.html'), encoding='utf-8') as f:
        admin_html = f.read()
    assert 'tab-ml-model' not in admin_html
    assert 'NFHS-5' not in admin_html


# ---------- Scoring Validation & Breakdown ----------

def test_calculate_score_safe_on_invalid_and_negative_inputs():
    assert appmod.calculate_score({}) == 0
    assert appmod.calculate_score({'income': '-5000', 'family_size': 'abc'}) == 0
    assert appmod.calculate_score({'income': '', 'family_size': ''}) == 0
    assert appmod.calculate_score({'income': 'notanumber', 'family_size': '-3'}) == 0


def test_score_breakdown_has_10_parameters_and_matches_total():
    sample = {
        'age_group': 'elderly', 'income': '4000', 'family_size': '5',
        'housing': 'kutcha', 'electricity': 'no', 'ration': 'no',
        'medical': 'chronic_illness', 'accident': 'no',
        'earning_member_died': 'yes', 'widow_status': 'yes',
    }
    total = appmod.calculate_score(sample)
    breakdown = appmod.get_score_breakdown(sample, 'en')
    assert len(breakdown) == 10
    assert sum(item['points'] for item in breakdown) == total
    assert sum(item['max'] for item in breakdown) == 225


def test_eligibility_rejects_negative_income_and_bad_family_size(client):
    csrf = _get_csrf(client, '/eligibility')
    res = client.post('/eligibility', data={
        'csrf_token': csrf, 'lang': 'en', 'consent': 'on',
        'age_group': 'adult', 'income': '-100', 'family_size': '3',
    })
    assert res.status_code == 200
    assert 'cannot be negative' in res.get_data(as_text=True).lower()

    res2 = client.post('/eligibility', data={
        'csrf_token': csrf, 'lang': 'en', 'consent': 'on',
        'age_group': 'adult', 'income': '4000', 'family_size': '0',
    })
    assert res2.status_code == 200
    assert 'family size' in res2.get_data(as_text=True).lower()


# ---------- Official Eligibility Corrections ----------

def test_ladki_bahin_gender_rules():
    base = {
        'age_group': 'adult', 'income': '8000', 'family_size': '3',
        'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'address': 'Wardha, Maharashtra',
    }
    male_keys = [s[0] for s in appmod.get_schemes(20, {**base, 'gender': 'male'}, 'en')]
    assert 'ladki_bahin' not in male_keys
    other_keys = [s[0] for s in appmod.get_schemes(20, {**base, 'gender': 'other'}, 'en')]
    assert 'ladki_bahin' not in other_keys
    female_keys = [s[0] for s in appmod.get_schemes(20, {**base, 'gender': 'female'}, 'en')]
    assert 'ladki_bahin' in female_keys
    # Missing gender includes with confirmation note rather than silently dropping
    unknown_keys = [s[0] for s in appmod.get_schemes(20, base, 'en')]
    assert 'ladki_bahin' in unknown_keys
    assert 'Gender not specified' in appmod.get_scheme_match_notes('ladki_bahin', base, 'en')


def test_widow_pension_distinguishes_male_widower():
    base = {
        'age_group': 'adult', 'income': '4000', 'family_size': '2',
        'housing': 'kutcha', 'electricity': 'yes', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'widow_status': 'yes', 'address': 'Pune, Maharashtra',
    }
    male_keys = [s[0] for s in appmod.get_schemes(60, {**base, 'gender': 'male'}, 'en')]
    assert 'widow_pension' not in male_keys
    female_keys = [s[0] for s in appmod.get_schemes(60, {**base, 'gender': 'female'}, 'en')]
    assert 'widow_pension' in female_keys


def test_old_age_pension_requires_low_income_or_no_ration():
    base = {
        'age_group': 'elderly', 'family_size': '2',
        'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'address': 'Lucknow, Uttar Pradesh',
    }
    high_inc_keys = [s[0] for s in appmod.get_schemes(25, {**base, 'income': '35000'}, 'en')]
    assert 'old_age_pension' not in high_inc_keys
    low_inc_keys = [s[0] for s in appmod.get_schemes(65, {**base, 'income': '4000'}, 'en')]
    assert 'old_age_pension' in low_inc_keys


def test_ujjwala_no_electricity_proxy_and_never_recommends_closed_saubhagya():
    # High-income household without electricity should NOT trigger Ujjwala or Saubhagya
    data_high = {
        'age_group': 'adult', 'gender': 'female', 'income': '35000', 'family_size': '2',
        'housing': 'pucca', 'electricity': 'no', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'address': 'Nagpur, Maharashtra',
    }
    keys_high = [s[0] for s in appmod.get_schemes(10, data_high, 'en')]
    assert 'saubhagya' not in keys_high
    assert 'ujjwala' not in keys_high
    # Low-income adult woman household SHOULD see Ujjwala even with electricity
    data_low = {**data_high, 'income': '4000', 'electricity': 'yes'}
    keys_low = [s[0] for s in appmod.get_schemes(50, data_low, 'en')]
    assert 'ujjwala' in keys_low
    assert 'saubhagya' not in keys_low
    # Male adult should not be told he personally qualifies under Ujjwala
    keys_male = [s[0] for s in appmod.get_schemes(50, {**data_low, 'gender': 'male'}, 'en')]
    assert 'ujjwala' not in keys_male


def test_chat_intake_passes_gender_residence_and_category():
    prof = appmod.build_profile_from_intake({
        'age_years': 62, 'gender': 'male', 'income': 4000, 'family_size': 3,
        'housing': 'kutcha', 'residence_type': 'rural', 'category': 'sc',
        'address': 'Hinganghat, Wardha, Maharashtra',
    }, 'en')
    keys = [sc['key'] for sc in prof['schemes']]
    assert 'ladki_bahin' not in keys
    assert 'pm_awas_gramin' in keys
    assert 'gharkul' in keys
    reply = appmod.format_case_worker_reply(prof, 'en')
    assert prof['application_id'] in reply
    assert '/track-outcome' in reply


# ---------- Broken Routes Fixed: /track-outcome & /track ----------

def test_track_outcome_works_and_hides_pii(client):
    res = client.get('/track-outcome')
    assert res.status_code == 200
    assert 'Application ID' in res.get_data(as_text=True)

    csrf = _get_csrf(client, '/track-outcome')
    res_miss = client.post('/track-outcome', data={'csrf_token': csrf, 'application_id_input': 'APP-DOES-NOT-EXIST'})
    assert res_miss.status_code == 200
    assert 'No outcome record' in res_miss.get_data(as_text=True)

    # Full citizen journey -> outcome lookup
    csrf = _get_csrf(client, '/eligibility')
    post_res = client.post('/eligibility', data={
        'csrf_token': csrf, 'lang': 'en', 'consent': 'on',
        'person_name': 'ConfidentialTestCitizen', 'phone': '',
        'address': 'Hinganghat, Wardha, Maharashtra',
        'age_group': 'elderly', 'income': '4000', 'family_size': '4',
        'housing': 'kutcha', 'residence_type': 'rural', 'category': 'sc',
        'electricity': 'sometimes', 'ration': 'yes', 'medical': 'chronic_illness',
        'accident': 'no', 'earning_member_died': 'no', 'gender': 'female', 'widow_status': 'yes',
    }, follow_redirects=True)
    assert post_res.status_code == 200
    html = post_res.get_data(as_text=True)
    assert 'Deterministic Need Score' in html
    assert 'How your score was calculated' in html
    assert 'Official Scheme List' not in html
    assert '/eligibility?lang=en' in html  # Check Another Person link fixed

    with client.session_transaction() as sess:
        app_id = sess['profile']['application_id']
    track_res = client.get(f'/track-outcome?id={app_id}')
    assert track_res.status_code == 200
    thtml = track_res.get_data(as_text=True)
    assert app_id in thtml
    assert 'ConfidentialTestCitizen' not in thtml  # PII hidden on public lookup


def test_track_complaint_page_loads(client):
    res = client.get('/track')
    assert res.status_code == 200
    assert 'PAI-2026-XXXX' in res.get_data(as_text=True)
    csrf = _get_csrf(client, '/track')
    res_miss = client.post('/track', data={'csrf_token': csrf, 'tracking_id_input': 'PAI-9999-9999'})
    assert res_miss.status_code == 200
    assert 'No complaint found' in res_miss.get_data(as_text=True)


# ---------- Application Preparation Flow (Honest Framing) ----------

def test_apply_is_honest_prep_only_without_fake_digilocker(client):
    res = client.get('/apply/pm_jan_arogya?lang=en')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'Application preparation only. This form has not been submitted to any government authority.' in html
    assert 'DigiLocker Direct Fetch' not in html
    assert 'bank_account' not in html
    assert 'https://pmjay.gov.in' in html

    csrf = _get_csrf(client, '/apply/pm_jan_arogya')
    post_res = client.post('/apply/pm_jan_arogya', data={
        'csrf_token': csrf, 'full_name': 'Prep Test', 'state': 'Maharashtra',
    })
    assert post_res.status_code == 200
    phtml = post_res.get_data(as_text=True)
    assert 'PREP-2026-' in phtml
    assert 'Not Submitted to Government' in phtml
    assert 'Application Submitted!' not in phtml

    pr = client.get('/apply/pm_jan_arogya/print?lang=mr')
    assert pr.status_code == 200
    prhtml = pr.get_data(as_text=True)
    assert 'महाराष्ट्र शासन' not in prhtml
    assert 'Rajesh Kumar' not in prhtml
    assert '125/225' not in prhtml


# ---------- Heatmap, Security, CSRF, Upload, Roles ----------

def test_heatmap_uses_real_fake_count_and_escapes_xss(client):
    res = client.get('/heatmap')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'escapeHtml' in html
    assert 'does <strong>not</strong> measure or infer' in html


def test_csrf_enforced_and_story_moderation_is_admin_post_only(client):
    assert client.post('/eligibility', data={'age_group': 'adult'}).status_code == 400
    assert client.post('/admin/login', data={'username': 'admin', 'password': 'x'}).status_code == 400
    assert client.post('/stories/submit', data={'name': 'A'}).status_code == 400
    assert client.get('/admin/stories/approve/1').status_code == 405
    assert client.get('/admin/stories/reject/1').status_code == 405

    # Volunteer role must be denied access to story moderation
    with client.session_transaction() as sess:
        sess['admin_logged_in'] = True
        sess['admin_role'] = 'volunteer'
        sess['admin_username'] = 'vol_test'
    assert client.get('/admin/stories').status_code in (302, 403)


def test_corruption_upload_rejects_bad_extension(client):
    csrf = _get_csrf(client, '/corruption')
    res = client.post('/corruption', data={
        'csrf_token': csrf, 'action': 'submit_report', 'lang': 'en',
        'scheme': 'PM Jan Arogya', 'location': 'Wardha',
        'proof_file': (io.BytesIO(b'<script>alert(1)</script>'), 'evil.html', 'text/html'),
    }, content_type='multipart/form-data')
    assert res.status_code == 400


# ---------- Gemini Grounding & Localization ----------

def test_chatbot_prompt_and_fallback_grounding():
    block = appmod.build_verified_schemes_prompt_block('en')
    assert 'Saubhagya' not in block
    assert 'PM Jan Arogya' in block
    assert appmod._get_active_scheme_count() == 23

    fb = appmod.get_fallback_answer('how is my need score calculated?', 'en')
    assert '10 transparent parameters' in fb
    assert 'Widow status (15 pts)' in fb
    assert '225' in fb

    assert appmod.get_priority(65, {'age_group': 'adult', 'medical': 'none', 'accident': 'no'}, 'mr') != \
        appmod.get_priority(65, {'age_group': 'adult', 'medical': 'none', 'accident': 'no'}, 'en')


# ---------- Online / Offline Parity Check via Node ----------

def test_offline_js_matches_python_canonical_engine():
    profiles = [
        {'age_group': 'elderly', 'gender': 'female', 'widow_status': 'yes', 'income': '4000',
         'family_size': '4', 'housing': 'kutcha', 'residence_type': 'rural', 'category': 'sc',
         'electricity': 'no', 'ration': 'no', 'medical': 'chronic_illness',
         'accident': 'no', 'earning_member_died': 'yes', 'address': 'Hinganghat, Maharashtra'},
        {'age_group': 'adult', 'gender': 'male', 'widow_status': 'yes', 'income': '8000',
         'family_size': '3', 'housing': 'pucca', 'residence_type': 'urban', 'category': 'general',
         'electricity': 'yes', 'ration': 'yes', 'medical': 'none',
         'accident': 'no', 'earning_member_died': 'no', 'address': 'Pune, Maharashtra'},
        {'age_group': 'child', 'gender': 'female', 'widow_status': 'no', 'income': '15000',
         'family_size': '6', 'housing': 'homeless', 'residence_type': 'urban', 'category': 'obc',
         'electricity': 'sometimes', 'ration': 'yes', 'medical': 'disability',
         'accident': 'yes', 'earning_member_died': 'no', 'address': 'Lucknow, Uttar Pradesh'},
        {'age_group': 'elderly', 'gender': 'male', 'widow_status': 'no', 'income': '35000',
         'family_size': '2', 'housing': 'pucca', 'residence_type': 'urban', 'category': 'general',
         'electricity': 'yes', 'ration': 'yes', 'medical': 'none',
         'accident': 'no', 'earning_member_died': 'no', 'address': 'Mumbai, Maharashtra'},
    ]
    js_path = os.path.join(ROOT, 'static', 'offline-scoring.js').replace('\\', '/')
    node_script = (
        f"const m = require({json.dumps(js_path)}); "
        f"const profiles = {json.dumps(profiles)}; "
        "const out = profiles.map(p => ({en: m.checkEligibilityOffline(p, 'en'), hi: m.checkEligibilityOffline(p, 'hi'), mr: m.checkEligibilityOffline(p, 'mr')})); "
        "console.log(JSON.stringify({snapshot: m.OFFLINE_SNAPSHOT_DATE, out}));"
    )
    proc = subprocess.run(['node', '-e', node_script], capture_output=True, text=True, check=True)
    res = json.loads(proc.stdout)
    assert res['snapshot'] == sv.RESEARCH_DATE

    for idx, p in enumerate(profiles):
        for lang in ('en', 'hi', 'mr'):
            py_score = appmod.calculate_score(p)
            py_prio = appmod.get_priority(py_score, p, lang)
            py_keys = [s[0] for s in appmod.get_schemes(py_score, p, lang)]
            js_entry = res['out'][idx][lang]
            js_keys = [s[0] for s in js_entry['schemes']]
            assert js_entry['score'] == py_score, f'Score mismatch profile {idx} {lang}'
            assert js_entry['priority'] == py_prio, f'Priority mismatch profile {idx} {lang}'
            assert js_keys == py_keys, f'Scheme keys mismatch profile {idx} {lang}: {js_keys} != {py_keys}'
            assert 'saubhagya' not in js_keys
            assert 'ayushman' not in js_keys
            assert 'accessible_india' not in js_keys
