"""Settings page and the per-user AI choice."""

import httpx
import pytest
from sqlmodel import Session

from tell_backend.core.config import settings
from tell_backend.db import engine
from tell_backend.models import User


@pytest.fixture
def reset_choice(client):
    yield
    client.put("/api/settings/ai", json={"provider": "", "model": ""})
    for p in ("claude", "openai", "ollama", "vllm"):
        client.put("/api/settings/ai/keys", json={"provider": p, "apiKey": "", "url": ""})
    with Session(engine) as s:  # forget the models remembered per provider
        user = s.get(User, "local")
        if user:
            user.ai_models = ""
            s.add(user)
            s.commit()


def test_read_settings(client):
    s = client.get("/api/settings").json()
    assert s["profile"]["id"] == "local" and s["profile"]["signInEnabled"] is False
    assert set(s["stats"]) == {"words", "known", "byLang", "songs"}
    providers = {p["id"]: p for p in s["ai"]["providers"]}
    assert list(providers) == ["claude", "openai", "ollama", "vllm", "fake"]
    assert providers["fake"]["available"] and not providers["claude"]["available"]
    assert "console.anthropic.com" in providers["claude"]["setupHint"]
    assert providers["claude"]["hasKeyField"] and providers["ollama"]["hasUrlField"]
    assert providers["claude"]["key"] is None
    assert s["ai"]["provider"] == "" and s["ai"]["activeProvider"] == "fake"


def test_choice_is_saved_and_validated(client, reset_choice):
    assert client.put("/api/settings/ai", json={"provider": "gemini"}).status_code == 422
    ai = client.put("/api/settings/ai", json={"provider": "claude", "model": " claude-haiku-5-5 "}).json()
    assert (ai["provider"], ai["model"], ai["activeModel"]) == ("claude", "claude-haiku-5-5", "claude-haiku-5-5")
    assert client.get("/api/settings").json()["ai"]["provider"] == "claude"


def test_unconfigured_choice_says_what_to_set(client, reset_choice):
    client.put("/api/settings/ai", json={"provider": "claude"})
    r = client.post("/api/ai/autofill", json={"text": "chien", "lang": "de"})
    assert r.status_code == 503
    assert "Claude isn’t set up" in r.json()["detail"]


