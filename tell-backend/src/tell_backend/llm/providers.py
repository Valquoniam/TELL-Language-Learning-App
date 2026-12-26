"""The AI providers a user can pick in Settings: Claude, OpenAI (or compatible), Ollama, vLLM and the offline demo.

Each one is a function `(prompt, model, json_mode, task, creds) -> raw text` plus a little metadata for the Settings
page. Keys and URLs (`Creds`) come from the user's own, pasted in Settings and stored encrypted (core/crypto.py),
or else from the server's .env (TELL_ANTHROPIC_API_KEY…). Whole keys are never sent back to the browser.

Which provider and model a request uses is decided per request in `client.call_llm`, from the signed-in
user's choice (see `api/deps.bind_ai_choice`), falling back to TELL_LLM_MODE.
"""

import os
import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlparse

import httpx

from ..core.config import settings
from .fake import fake_response


class LLMUnavailableError(RuntimeError):
    """The model could not be reached, refused the request, or isn't configured."""


# The secrets a user can save in Settings, and the server setting each one falls back to.
SECRET_FIELDS: dict[str, str] = {
    "anthropic_key": "anthropic_api_key",
    "openai_key": "openai_api_key",
    "openai_url": "openai_url",
    "ollama_url": "llm_url",
    "ollama_key": "llm_api_key",
    "vllm_url": "vllm_url",
    "vllm_key": "vllm_api_key",
}


@dataclass(frozen=True)
class Creds:
    """Keys and URLs for one request: the user's own where they saved one, else the server's."""

    anthropic_key: str = ""
    openai_key: str = ""
    openai_url: str = ""
    ollama_url: str = ""
    ollama_key: str = ""
    vllm_url: str = ""
    vllm_key: str = ""
    own: frozenset[str] = frozenset()  # which fields are the user's

    @classmethod
    def for_user(cls, saved: dict[str, str] | None = None) -> "Creds":
        saved = {k: v for k, v in (saved or {}).items() if k in SECRET_FIELDS and v}
        values = {k: saved.get(k) or getattr(settings, s) for k, s in SECRET_FIELDS.items()}
        return cls(**values, own=frozenset(saved))


SELF_HOSTED = ("ollama", "vllm")  # servers the user runs themselves, reached by address
_ON_THIS_MACHINE = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}


def on_cloud() -> bool:
    """True when the server runs on Cloud Run (it sets K_SERVICE): then "localhost" is not the user's PC."""
    return bool(os.environ.get("K_SERVICE"))


def reachable_here(url: str) -> bool:
    """Whether this server can use that address: online, one on the user's own PC (localhost) can't be reached."""
    if not url:
        return False
    return not (on_cloud() and (urlparse(url).hostname or "") in _ON_THIS_MACHINE)


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    description: str
    call: Callable[[str, str, bool, str, Creds], str]  # (prompt, model, json_mode, task, creds) -> raw reply
    configured: Callable[[Creds], bool]
    default_model: Callable[[Creds], str]  # with no model chosen (it may depend on the address: Gemini)
    setup_hint: str  # how to set it up when it isn't
    suggested_models: Callable[[Creds], list[str]] = field(default=lambda c: [])
    key_field: str = ""  # the Creds field holding its API key (Settings shows a key input)
    url_field: str = ""  # the Creds field holding its base URL


def _http_error(name: str, e: httpx.HTTPError) -> LLMUnavailableError:
    """A readable message: the provider's own error text when it sent one."""
    if isinstance(e, httpx.HTTPStatusError):
        try:
            body = e.response.json()
            if isinstance(body, list) and body:  # Google's OpenAI-compatible API wraps the error in a list
                body = body[0]
            err = body.get("error", body) if isinstance(body, dict) else body
            msg = err.get("message") if isinstance(err, dict) else str(err)
        except ValueError:
            msg = e.response.text[:200]
        return LLMUnavailableError(f"{name} answered {e.response.status_code}: {msg}")
    if isinstance(e, httpx.TimeoutException):
        return LLMUnavailableError(f"{name} took too long to answer")
    return LLMUnavailableError(f"Couldn’t reach {name}: {e}")


# ---------------------------------------------------------------- Claude (Anthropic Messages API)


