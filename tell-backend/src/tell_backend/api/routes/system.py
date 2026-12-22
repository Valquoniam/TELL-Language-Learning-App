from fastapi import APIRouter

from ...core.config import settings
from ...data.languages import LANGS, LEVELS

router = APIRouter(tags=["system"])


@router.get("/health")
def health():
    return {"ok": True, "llm_mode": settings.llm_mode}


@router.get("/meta")
def meta():
    """Languages and levels, so clients share one source of truth."""
    return {"languages": LANGS, "levels": LEVELS}
