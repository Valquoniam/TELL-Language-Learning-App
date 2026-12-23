"""Settings: the user's profile and stats, and which AI answers for them (Claude, OpenAI, Ollama or the demo).

Keys and URLs: each user can paste their own (stored encrypted, see core/crypto.py; only a masked form is ever sent
back), otherwise the server's from .env are used.
"""

import time

from fastapi import APIRouter, HTTPException
from sqlalchemy import func
from sqlmodel import select

from ... import crud
from ...core.config import settings
from ...core.crypto import SecretKeyMissingError, decrypt_json, encrypt_json, mask
from ...core.security import auth_enabled
from ...llm.client import AIChoice, call_llm, resolve
from ...llm.pipeline import parse_json
from ...llm.providers import PROVIDERS, SELF_HOSTED, Creds, LLMUnavailableError, model_slot
from ...models import Song, User, Word
from ...schemas.settings import (
    AIChoiceIn,
    AIKeysIn,
    AISettings,
    AITestOut,
    Profile,
    ProviderOut,
    SecretInfo,
    SettingsOut,
    Stats,
)
from ..deps import CurrentUser, SessionDep, user_ai_choice

router = APIRouter(prefix="/settings", tags=["settings"])

PING = (
    "This is a connection test. Reply with ONLY this JSON, nothing else: "
    '{"ok": true, "reply": "<one short friendly sentence in German>"}'
)


def _secret(creds: Creds, fieldname: str) -> SecretInfo | None:
    value = getattr(creds, fieldname, "") if fieldname else ""
    return SecretInfo(masked=mask(value), own=fieldname in creds.own) if value else None


def _ai(user: User) -> AISettings:
    choice = user_ai_choice(user)
    provider, model = resolve(choice)
    creds = choice.creds
    saved = crud.user.remembered_models(user)
    out = []
    for p in PROVIDERS.values():
        # Asking a self-hosted server for its models takes a request: only for the one in use.
        models = p.suggested_models(creds) if p.id not in SELF_HOSTED or provider == p.id else []
        default = p.default_model(creds) or next(iter(models), "")  # vLLM: the model it is serving
        out.append(
            ProviderOut(
                id=p.id,
                label=p.label,
                description=p.description,
                available=p.configured(creds),
                setupHint=p.setup_hint,
                defaultModel=default,
                savedModel=saved.get(model_slot(p.id, creds), ""),
                models=models or [m for m in [default] if m],
                hasKeyField=bool(p.key_field),
                hasUrlField=bool(p.url_field),
                key=_secret(creds, p.key_field),
                url=getattr(creds, p.url_field) if p.url_field else "",
                urlIsOwn=p.url_field in creds.own,
            )
        )
    active = next(x for x in out if x.id == provider) if provider in PROVIDERS else None
    return AISettings(
        provider=user.ai_provider,
        model=user.ai_model,
        activeProvider=provider,
        activeModel=model or (active.defaultModel if active else "") or "not running",
        serverDefault=settings.llm_mode,
        providers=out,
    )


@router.get("", response_model=SettingsOut)
def read_settings(user: CurrentUser, session: SessionDep):
    # Counted in the database: no need to download every entry for three numbers
    by_lang = dict(
        session.exec(select(Word.lang, func.count()).where(Word.user_id == user.id).group_by(Word.lang)).all()
    )
    known = session.exec(select(func.count()).select_from(Word).where(Word.user_id == user.id, Word.box >= 4)).one()
    songs = session.exec(select(func.count()).select_from(Song).where(Song.user_id == user.id)).one()
    return SettingsOut(
        profile=Profile(
            id=user.id,
            email=user.email,
            name=user.name,
            picture=user.picture,
            createdAt=user.created_at,
            signInEnabled=auth_enabled(),
        ),
        stats=Stats(
            words=sum(by_lang.values()),
            known=known,
            byLang=by_lang,
            songs=songs,
        ),
        ai=_ai(user),
    )


@router.put("/ai", response_model=AISettings)
def choose_ai(data: AIChoiceIn, user: CurrentUser, session: SessionDep):
    if data.provider and data.provider not in PROVIDERS:
        raise HTTPException(422, f"Unknown AI provider {data.provider!r}")
    slot = model_slot(data.provider, user_ai_choice(user).creds) if data.provider else ""
    user = crud.user.set_ai_choice(session, user, data.provider, data.model.strip(), slot)
    return _ai(user)


@router.put("/ai/keys", response_model=AISettings)
def save_ai_keys(data: AIKeysIn, user: CurrentUser, session: SessionDep):
    """Save or remove the user's own API key / URL for one provider. Returns the settings, keys masked."""
    p = PROVIDERS.get(data.provider)
    if p is None or not (p.key_field or p.url_field):
        raise HTTPException(422, f"{data.provider!r} has no key or URL to set")
    saved = decrypt_json(user.ai_secrets)
    for fieldname, value in ((p.key_field, data.apiKey), (p.url_field, data.url)):
        if not fieldname or value is None:
            continue
        value = value.strip()
        if fieldname.endswith("_url") and value and not value.startswith(("http://", "https://")):
            raise HTTPException(422, "The address must start with http:// or https://")
        if value:
            saved[fieldname] = value
        else:
            saved.pop(fieldname, None)
    try:
        user = crud.user.set_ai_secrets(session, user, encrypt_json(saved))
    except SecretKeyMissingError as e:
        raise HTTPException(503, str(e)) from None
    if user.ai_provider == p.id:
        # A new address (OpenAI → Gemini) brings back the model last used there, else its default
        slot = model_slot(p.id, user_ai_choice(user).creds)
        model = crud.user.remembered_models(user).get(slot, "")
        if model != user.ai_model:
            user = crud.user.set_ai_choice(session, user, p.id, model)
    return _ai(user)


@router.post("/ai/test", response_model=AITestOut)
def test_ai(data: AIChoiceIn, user: CurrentUser, session: SessionDep):
    """Send a tiny prompt to the given provider/model (or the saved choice if empty) and time the answer."""
    if data.provider and data.provider not in PROVIDERS:
        raise HTTPException(422, f"Unknown AI provider {data.provider!r}")
    mine = user_ai_choice(user)
    choice = AIChoice(data.provider, data.model.strip(), mine.creds) if data.provider else mine
    provider, model = resolve(choice)
    if not model and provider in SELF_HOSTED:  # vLLM answers with the model it is serving
        model = next(iter(PROVIDERS[provider].suggested_models(choice.creds)), "")
    start = time.perf_counter()
    try:
        raw = call_llm(PING, task="ping", choice=choice)
    except LLMUnavailableError as e:
        return AITestOut(ok=False, provider=provider, model=model, ms=_ms(start), error=str(e))
    try:
        reply = str(parse_json(raw).get("reply", "")) or raw[:200]
    except (ValueError, AttributeError):
        return AITestOut(
            ok=False, provider=provider, model=model, ms=_ms(start), error=f"It answered, but not in JSON: {raw[:200]}"
        )
    if data.provider and data.model.strip():  # a model typed in that answers is kept for that provider
        crud.user.remember_model(session, user, model_slot(data.provider, choice.creds), data.model.strip())
    return AITestOut(ok=True, provider=provider, model=model, ms=_ms(start), reply=reply)


def _ms(start: float) -> int:
    return round((time.perf_counter() - start) * 1000)