def _call_claude(prompt: str, model: str, json_mode: bool, task: str, creds: Creds) -> str:
    try:
        r = httpx.post(
            settings.anthropic_url.rstrip("/") + "/v1/messages",
            headers={
                "x-api-key": creds.anthropic_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": 8000,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=settings.llm_timeout,
        )
        r.raise_for_status()
        blocks = r.json()["content"]
        return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")
    except httpx.HTTPError as e:
        raise _http_error("Claude", e) from e
    except (KeyError, ValueError, TypeError) as e:
        raise LLMUnavailableError(f"Unexpected reply from Claude: {e}") from e


# ---------------------------------------------------------------- OpenAI (Chat Completions, or any compatible server)


def _openai_name(url: str) -> str:
    """Who really answers an OpenAI-compatible address, for error messages ("Gemini answered 402…")."""
    host = httpx.URL(url).host if url else "api.openai.com"
    for part, name in (
        ("googleapis", "Gemini"),
        ("groq", "Groq"),
        ("mistral", "Mistral"),
        ("openrouter", "OpenRouter"),
    ):
        if part in host:
            return name
    return "OpenAI" if host.endswith("openai.com") else host or "OpenAI"


_NOT_CHAT = re.compile(
    r"embed|tts|whisper|dall-e|image|audio|realtime|moderation|transcri|search|aqa|veo|computer", re.IGNORECASE
)
_model_cache: dict[tuple[str, str], tuple[float, list[str]]] = {}


def openai_models(creds: Creds) -> list[str]:
    """The chat models this OpenAI-compatible API offers right now (Gemini, OpenAI, Groq…), so Settings never
    suggests a retired one. Asked at most every 10 minutes; empty when it can't be reached quickly."""
    if not creds.openai_key:
        return []
    url = (creds.openai_url or "https://api.openai.com/v1").rstrip("/")
    key = (url, creds.openai_key)
    if (hit := _model_cache.get(key)) and time.monotonic() - hit[0] < 600:
        return hit[1]
    try:
        r = httpx.get(url + "/models", headers={"Authorization": f"Bearer {creds.openai_key}"}, timeout=4)
        r.raise_for_status()
        ids = {str(m["id"]).removeprefix("models/") for m in r.json().get("data", [])}
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        return []
    models = sorted(
        (i for i in ids if not _NOT_CHAT.search(i)), key=lambda m: ("flash" not in m and "mini" not in m, m)
    )
    _model_cache[key] = (time.monotonic(), models[:40])
    return models[:40]


def is_gemini(url: str) -> bool:
    return "generativelanguage.googleapis.com" in (url or "")


_VERSION = re.compile(r"gemini-(\d+(?:\.\d+)?)-flash-lite")


def cheapest_gemini(models: list[str]) -> str:
    """The cheapest Gemini model among those Google offers: the newest stable Flash-Lite (no preview or experiment),
    else Google's "latest" Flash-Lite alias (settings.gemini_model)."""
    stable = [
        (float(m.group(1)), -len(name), name)
        for name in models
        if (m := _VERSION.match(name)) and not re.search(r"preview|exp|tts|image|live|audio", name)
    ]
    return max(stable)[2] if stable else settings.gemini_model


def _openai_default(c: Creds) -> str:
    """OpenAI's default model, or with a Gemini address the cheapest Gemini model (gpt-… means nothing to Google)."""
    return cheapest_gemini(openai_models(c)) if is_gemini(c.openai_url) else settings.openai_model


def model_slot(provider: str, creds: Creds) -> str:
    """Where a provider's chosen model is remembered: per provider, and per address for one reached by address
    (a model for OpenAI is no use once the same provider points at Gemini)."""
    p = PROVIDERS.get(provider)
    url = getattr(creds, p.url_field, "") if p and p.url_field else ""
    host = urlparse(url).hostname if url else ""
    return f"{provider}@{host}" if host else provider


def _call_openai(prompt: str, model: str, json_mode: bool, task: str, creds: Creds) -> str:
    payload: dict = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if json_mode:
        payload["response_format"] = {"type": "json_object"}  # every TELL prompt asks for JSON, as this mode requires
    try:
        r = httpx.post(
            (creds.openai_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {creds.openai_key}"},
            json=payload,
            timeout=settings.llm_timeout,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"] or ""
    except httpx.HTTPError as e:
        raise _http_error(_openai_name(creds.openai_url), e) from e
    except (KeyError, IndexError, ValueError, TypeError) as e:
        raise LLMUnavailableError(f"Unexpected reply from {_openai_name(creds.openai_url)}: {e}") from e


# ---------------------------------------------------------------- Ollama (your own server)


def _ollama_headers(creds: Creds) -> dict[str, str]:
    return {"Authorization": f"Bearer {creds.ollama_key}"} if creds.ollama_key else {}


def _call_ollama(prompt: str, model: str, json_mode: bool, task: str, creds: Creds) -> str:
    payload: dict = {"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0.7}}
    if json_mode:
        payload["format"] = "json"
    try:
        r = httpx.post(
            creds.ollama_url.rstrip("/") + "/api/generate",
            json=payload,
            headers=_ollama_headers(creds),
            timeout=settings.llm_timeout,
        )
        r.raise_for_status()
        return r.json()["response"]
    except httpx.HTTPError as e:
        raise _http_error("Ollama", e) from e
    except (KeyError, ValueError, TypeError) as e:
        raise LLMUnavailableError(f"Unexpected reply from Ollama: {e}") from e


def ollama_models(creds: Creds) -> list[str]:
    """Models installed on the Ollama server (empty when it can't be reached quickly)."""
    try:
        r = httpx.get(creds.ollama_url.rstrip("/") + "/api/tags", headers=_ollama_headers(creds), timeout=3)
        r.raise_for_status()
        return sorted(m["name"] for m in r.json().get("models", []))
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        return []


# ---------------------------------------------------------------- vLLM (your own GPU, OpenAI-compatible server)

_THINK = re.compile(r"<think>.*?</think>\s*", re.DOTALL)


def _vllm_headers(creds: Creds) -> dict[str, str]:
    return {"Authorization": f"Bearer {creds.vllm_key}"} if creds.vllm_key else {}


def vllm_models(creds: Creds, timeout: float = 3) -> list[str]:
    """The models the vLLM server is serving (usually one); empty when it can't be reached quickly."""
    try:
        r = httpx.get(creds.vllm_url.rstrip("/") + "/models", headers=_vllm_headers(creds), timeout=timeout)
        r.raise_for_status()
        return [m["id"] for m in r.json().get("data", [])]
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        return []


def _call_vllm(prompt: str, model: str, json_mode: bool, task: str, creds: Creds) -> str:
    model = model or next(iter(vllm_models(creds, timeout=10)), "")
    if not model:
        raise LLMUnavailableError(f"vLLM isn’t running at {creds.vllm_url} (start it with: make vllm)")
    payload: dict = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        # Qwen3 and other "thinking" models: answer straight away (the template ignores it for other models)
        "chat_template_kwargs": {"enable_thinking": False},
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}  # vLLM's guided decoding: the reply is valid JSON
    try:
        r = httpx.post(
            creds.vllm_url.rstrip("/") + "/chat/completions",
            json=payload,
            headers=_vllm_headers(creds),
            timeout=settings.llm_timeout,
        )
        r.raise_for_status()
        return _THINK.sub("", r.json()["choices"][0]["message"]["content"] or "")
    except httpx.HTTPError as e:
        raise _http_error("vLLM", e) from e
    except (KeyError, IndexError, ValueError, TypeError) as e:
        raise LLMUnavailableError(f"Unexpected reply from vLLM: {e}") from e


# ---------------------------------------------------------------- registry


def _fake(prompt: str, model: str, json_mode: bool, task: str, creds: Creds) -> str:
    return fake_response(task, prompt)


PROVIDERS: dict[str, Provider] = {
    p.id: p
    for p in (
        Provider(
            id="claude",
            label="Claude",
            description="Anthropic’s models, through the Anthropic API.",
            call=_call_claude,
            configured=lambda c: bool(c.anthropic_key),
            default_model=lambda c: settings.claude_model,
            setup_hint="Paste an API key from console.anthropic.com",
            key_field="anthropic_key",
            suggested_models=lambda c: list(
                dict.fromkeys([settings.claude_model, "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"])
            ),
        ),
        Provider(
            id="openai",
            label="OpenAI",
            description="OpenAI, or any OpenAI-compatible API such as Google Gemini (TELL_OPENAI_URL).",
            call=_call_openai,
            configured=lambda c: bool(c.openai_key),
            default_model=_openai_default,
            setup_hint="Paste an API key from platform.openai.com, or a free Gemini key (see the Gemini guide above)",
            key_field="openai_key",
            url_field="openai_url",
            # The default first (OpenAI's, or the cheapest Gemini), then what the API offers
            suggested_models=lambda c: list(
                dict.fromkeys(
                    [
                        *(
                            [_openai_default(c)]
                            if is_gemini(c.openai_url) or "openai.com" in (c.openai_url or "openai.com")
                            else []
                        ),
                        *openai_models(c),
                    ]
                )
            ),
        ),
        Provider(
            id="ollama",
            label="Ollama",
            description="Your own server running open models.",
            call=_call_ollama,
            configured=lambda c: reachable_here(c.ollama_url),
            default_model=lambda c: settings.llm_model,
            setup_hint="Enter your server’s address, e.g. http://my-server:11434 (online, not one on your own PC)",
            key_field="ollama_key",
            url_field="ollama_url",
            suggested_models=lambda c: list(dict.fromkeys([settings.llm_model, *ollama_models(c)])),
        ),
        Provider(
            id="vllm",
            label="vLLM",
            description="An open model (Qwen, Gemma, Llama…) running on your own GPU with vLLM. Free and private.",
            call=_call_vllm,
            configured=lambda c: reachable_here(c.vllm_url),
            default_model=lambda c: settings.vllm_model,
            setup_hint=(
                "Start it with `make vllm`, or enter your vLLM server’s address, e.g. http://localhost:8001/v1 "
                "(online, it must be reachable from the internet, e.g. through a tunnel)"
            ),
            key_field="vllm_key",
            url_field="vllm_url",
            suggested_models=lambda c: list(dict.fromkeys(m for m in [settings.vllm_model, *vllm_models(c)] if m)),
        ),
        Provider(
            id="fake",
            label="Demo",
            description="Canned answers, no model needed. Handy to try the app or work offline.",
            call=_fake,
            configured=lambda c: True,
            default_model=lambda c: "canned",
            setup_hint="",
        ),
    )
}
