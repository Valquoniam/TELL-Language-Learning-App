import json

from sqlmodel import Session, col, select, update

from ..models import ExamScore, Song, User, Word

LOCAL_USER_ID = "local"


def get(session: Session, user_id: str) -> User | None:
    return session.get(User, user_id)


def get_or_create_local(session: Session) -> User:
    """The single user when Google sign-in is off."""
    user = session.get(User, LOCAL_USER_ID)
    if user is None:
        user = User(id=LOCAL_USER_ID, name="Local user")
        session.add(user)
        session.commit()
        session.refresh(user)
    return user


def upsert_google(session: Session, info: dict) -> tuple[User, bool]:
    """Create the user on first sign-in; refresh name, email and picture afterwards. Returns (user, created)."""
    existing = session.exec(select(User).where(User.google_sub == info["sub"])).first()
    user = existing or User(google_sub=info["sub"])
    user.email = str(info.get("email", "")).lower()
    user.name = info.get("name", "")
    user.picture = info.get("picture", "")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user, existing is None


def adopt_local_data(session: Session, user: User) -> int:
    """Give a new Google account what was made before sign-in was turned on (the local user's words, songs,
    exam scores and AI settings). Only when it has no data of its own yet. Returns the number of words moved."""
    local = session.get(User, LOCAL_USER_ID)
    if local is None or session.exec(select(Word.id).where(Word.user_id == user.id)).first():
        return 0
    moved = len(session.exec(select(Word.id).where(Word.user_id == LOCAL_USER_ID)).all())
    for table in (Word, Song, ExamScore):
        session.exec(update(table).where(col(table.user_id) == LOCAL_USER_ID).values(user_id=user.id))
    if not user.ai_provider and not user.ai_secrets:
        user.ai_provider, user.ai_model, user.ai_secrets = local.ai_provider, local.ai_model, local.ai_secrets
        local.ai_secrets = ""
        session.add_all([user, local])
    session.commit()
    session.refresh(user)
    return moved


def remembered_models(user: User) -> dict[str, str]:
    """The model last chosen for each provider (and address): see User.ai_models."""
    try:
        saved = json.loads(user.ai_models or "{}")
    except ValueError:
        return {}
    return {str(k): str(v) for k, v in saved.items()} if isinstance(saved, dict) else {}


def _remember(user: User, slot: str, model: str) -> None:
    saved = remembered_models(user)
    if model:
        saved[slot] = model
    else:
        saved.pop(slot, None)  # back to the provider's default
    user.ai_models = json.dumps(saved)


def remember_model(session: Session, user: User, slot: str, model: str) -> User:
    """Keep a provider's model (e.g. one that just answered a test) without making it the choice."""
    _remember(user, slot, model)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def set_ai_choice(session: Session, user: User, provider: str, model: str, slot: str = "") -> User:
    """Save the AI picked in Settings ("" = server default), and remember the model for that provider (slot)."""
    user.ai_provider = provider
    user.ai_model = model
    if slot:
        _remember(user, slot, model)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def set_ai_secrets(session: Session, user: User, encrypted: str) -> User:
    """Save the user's API keys / URLs, already encrypted (core/crypto.py)."""
    user.ai_secrets = encrypted
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def set_ui_lang(session: Session, user: User, lang: str) -> User:
    user.ui_lang = lang
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
