"""The single entry point to the language model.

Everything in the app goes through `call_llm(prompt) -> str`. Which model answers is decided per request:
the signed-in user's choice from Settings (`ai_choice`, set by `api/deps.bind_ai_choice`), or else the server
default TELL_LLM_MODE. The providers themselves live in `providers.py`.
"""

import logging
from contextvars import ContextVar
from dataclasses import dataclass, field

from langchain_core.language_models.llms import LLM

from ..core.config import settings
from .providers import PROVIDERS, SELF_HOSTED, Creds, LLMUnavailableError

log = logging.getLogger(__name__)

__all__ = ["AIChoice", "Creds", "GatewayLLM", "LLMUnavailableError", "ai_choice", "call_llm", "resolve"]


@dataclass(frozen=True)
class AIChoice:
    provider: str = ""  # "" = the server default (TELL_LLM_MODE)
    model: str = ""  # "" = that provider's default model
    creds: Creds = field(default_factory=Creds.for_user)  # the user's saved keys, else the server's


# The choice of the user behind the current request. A ContextVar so it follows the request into the
# worker thread FastAPI runs the route in, without passing it through every AI function.
ai_choice: ContextVar[AIChoice | None] = ContextVar("ai_choice", default=None)


def resolve(choice: AIChoice | None = None) -> tuple[str, str]:
    """(provider id, model) that will actually be used for this choice."""
    choice = choice or ai_choice.get() or AIChoice()
    provider = choice.provider or settings.llm_mode
    p = PROVIDERS.get(provider)
    if p and p.id in SELF_HOSTED and not p.configured(choice.creds):
        # e.g. the vLLM on your PC, chosen while using the app locally, can't answer the online server: use the
        # server default instead of failing every request (the choice is kept for when you're back on your PC)
        provider = settings.llm_mode
        p = PROVIDERS.get(provider)
        return provider, (p.default_model(choice.creds) if p else "")
    return provider, (choice.model or (p.default_model(choice.creds) if p else ""))


def call_llm(prompt: str, *, task: str = "", json_mode: bool = True, choice: AIChoice | None = None) -> str:
    """Send one prompt to the model and return its raw text reply.

    - prompt: the fully rendered prompt (it always asks for JSON only).
    - task: the name of the task (e.g. "autofill"); used by the demo provider and the logs.
    - json_mode: ask the server to constrain its output to JSON when it supports that.
    - choice: force a provider/model (the Settings "Test" button); default: the current user's choice.

    Raise LLMUnavailableError when the model can't be reached or isn't configured.
    """
    provider, model = resolve(choice)
    p = PROVIDERS.get(provider)
    if p is None:
        raise LLMUnavailableError(f"Unknown AI provider {provider!r}")
    creds = (choice or ai_choice.get() or AIChoice()).creds
    if not p.configured(creds):
        raise LLMUnavailableError(f"{p.label} isn’t set up: {p.setup_hint} in Settings.")
    log.debug("call_llm task=%s provider=%s model=%s", task, provider, model)
    return p.call(prompt, model, json_mode, task, creds)


class GatewayLLM(LLM):
    """LangChain wrapper around `call_llm`, so it can be used in any LangChain chain."""

    task: str = ""

    @property
    def _llm_type(self) -> str:
        return "tell-gateway"

    def _call(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str:
        return call_llm(prompt, task=self.task)
