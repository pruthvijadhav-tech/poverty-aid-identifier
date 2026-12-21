# -*- coding: utf-8 -*-
"""
Phase 2-4 Integration & Regression Suite:
  - Exact-age official eligibility rules (21-65, 40+, 60+, 65+, 70+ universal)
  - Document recovery guidance (EN/HI/MR)
  - /privacy notice page
  - Chatbot XSS hardening & language init
  - Exact-age online/offline Node.js parity
  - Key page smoke checks (EN/HI/MR) & admin auth checks
"""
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
    gm = types.ModuleType('google')
    gn = types.ModuleType('google.genai')
    gn.Client = object
    gn.types = types.ModuleType('google.genai.types')
    gm.genai = gn
    sys.modules['google'] = gm
    sys.modules['google.genai'] = gn
    sys.modules['google.genai.types'] = gn.types

import app as appmod  # noqa: E402
import document_guidance as dg  # noqa: E402
import scheme_verification as sv  # noqa: E402


@pytest.fixture()
def client():
    appmod.app.config['TESTING'] = True
    appmod.app.config['CSRF_ENABLED'] = True
    appmod.request_counts.clear()
    with appmod.app.test_client() as c:
        yield c


def test_exact_age_rules_official_thresholds():
    # Ladki Bahin: 21-65 only
    base_mh_f = {
        'age_group': 'adult', 'gender': 'female', 'income': '8000', 'family_size': '3',
        'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'address': 'Wardha, Maharashtra',
    }
    assert 'ladki_bahin' not in [s[0] for s in appmod.get_schemes(20, {**base_mh_f, 'age_years': '19'}, 'en')]
    assert 'ladki_bahin' in [s[0] for s in appmod.get_schemes(20, {**base_mh_f, 'age_years': '25'}, 'en')]
    assert 'ladki_bahin' not in [s[0] for s in appmod.get_schemes(20, {**base_mh_f, 'age_years': '68'}, 'en')]

    # IGNWPS: 40+
    assert 'widow_pension' not in [s[0] for s in appmod.get_schemes(40, {**base_mh_f, 'widow_status': 'yes', 'age_years': '32'}, 'en')]
    assert 'widow_pension' in [s[0] for s in appmod.get_schemes(40, {**base_mh_f, 'widow_status': 'yes', 'age_years': '45'}, 'en')]

    # Annapurna & Vayoshri: 65+ (62 gets IGNOAPS but not Annapurna/Vayoshri)
    eld_mh = {**base_mh_f, 'age_group': 'elderly', 'medical': 'chronic_illness'}
    keys_62 = [s[0] for s in appmod.get_schemes(65, {**eld_mh, 'age_years': '62'}, 'en')]
    assert 'old_age_pension' in keys_62
    assert 'annapurna' not in keys_62
    assert 'vayoshri_mh' not in keys_62
    keys_66 = [s[0] for s in appmod.get_schemes(65, {**eld_mh, 'age_years': '66'}, 'en')]
    assert 'annapurna' in keys_66
    assert 'vayoshri_mh' in keys_66

    # AB-PMJAY 70+ universal expansion (even high income, no medical issue)
    senior_72 = {
        'age_group': 'elderly', 'age_years': '72', 'gender': 'male', 'income': '50000',
        'family_size': '2', 'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
        'medical': 'none', 'accident': 'no', 'earning_member_died': 'no',
        'address': 'Pune, Maharashtra',
    }
    assert 'pm_jan_arogya' in [s[0] for s in appmod.get_schemes(25, senior_72, 'en')]


def test_exact_age_validation_rejects_out_of_range(client):
    client.get('/eligibility')
    with client.session_transaction() as sess:
        csrf = sess['csrf_token']
    res = client.post('/eligibility', data={
        'csrf_token': csrf, 'lang': 'en', 'consent': 'on',
        'age_group': 'adult', 'age_years': '150', 'income': '4000', 'family_size': '2',
    })
    assert res.status_code == 200
    assert 'invalid' in res.get_data(as_text=True).lower()


