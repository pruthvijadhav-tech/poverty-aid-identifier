# -*- coding: utf-8 -*-
"""
Regression tests for Gemini API resilience, bounded retries, quota protection,
model fallback, short-circuiting, and key-leak prevention.
"""
import json
import os
import sys
import types
from unittest.mock import patch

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


class _FakeError(RuntimeError):
    def __init__(self, msg, code=None):
        super().__init__(msg)
        self.code = code


class _FakeResp:
    def __init__(self, text):
        self.text = text


def _get_csrf(client, path='/chatbot'):
    client.get(path)
    with client.session_transaction() as sess:
        return sess.get('csrf_token', '')


@pytest.fixture()
def client():
    appmod.app.config['TESTING'] = True
    appmod.app.config['CSRF_ENABLED'] = True
    with appmod.app.test_client() as c:
        yield c


def test_default_model_is_flash_lite():
    assert appmod.GEMINI_MODEL == 'gemini-3.5-flash-lite'
    candidates = appmod._get_gemini_candidate_models()
    assert candidates[0] == 'gemini-3.5-flash-lite'
    assert len(candidates) <= 2


def test_startup_diagnostic_does_not_leak_key_prefix():
    with open(os.path.join(ROOT, 'app.py'), 'r', encoding='utf-8') as f:
        src = f.read()
    assert '_gemini_key_check[:' not in src
    assert 'starts with' not in src.split('def _is_quota_gemini_error')[0]


def test_retry_exponential_backoff_succeeds_on_transient_503():
    calls = []
    sleeps = []

    def fn(model):
        calls.append(model)
        if len(calls) < 3:
            raise _FakeError('503 UNAVAILABLE: high demand', code=503)
        return 'ok'

    result = appmod._call_gemini_with_retry(
        fn, label='TEST', max_retries=2, base_delay=1.0, sleep_fn=sleeps.append
    )
    assert result == 'ok'
    assert calls == [appmod.GEMINI_MODEL] * 3
    assert sleeps == [1.0, 2.0]


def test_fallback_model_tried_once_after_primary_503_exhausted(monkeypatch):
    monkeypatch.setattr(appmod, 'GEMINI_MODEL', 'gemini-3.5-flash-lite')
    monkeypatch.setattr(appmod, 'GEMINI_FALLBACK_MODELS', ['gemini-3.5-flash', 'gemini-3.6-flash'])

    calls = []
    sleeps = []

    def fn(model):
        calls.append(model)
        if model == 'gemini-3.5-flash-lite':
            raise _FakeError('503 UNAVAILABLE', code=503)
        return 'fallback-ok'

    result = appmod._call_gemini_with_retry(
        fn, label='TEST', max_retries=2, base_delay=0.5, sleep_fn=sleeps.append
    )
    assert result == 'fallback-ok'
    assert calls == ['gemini-3.5-flash-lite'] * 3 + ['gemini-3.5-flash']
    assert 'gemini-3.6-flash' not in calls
    assert sleeps == [0.5, 1.0]


def test_429_quota_error_does_not_retry_or_use_fallback(monkeypatch):
    monkeypatch.setattr(appmod, 'GEMINI_MODEL', 'gemini-3.5-flash-lite')
    monkeypatch.setattr(appmod, 'GEMINI_FALLBACK_MODELS', ['gemini-3.5-flash'])

    calls = []
    sleeps = []

    def fn(model):
        calls.append(model)
        raise _FakeError('429 RESOURCE_EXHAUSTED: quota exceeded', code=429)

    with pytest.raises(appmod._GeminiUnavailableError) as exc_info:
        appmod._call_gemini_with_retry(
            fn, label='TEST', max_retries=2, base_delay=1.0, sleep_fn=sleeps.append
        )
    assert exc_info.value.is_quota is True
    assert calls == ['gemini-3.5-flash-lite']
    assert sleeps == []


def test_non_transient_400_error_does_not_retry():
    calls = []
    sleeps = []

    def fn(model):
        calls.append(model)
        raise _FakeError('400 INVALID_ARGUMENT', code=400)

    with pytest.raises(_FakeError):
        appmod._call_gemini_with_retry(
            fn, label='TEST', max_retries=2, base_delay=1.0, sleep_fn=sleeps.append
        )
    assert calls == [appmod.GEMINI_MODEL]
    assert sleeps == []


def test_extract_case_intake_parses_fenced_json():
    payload = {
        'is_case_intake': True,
        'extracted': {'age_years': 62, 'gender': 'female', 'widow': 'yes', 'income': 4000},
        'reply': None,
    }
    fake_client = types.SimpleNamespace(
        models=types.SimpleNamespace(
            generate_content=lambda model, contents: _FakeResp(f'```json\n{json.dumps(payload)}\n```')
        )
    )
    out = appmod.extract_case_intake(fake_client, 'I am a 62 year old widow earning 4000', 'en')
    assert out == payload


def test_extract_case_intake_returns_transient_sentinel_on_503(monkeypatch):
    monkeypatch.setattr(appmod.time, 'sleep', lambda _: None)

    def _boom(model, contents):
        raise _FakeError('503 UNAVAILABLE', code=503)

    fake_client = types.SimpleNamespace(models=types.SimpleNamespace(generate_content=_boom))
    out = appmod.extract_case_intake(fake_client, 'hello', 'en')
    assert out == {'_transient_error': True, '_is_quota': False}


