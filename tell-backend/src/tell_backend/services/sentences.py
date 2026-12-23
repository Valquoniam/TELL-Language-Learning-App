"""Example sentences translated into the app's languages (shown under each sentence on the cards).

Each sentence is translated once, by whoever's AI sees it first, and kept for everyone (models/sentence.py). The demo
AI's answers are never kept: they aren't translations."""

import hashlib
import json
import logging

from sqlmodel import Session, col, select

from ..data.languages import UiLang
from ..llm.client import LLMUnavailableError, resolve
from ..llm.pipeline import LLMTaskError, run_task
from ..models import SentenceTranslation
from .vocab import UI_NAME, lang_vars

log = logging.getLogger(__name__)

BATCH = 40  # sentences per AI call
MAX = 120  # sentences per request


def norm(text: str) -> str:
    return " ".join(text.split())


def key(text: str) -> str:
    return hashlib.sha256(norm(text).encode()).hexdigest()


def target_for(lang: str, ui: UiLang) -> UiLang:
    """The language to translate into: the app's, or English for a sentence already in it."""
    return "en" if ui == lang else ui


def cacheable() -> bool:
    return resolve()[0] != "fake"


def cached(session: Session, lang: str, target: str, texts: list[str]) -> dict[str, str]:
    """Normalised text → translation, for those already translated."""
    keys = {key(t): t for t in texts}
    rows = session.exec(
        select(SentenceTranslation).where(
            SentenceTranslation.lang == lang,
            SentenceTranslation.target == target,
            col(SentenceTranslation.key).in_(list(keys)),
        )
    ).all()
    return {keys[r.key]: r.translation for r in rows}


def translate(session: Session, lang: str, target: str, texts: list[str]) -> dict[str, str]:
    """Normalised text → translation for each sentence (up to MAX): from the cache, else from the AI (and kept)."""
    wanted = list(dict.fromkeys(n for t in texts if (n := norm(t))))[:MAX]
    have = cached(session, lang, target, wanted)
    missing = [t for t in wanted if t not in have]
    keep = cacheable()
    error: Exception | None = None
    for i in range(0, len(missing), BATCH):
        chunk = missing[i : i + BATCH]
        numbered = {str(n + 1): t for n, t in enumerate(chunk)}
        try:
            out = run_task(
                "translate_sentences",
                sentences=json.dumps(numbered, ensure_ascii=False),
                count=len(chunk),
                target_name=UI_NAME[target],
                **lang_vars(lang),
            )
        except (LLMTaskError, LLMUnavailableError) as e:  # one batch failing leaves the others usable
            log.warning("sentence translations into %s failed: %s", target, e)
            error = e
            continue
        for text, tr in zip(chunk, out, strict=True):
            if not (tr := norm(tr)):
                continue
            have[text] = tr
            if keep:
                session.add(SentenceTranslation(lang=lang, target=target, key=key(text), text=text, translation=tr))
        if keep:
            session.commit()
    if error is not None and not have:
        raise error
    return have