def test_document_recovery_guidance_in_all_languages(client):
    for lang in ('en', 'hi', 'mr'):
        g = dg.get_document_guidance('Income Certificate', lang)
        assert g is not None
        assert g['why_needed'] and g['where_to_get'] and g['if_missing']
    res = client.get('/documents/ladki_bahin?lang=mr')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'कुठून मिळवावे:' in html
    assert 'उपलब्ध नसल्यास:' in html
    assert 'Not Submitted' in html


def test_privacy_page_and_scheme_detail_labels(client):
    res = client.get('/privacy')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'independent student-developed prototype' in html
    assert 'strictly in memory' in html

    sd = client.get('/scheme/pm_jan_arogya?lang=en')
    assert sd.status_code == 200
    assert 'Prepare Application Worksheet (Not Submitted)' in sd.get_data(as_text=True)


def test_chatbot_xss_safe_and_lang_init(client):
    res = client.get('/chatbot?lang=mr')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'createTextNode' in html
    assert "div.innerHTML = '<div class=\"msg-avatar\">'" not in html
    assert 'initLangFromUrl' in html


def test_index_js_phone_optional_and_privacy_translations_fixed(client):
    res = client.get('/eligibility?lang=en')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "phone.value.trim() !== '' &&" in html
    assert 'only be shared with authorized government officers' not in html
    assert 'id="age_years"' in html


def test_exact_age_online_offline_parity_node():
    profiles = [
        {'age_group': 'elderly', 'age_years': '72', 'gender': 'male', 'income': '50000',
         'family_size': '2', 'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
         'medical': 'none', 'accident': 'no', 'earning_member_died': 'no', 'address': 'Pune, Maharashtra'},
        {'age_group': 'elderly', 'age_years': '62', 'gender': 'female', 'widow_status': 'yes', 'income': '4000',
         'family_size': '3', 'housing': 'kutcha', 'residence_type': 'rural', 'category': 'sc',
         'electricity': 'yes', 'ration': 'yes', 'medical': 'chronic_illness', 'accident': 'no',
         'earning_member_died': 'no', 'address': 'Hinganghat, Maharashtra'},
        {'age_group': 'adult', 'age_years': '19', 'gender': 'female', 'widow_status': 'yes', 'income': '4000',
         'family_size': '2', 'housing': 'pucca', 'electricity': 'yes', 'ration': 'yes',
         'medical': 'none', 'accident': 'no', 'earning_member_died': 'no', 'address': 'Wardha, Maharashtra'},
    ]
    js_path = os.path.join(ROOT, 'static', 'offline-scoring.js').replace('\\', '/')
    node_cmd = (
        f"const m = require({json.dumps(js_path)}); "
        f"const ps = {json.dumps(profiles)}; "
        "console.log(JSON.stringify(ps.map(p => m.checkEligibilityOffline(p, 'mr'))));"
    )
    proc = subprocess.run(['node', '-e', node_cmd], capture_output=True, text=True, check=True)
    out = json.loads(proc.stdout)
    for i, p in enumerate(profiles):
        sc = appmod.calculate_score(p)
        assert out[i]['score'] == sc
        assert [x[0] for x in out[i]['schemes']] == [x[0] for x in appmod.get_schemes(sc, p, 'mr')]
        assert out[i]['snapshot_date'] == sv.RESEARCH_DATE


def test_core_routes_smoke_all_languages(client):
    for url in ['/home', '/eligibility', '/heatmap', '/impact', '/progress',
                '/offices', '/stories', '/track', '/track-outcome', '/chatbot',
                '/voice-assistant', '/corruption', '/privacy', '/admin/login',
                '/scheme/pm_jan_arogya', '/scheme/saubhagya', '/documents/pm_jan_arogya',
                '/apply/pm_jan_arogya', '/apply/pm_jan_arogya/print']:
        for suffix in ('', '?lang=hi', '?lang=mr'):
            r = client.get(url + suffix)
            assert r.status_code == 200, f'{url + suffix} returned {r.status_code}'
