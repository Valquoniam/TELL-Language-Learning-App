"""LangGraph pipeline shared by every AI task.

    render ──► generate ──► parse_validate ──► END
                  ▲               │
                  └── retry ◄─────┘  (invalid JSON or failed validation, up to N attempts)

`run_task("autofill", lang="de", N="German", text="chien")` returns the validated result
or raises LLMTaskError.

LangChain, LangGraph and the prompts (tasks.py) are imported on the first task, not when the server starts: a
cold start on a host that scales to zero is then faster.
"""

import json
import logging
import re
from functools import lru_cache
from typing import Any, TypedDict

from ..core.config import settings
from .client import LLMUnavailableError

log = logging.getLogger(__name__)


def __getattr__(name: str):
    """GatewayLLM and TASKS, loaded on demand (see above)."""
    if name == "GatewayLLM":
        from .gateway import GatewayLLM

        return GatewayLLM
    if name == "TASKS":
        from .tasks import TASKS

        return TASKS
    raise AttributeError(name)


@lru_cache
def _parser():
    from langchain_core.output_parsers import JsonOutputParser

    return JsonOutputParser()


class LLMTaskError(RuntimeError):
    def __init__(self, task: str, message: str, unavailable: bool = False):
        super().__init__(f"{task}: {message}")
        self.task = task
        self.reason = message
        self.unavailable = unavailable


class GenState(TypedDict, total=False):
    task: str
    inputs: dict
    prompt: str
    raw: str
    result: Any
    error: str | None
    fatal: bool
    attempts: int


def parse_json(raw: str) -> Any:
    """Parse the model's reply, tolerating ```json fences and text around the JSON."""
    from langchain_core.exceptions import OutputParserException

    try:
        return _parser().parse(raw)
    except OutputParserException:
        pass
    m = re.search(r"[\[{]", raw)
    end = max(raw.rfind("}"), raw.rfind("]"))
    if m and end > m.start():
        return json.loads(raw[m.start() : end + 1])
    raise ValueError("reply is not JSON")


# ---------------------------------------------------------------- nodes


def render(state: GenState) -> GenState:
    from .tasks import TASKS

    t = TASKS[state["task"]]
    vars_ = {k: state["inputs"].get(k, "") for k in t.prompt.input_variables}
    return {"prompt": t.prompt.invoke(vars_).to_string(), "attempts": 0, "error": None, "fatal": False}


def generate(state: GenState) -> GenState:
    prompt = state["prompt"]
    if state.get("error"):
        prompt += (
            f"\n\nYour previous reply could not be used ({state['error']}). "
            "Reply again with ONLY the JSON requested, nothing else."
        )
    from .gateway import GatewayLLM

    try:
        raw = GatewayLLM(task=state["task"]).invoke(prompt)
    except LLMUnavailableError as e:
        return {"raw": "", "error": str(e), "fatal": True, "attempts": state["attempts"] + 1}
    return {"raw": raw, "error": None, "attempts": state["attempts"] + 1}


def parse_validate(state: GenState) -> GenState:
    if state.get("fatal"):
        return {}
    from .tasks import TASKS

    try:
        data = parse_json(state["raw"])
        return {"result": TASKS[state["task"]].validate(data, state["inputs"]), "error": None}
    except (ValueError, json.JSONDecodeError) as e:
        log.warning("task %s attempt %s invalid: %s", state["task"], state["attempts"], e)
        return {"error": str(e)}


def route(state: GenState) -> str:
    if state.get("error") and not state.get("fatal") and state["attempts"] < settings.llm_max_attempts:
        return "retry"
    return "done"


@lru_cache
def graph():
    from langgraph.graph import END, START, StateGraph

    g = StateGraph(GenState)
    g.add_node("render", render)
    g.add_node("generate", generate)
    g.add_node("parse_validate", parse_validate)
    g.add_edge(START, "render")
    g.add_edge("render", "generate")
    g.add_edge("generate", "parse_validate")
    g.add_conditional_edges("parse_validate", route, {"retry": "generate", "done": END})
    return g.compile()


def run_task(task: str, /, **inputs: Any) -> Any:
    from .tasks import TASKS

    if task not in TASKS:
        raise KeyError(task)
    out = graph().invoke({"task": task, "inputs": inputs})
    if out.get("error"):
        raise LLMTaskError(task, out["error"], unavailable=bool(out.get("fatal")))
    return out["result"]