def test_requests_use_the_users_provider_and_model(client, reset_choice, monkeypatch):
    """The saved choice reaches call_llm inside a real request (sync route, worker thread)."""
    sent: dict = {}

    def fake_post(url, *, headers, json, timeout):
        sent.update(url=url, headers=headers, body=json)
        reply = '{"type":"word","art":"der","word":"Hund","plural":"Hunde","en":"dog","fr":"chien","lvl":"A1"}'
        return httpx.Response(
            200, json={"content": [{"type": "text", "text": reply}]}, request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(settings, "anthropic_api_key", "sk-test")
    monkeypatch.setattr(httpx, "post", fake_post)
    client.put("/api/settings/ai", json={"provider": "claude", "model": "claude-haiku-5-5"})
    r = client.post("/api/ai/autofill", json={"text": "chien", "lang": "de"})
    assert r.status_code == 200, r.text
    assert r.json()["word"] == "Hund"
    assert sent["url"] == "https://api.anthropic.com/v1/messages"
    assert sent["headers"]["x-api-key"] == "sk-test"
    assert sent["body"]["model"] == "claude-haiku-5-5"
    assert "chien" in sent["body"]["messages"][0]["content"]


def test_provider_errors_are_readable(client, reset_choice, monkeypatch):
    def denied(url, **kw):
        req = httpx.Request("POST", url)
        resp = httpx.Response(401, json={"error": {"message": "invalid x-api-key"}}, request=req)
        raise httpx.HTTPStatusError("401", request=req, response=resp)

    monkeypatch.setattr(settings, "anthropic_api_key", "sk-wrong")
    monkeypatch.setattr(httpx, "post", denied)
    t = client.post("/api/settings/ai/test", json={"provider": "claude"}).json()
    assert not t["ok"] and t["error"] == "Claude answered 401: invalid x-api-key"


def test_connection_test(client):
    t = client.post("/api/settings/ai/test", json={}).json()
    assert t["ok"] and t["provider"] == "fake" and t["reply"].startswith("[demo]")
    assert client.post("/api/settings/ai/test", json={"provider": "nope"}).status_code == 422


def test_own_api_key_is_encrypted_masked_and_used(client, reset_choice, monkeypatch):
    key = "sk-ant-api03-my-very-secret-key-a1b2"
    ai = client.put("/api/settings/ai/keys", json={"provider": "claude", "apiKey": f"  {key} "}).json()
    claude = next(p for p in ai["providers"] if p["id"] == "claude")
    assert claude["available"] and claude["key"] == {"masked": "sk-ant…a1b2", "own": True}
    assert key not in client.get("/api/settings").text  # never sent back whole

    with Session(engine) as s:
        stored = s.get(User, "local").ai_secrets
    assert stored and key not in stored  # encrypted at rest

    sent: dict = {}

    def fake_post(url, *, headers, json, timeout):
        sent["key"] = headers["x-api-key"]
        text = '{"ok": true, "reply": "Hallo!"}'
        return httpx.Response(
            200, json={"content": [{"type": "text", "text": text}]}, request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(httpx, "post", fake_post)
    t = client.post("/api/settings/ai/test", json={"provider": "claude"}).json()
    assert t["ok"] and t["reply"] == "Hallo!" and sent["key"] == key

    ai = client.put("/api/settings/ai/keys", json={"provider": "claude", "apiKey": ""}).json()
    assert not next(p for p in ai["providers"] if p["id"] == "claude")["available"]


def test_own_key_wins_over_the_servers(client, reset_choice, monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "sk-server-key-0000")
    oa = lambda ai: next(p for p in ai["providers"] if p["id"] == "openai")
    assert oa(client.get("/api/settings").json()["ai"])["key"] == {"masked": "sk-ser…0000", "own": False}
    ai = client.put("/api/settings/ai/keys", json={"provider": "openai", "apiKey": "sk-mine-1234567890"}).json()
    assert oa(ai)["key"]["own"] is True


def test_key_input_is_checked(client, reset_choice, monkeypatch):
    assert client.put("/api/settings/ai/keys", json={"provider": "fake", "apiKey": "x"}).status_code == 422
    r = client.put("/api/settings/ai/keys", json={"provider": "ollama", "url": "my-server:11434"})
    assert r.status_code == 422
    ai = client.put("/api/settings/ai/keys", json={"provider": "ollama", "url": "http://my-server:11434/"}).json()
    ollama = next(p for p in ai["providers"] if p["id"] == "ollama")
    assert ollama["url"] == "http://my-server:11434/" and ollama["urlIsOwn"]
    monkeypatch.setattr(settings, "secret_key", "")
    r = client.put("/api/settings/ai/keys", json={"provider": "claude", "apiKey": "sk-x"})
    assert r.status_code == 503 and "TELL_SECRET_KEY" in r.json()["detail"]


def test_vllm_provider_uses_the_served_model(monkeypatch):
    """vLLM speaks the OpenAI API: the model it serves is found by itself, and Qwen3's thinking is switched off."""
    import httpx

    from tell_backend.llm import providers as P

    sent: dict = {}

    def get(url, headers=None, timeout=None):
        assert url == "http://gpu:8001/v1/models"
        return httpx.Response(200, json={"data": [{"id": "Qwen/Qwen3-4B-AWQ"}]}, request=httpx.Request("GET", url))

    def post(url, json=None, headers=None, timeout=None):
        sent.update(url=url, body=json, headers=headers)
        reply = '<think>\n</think>\n{"reply": "Hallo!"}'
        return httpx.Response(
            200, json={"choices": [{"message": {"content": reply}}]}, request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(P.httpx, "get", get)
    monkeypatch.setattr(P.httpx, "post", post)
    creds = P.Creds(vllm_url="http://gpu:8001/v1/")
    vllm = P.PROVIDERS["vllm"]
    assert vllm.configured(creds) and vllm.suggested_models(creds) == ["Qwen/Qwen3-4B-AWQ"]
    assert vllm.call("prompt", "", True, "ping", creds) == '{"reply": "Hallo!"}'
    assert sent["url"] == "http://gpu:8001/v1/chat/completions" and sent["headers"] == {}
    body = sent["body"]
    assert body["model"] == "Qwen/Qwen3-4B-AWQ" and body["response_format"] == {"type": "json_object"}
    assert body["chat_template_kwargs"] == {"enable_thinking": False}


def test_vllm_not_running_says_how_to_start_it(monkeypatch):
    import httpx

    from tell_backend.llm import providers as P

    def down(url, **kw):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(P.httpx, "get", down)
    with pytest.raises(P.LLMUnavailableError, match="make vllm"):
        P.PROVIDERS["vllm"].call("prompt", "", True, "ping", P.Creds(vllm_url="http://localhost:8001/v1"))


def test_choose_vllm_with_my_own_address(client, reset_choice):
    ai = client.put("/api/settings/ai/keys", json={"provider": "vllm", "url": "http://localhost:9000/v1"}).json()
    vllm = next(p for p in ai["providers"] if p["id"] == "vllm")
    assert vllm["available"] and vllm["urlIsOwn"] and vllm["hasKeyField"]
    ai = client.put("/api/settings/ai", json={"provider": "vllm", "model": ""}).json()
    assert ai["activeProvider"] == "vllm" and ai["activeModel"] == "not running"  # nothing on port 9000
    client.put("/api/settings/ai/keys", json={"provider": "vllm", "url": ""})


def test_openai_compatible_errors_name_the_real_service():
    from tell_backend.llm.providers import _openai_name

    assert _openai_name("https://generativelanguage.googleapis.com/v1beta/openai/") == "Gemini"
    assert _openai_name("") == "OpenAI"
    assert _openai_name("https://api.openai.com/v1") == "OpenAI"
    assert _openai_name("http://my-box:9000/v1") == "my-box"


def test_online_a_local_ai_is_not_ready_and_the_server_default_answers(client, monkeypatch):
    """On Cloud Run, vLLM/Ollama at localhost (the user's PC, chosen while working locally) can't answer."""
    from tell_backend.llm.client import AIChoice, resolve
    from tell_backend.llm.providers import PROVIDERS, Creds

    local = Creds(vllm_url="http://localhost:8001/v1", ollama_url="http://127.0.0.1:11434")
    assert PROVIDERS["vllm"].configured(local) and resolve(AIChoice("vllm", "qwen", local))[0] == "vllm"

    monkeypatch.setenv("K_SERVICE", "tell")
    assert not PROVIDERS["vllm"].configured(local) and not PROVIDERS["ollama"].configured(local)
    assert resolve(AIChoice("vllm", "qwen", local)) == ("fake", "canned")  # the server default instead
    tunnel = Creds(vllm_url="https://my-gpu.trycloudflare.com/v1")
    assert PROVIDERS["vllm"].configured(tunnel) and resolve(AIChoice("vllm", "qwen", tunnel))[0] == "vllm"

    ai = client.get("/api/settings").json()["ai"]
    ready = {p["id"]: p["available"] for p in ai["providers"]}
    assert ready["vllm"] is False and ready["ollama"] is False and ready["fake"] is True


def test_settings_suggest_the_models_the_api_really_offers(monkeypatch):
    """No retired model name: an OpenAI-compatible API (here Gemini) is asked for its list."""
    import httpx

    from tell_backend.llm import providers as pv

    def fake_get(url, headers=None, timeout=None):
        assert url == "https://generativelanguage.googleapis.com/v1beta/openai/models"
        data = [{"id": f"models/{m}"} for m in ("gemini-3.5-flash-lite", "gemini-3.5-pro", "text-embedding-005")]
        return httpx.Response(200, json={"data": data}, request=httpx.Request("GET", url))

    monkeypatch.setattr(pv.httpx, "get", fake_get)
    pv._model_cache.clear()
    gemini = pv.Creds(openai_key="k", openai_url="https://generativelanguage.googleapis.com/v1beta/openai/")
    assert pv.PROVIDERS["openai"].suggested_models(gemini) == ["gemini-3.5-flash-lite", "gemini-3.5-pro"]
    assert pv.openai_models(pv.Creds()) == []  # no key: nothing asked


GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai/"


def _no_model_list(monkeypatch):
    from tell_backend.llm import providers as pv

    pv._model_cache.clear()
    monkeypatch.setattr(httpx, "get", lambda *a, **k: (_ for _ in ()).throw(httpx.ConnectError("offline")))


def test_each_provider_keeps_its_own_model(client, reset_choice, monkeypatch):
    """A model typed for OpenAI comes back after trying another provider, and saving a choice keeps it."""
    _no_model_list(monkeypatch)
    oa = lambda ai: next(p for p in ai["providers"] if p["id"] == "openai")
    client.put("/api/settings/ai/keys", json={"provider": "openai", "apiKey": "sk-mine-1234567890"})
    client.put("/api/settings/ai", json={"provider": "openai", "model": "gpt-5-nano"})
    ai = client.put("/api/settings/ai", json={"provider": "claude", "model": "claude-haiku-5-5"}).json()
    assert oa(ai)["savedModel"] == "gpt-5-nano"  # still remembered for OpenAI
    claude = next(p for p in ai["providers"] if p["id"] == "claude")
    assert claude["savedModel"] == "claude-haiku-5-5"


def test_a_model_that_answers_a_test_is_remembered(client, reset_choice, monkeypatch):
    _no_model_list(monkeypatch)
    client.put("/api/settings/ai/keys", json={"provider": "openai", "apiKey": "sk-mine-1234567890"})

    def fake_post(url, *, headers, json, timeout):
        reply = {"choices": [{"message": {"content": '{"ok": true, "reply": "Hi"}'}}]}
        return httpx.Response(200, json=reply, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", fake_post)
    assert client.post("/api/settings/ai/test", json={"provider": "openai", "model": "gpt-5-nano"}).json()["ok"]
    ai = client.get("/api/settings").json()["ai"]
    assert next(p for p in ai["providers"] if p["id"] == "openai")["savedModel"] == "gpt-5-nano"


def test_moving_openai_to_gemini_brings_the_model_used_there(client, reset_choice, monkeypatch):
    """A gpt-… model means nothing to Google: each address keeps its own model, and Gemini's default is cheap."""
    _no_model_list(monkeypatch)
    client.put("/api/settings/ai/keys", json={"provider": "openai", "apiKey": "sk-mine-1234567890"})
    client.put("/api/settings/ai", json={"provider": "openai", "model": "gpt-5-nano"})
    ai = client.put("/api/settings/ai/keys", json={"provider": "openai", "url": GEMINI}).json()
    assert ai["model"] == "" and ai["activeModel"] == settings.gemini_model  # not gpt-5-nano, not gpt-5-mini
    client.put("/api/settings/ai", json={"provider": "openai", "model": "gemini-3.5-flash"})
    ai = client.put("/api/settings/ai/keys", json={"provider": "openai", "url": ""}).json()
    assert ai["model"] == "gpt-5-nano"  # back on OpenAI, its model is back
    ai = client.put("/api/settings/ai/keys", json={"provider": "openai", "url": GEMINI}).json()
    assert ai["model"] == "gemini-3.5-flash"


def test_the_cheapest_gemini_is_the_newest_stable_flash_lite():
    from tell_backend.llm.providers import cheapest_gemini

    offered = ["gemini-3.5-pro", "gemini-3.5-flash", "gemini-3.0-flash-lite", "gemini-3.5-flash-lite"]
    offered += ["gemini-4.0-flash-lite-preview-09", "gemini-3.5-flash-lite-001", "gemini-flash-lite-latest"]
    assert cheapest_gemini(offered) == "gemini-3.5-flash-lite"
    assert cheapest_gemini(["gemini-3.5-pro"]) == settings.gemini_model  # Google's alias when none is listed


def test_gemini_settings_suggest_the_cheapest_first(monkeypatch):
    from tell_backend.llm import providers as pv

    def fake_get(url, headers=None, timeout=None):
        data = [{"id": f"models/{m}"} for m in ("gemini-3.5-pro", "gemini-3.5-flash", "gemini-3.5-flash-lite")]
        return httpx.Response(200, json={"data": data}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", fake_get)
    pv._model_cache.clear()
    gemini = pv.Creds(openai_key="k", openai_url=GEMINI)
    assert pv.PROVIDERS["openai"].default_model(gemini) == "gemini-3.5-flash-lite"
    assert pv.PROVIDERS["openai"].suggested_models(gemini)[0] == "gemini-3.5-flash-lite"