def test_chatbot_short_circuits_after_intake_503(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test-dummy-key-not-real')
    monkeypatch.setattr(appmod.time, 'sleep', lambda _: None)
    monkeypatch.setattr(appmod, 'GEMINI_FALLBACK_MODELS', ['gemini-3.5-flash'])

    chat_called = {'count': 0}

    class _FakeModels:
        def generate_content(self, model, contents):
            raise _FakeError('503 UNAVAILABLE: overloaded', code=503)

    class _FakeChats:
        def create(self, **kwargs):
            chat_called['count'] += 1
            raise AssertionError('chat.create must NOT be called after intake 503')

    fake_client = types.SimpleNamespace(models=_FakeModels(), chats=_FakeChats())
    with patch.object(appmod, '_make_gemini_client', return_value=fake_client):
        resp = client.post(
            '/chatbot',
            json={'message': 'What is Ayushman Bharat?', 'lang': 'en'},
        )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data and data.get('reply')
    assert chat_called['count'] == 0
    assert 'ayushman' in data['reply'].lower() or 'pm-jay' in data['reply'].lower() or '5 lakh' in data['reply'].lower()


def test_chatbot_falls_back_on_chat_send_503(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test-dummy-key-not-real')
    monkeypatch.setattr(appmod.time, 'sleep', lambda _: None)
    monkeypatch.setattr(appmod, 'GEMINI_FALLBACK_MODELS', ['gemini-3.5-flash'])

    with client.session_transaction() as sess:
        sess['profile'] = {
            'name': 'Test Citizen',
            'score': 100,
            'priority': 'MODERATE',
            'schemes': [{'key': 'pm_jan_arogya', 'name': 'PM Jan Arogya Yojana', 'amount': '₹5 lakh/year'}],
        }

    class _FakeChat:
        def send_message(self, message):
            raise _FakeError('503 UNAVAILABLE: overloaded', code=503)

    class _FakeChats:
        def create(self, **kwargs):
            return _FakeChat()

    fake_client = types.SimpleNamespace(models=types.SimpleNamespace(), chats=_FakeChats())
    with patch.object(appmod, '_make_gemini_client', return_value=fake_client):
        resp = client.post(
            '/chatbot',
            json={'message': 'How is the need score calculated?', 'lang': 'en'},
        )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data and data.get('reply')
    assert '225' in data['reply']


def test_chatbot_short_circuits_on_outcome_503(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test-dummy-key-not-real')
    monkeypatch.setattr(appmod.time, 'sleep', lambda _: None)
    monkeypatch.setattr(appmod, 'GEMINI_FALLBACK_MODELS', ['gemini-3.5-flash'])

    with client.session_transaction() as sess:
        sess['profile'] = {
            'name': 'Test Citizen',
            'application_id': 'APP-2026-9999',
            'score': 100,
            'priority': 'MODERATE',
            'schemes': [{'key': 'widow_pension', 'name': 'Widow Pension', 'amount': '₹300/month'}],
        }

    chat_called = {'count': 0}

    class _FakeModels:
        def generate_content(self, model, contents):
            raise _FakeError('503 UNAVAILABLE', code=503)

    class _FakeChats:
        def create(self, **kwargs):
            chat_called['count'] += 1
            raise AssertionError('chat.create must NOT be called after outcome 503')

    fake_client = types.SimpleNamespace(models=_FakeModels(), chats=_FakeChats())
    with patch.object(appmod, '_make_gemini_client', return_value=fake_client):
        resp = client.post(
            '/chatbot',
            json={'message': 'My widow pension application was approved', 'lang': 'en'},
        )
    assert resp.status_code == 200
    assert resp.get_json().get('reply')
    assert chat_called['count'] == 0


def test_sms_webhook_handles_intake_503_gracefully(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test-dummy-key-not-real')
    monkeypatch.setattr(appmod.time, 'sleep', lambda _: None)

    class _FakeModels:
        def generate_content(self, model, contents):
            raise _FakeError('503 UNAVAILABLE', code=503)

    fake_client = types.SimpleNamespace(models=_FakeModels())
    with patch.object(appmod, '_make_gemini_client', return_value=fake_client):
        resp = client.post(
            '/sms-webhook',
            data={'From': '+910000000000', 'Body': '62 year old widow earning 4000'},
        )
    assert resp.status_code == 200
    body = resp.get_data(as_text=True).lower()
    assert 'temporarily busy' in body


def test_chatbot_case_intake_uses_deterministic_scoring(client, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test-dummy-key-not-real')
    payload = {
        'is_case_intake': True,
        'extracted': {
            'name': None,
            'age_years': 62,
            'gender': 'female',
            'widow': 'yes',
            'income': 4000,
            'family_size': 3,
            'housing': 'kutcha',
            'electricity': 'yes',
            'ration': 'yes',
            'medical': 'none',
            'accident': 'no',
            'earning_member_died': 'no',
            'address': 'Hinganghat, Maharashtra',
        },
        'reply': None,
    }

    class _FakeModels:
        def generate_content(self, model, contents):
            assert model == appmod.GEMINI_MODEL
            return _FakeResp(json.dumps(payload))

    class _FakeChats:
        def create(self, **kwargs):
            raise AssertionError('chat.create should not be called for direct case intake')

    fake_client = types.SimpleNamespace(models=_FakeModels(), chats=_FakeChats())
    with patch.object(appmod, '_make_gemini_client', return_value=fake_client):
        resp = client.post(
            '/chatbot',
            json={'message': 'I am a 62 year old widow from Hinganghat Maharashtra earning 4000 per month', 'lang': 'en'},
        )
    assert resp.status_code == 200
    reply = resp.get_json().get('reply', '')
    assert 'widow pension' in reply.lower()
    assert 'ladki bahin' in reply.lower()
    assert 'APP-' in reply
    assert '10-parameter breakdown' in reply
    with client.session_transaction() as sess:
        profile = sess.get('profile')
        assert profile is not None
        assert 0 < profile['score'] <= 225
        assert len(profile['schemes']) >= 3
